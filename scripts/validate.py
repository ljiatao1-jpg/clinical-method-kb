"""Validation gates for clinical_method_kb SSOT data (offline & live provenance)."""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import requests

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from scripts.schema import (
    BANNED_PHRASES,
    DATABASE_TAG_SET,
    EXPOSURE_FORM_IDS,
    MAIN_CATEGORY_IDS,
    OUTCOME_TYPE_IDS,
    PAIN_POINT_IDS,
    PITFALL_STAGE_BY_CAT,
    POLLUTION_PATTERNS,
    SIDE_CATEGORY_IDS,
    TMLE_BANNED_TERMS,
    VALID_PRIORITIES,
    VALID_STATUSES,
    VALID_VERIFIED_VIA,
    VISUAL_LIMITS,
    half_width,
    load_kb_tracks,
    normalize_term,
    save_json,
)

DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")
PMID_RE = re.compile(r"^\d+$")
PMCID_RE = re.compile(r"^PMC\d+$")
MAIN_ID_RE = re.compile(r"^M([1-9])-\d{2}$")
SIDE_ID_RE = re.compile(r"^S([1-4])-\d{2}$")

HTTP_TIMEOUT = 15.0
HTTP_PACING_SEC = 0.35
HTTP_MAX_RETRIES = 3
USER_AGENT = "clinical_method_kb/1.0 (mailto:kb-validator@example.org)"

_LAST_HTTP_TS = 0.0


def _configure_stdio() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    if hasattr(sys.stderr, "reconfigure"):
        try:
            sys.stderr.reconfigure(encoding="utf-8")
        except Exception:
            pass


def _is_non_empty_trimmed_str(val: Any) -> bool:
    return isinstance(val, str) and bool(val.strip()) and val == val.strip()


def _is_single_line(val: str) -> bool:
    return "\n" not in val and "\r" not in val


def _check_string_field(
    val: Any,
    prefix: str,
    errors: list[str],
    *,
    single_line: bool = False,
    visual_limit: int | None = None,
) -> str | None:
    if not isinstance(val, str):
        errors.append(f"{prefix}: expected string, got {type(val).__name__}")
        return None
    stripped = val.strip()
    if not stripped:
        errors.append(f"{prefix}: must be a non-empty string")
        return None
    if val != stripped:
        errors.append(f"{prefix}: must not have leading or trailing whitespace")
    if single_line and not _is_single_line(stripped):
        errors.append(f"{prefix}: must be single-line (no \\n or \\r)")
    if visual_limit is not None and half_width(stripped) > 2 * visual_limit:
        errors.append(
            f"{prefix}: visual width {half_width(stripped) / 2.0:.1f} exceeds limit {visual_limit} ({stripped!r})"
        )
    return stripped


def _find_rscript() -> str | None:
    on_path = shutil.which("Rscript")
    if on_path:
        return on_path
    win_default = Path(r"D:\Rstudio\R-4.5.0\bin\Rscript.exe")
    if win_default.exists():
        return str(win_default)
    return None


def _basic_r_syntax_check(code: str) -> str | None:
    """Fallback portable R delimiter check when Rscript is unavailable."""
    stack: list[str] = []
    pairs = {"(": ")", "[": "]", "{": "}"}
    closing = {")": "(", "]": "[", "}": "{"}
    in_quote: str | None = None
    escaped = False
    in_comment = False

    for ch in code:
        if in_comment:
            if ch == "\n":
                in_comment = False
            continue
        if in_quote:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == in_quote:
                in_quote = None
            continue
        if ch == "#":
            in_comment = True
        elif ch in ("'", '"'):
            in_quote = ch
        elif ch in pairs:
            stack.append(ch)
        elif ch in closing:
            if not stack or stack[-1] != closing[ch]:
                return f"unmatched closing '{ch}'"
            stack.pop()

    if in_quote:
        return f"unclosed string literal ({in_quote})"
    if stack:
        return f"unclosed delimiter(s): {''.join(stack)}"
    return None


def check_r_skeletons_syntax(r_items: list[tuple[str, str]]) -> dict[str, str]:
    """Validate R syntax for (card_id, code) pairs. Returns {card_id: error_msg}."""
    failures: dict[str, str] = {}
    if not r_items:
        return failures

    rscript = _find_rscript()
    if not rscript:
        for card_id, code in r_items:
            err = _basic_r_syntax_check(code)
            if err:
                failures[card_id] = err
        return failures

    payload = json.dumps([{"id": cid, "code": code} for cid, code in r_items], ensure_ascii=False)
    with tempfile.TemporaryDirectory(prefix="cmkb_rparse_") as tmpdir:
        tmp = Path(tmpdir)
        in_path = tmp / "codes.json"
        r_path = tmp / "check_parse.R"
        in_path.write_text(payload, encoding="utf-8")
        r_script = r"""
args <- commandArgs(trailingOnly = TRUE)
in_file <- args[1]
txt <- paste(readLines(in_file, encoding = "UTF-8", warn = FALSE), collapse = "\n")
# Parse minimal JSON array using base R fallback if jsonlite unavailable
if (requireNamespace("jsonlite", quietly = TRUE)) {
  items <- jsonlite::fromJSON(txt, simplifyVector = FALSE)
  for (it in items) {
    res <- tryCatch({
      parse(text = it$code)
      NULL
    }, error = function(e) conditionMessage(e))
    if (!is.null(res)) {
      cat(sprintf("ERR\t%s\t%s\n", it$id, gsub("[\r\n]+", " ", res)))
    }
  }
} else {
  cat("NO_JSONLITE\n")
}
"""
        r_path.write_text(r_script, encoding="utf-8")
        try:
            proc = subprocess.run(
                [rscript, "--vanilla", str(r_path), str(in_path)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=30,
            )
            if proc.returncode == 0 and "NO_JSONLITE" not in proc.stdout:
                for line in proc.stdout.splitlines():
                    if line.startswith("ERR\t"):
                        _, cid, msg = line.split("\t", 2)
                        failures[cid] = msg
                return failures
        except Exception:
            pass

    # Individual Rscript fallback if jsonlite missing or batch failed
    for card_id, code in r_items:
        with tempfile.NamedTemporaryFile("w", suffix=".R", encoding="utf-8", delete=False) as tf:
            tf.write(code)
            tf_path = tf.name
        try:
            proc = subprocess.run(
                [rscript, "--vanilla", "-e", f"parse(file={json.dumps(tf_path)})"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=10,
            )
            if proc.returncode != 0:
                err_txt = (proc.stderr or proc.stdout or "R parse error").strip().splitlines()
                failures[card_id] = err_txt[-1] if err_txt else "R parse error"
        except Exception as exc:
            err = _basic_r_syntax_check(code)
            if err:
                failures[card_id] = f"{err} (Rscript fallback: {exc})"
        finally:
            try:
                os.unlink(tf_path)
            except OSError:
                pass
    return failures


def _scan_text_patterns(
    obj: Any,
    path: str,
    patterns: tuple[str, ...],
    label: str,
    errors: list[str],
    *,
    skip_exemplar_raw_meta: bool = False,
) -> None:
    """Recursively scan strings in obj for forbidden patterns."""
    if isinstance(obj, str):
        for pat in patterns:
            if pat in obj:
                errors.append(f"{path}: contains forbidden {label} {pat!r}")
        return
    if isinstance(obj, list):
        for idx, item in enumerate(obj):
            _scan_text_patterns(
                item,
                f"{path}[{idx}]",
                patterns,
                label,
                errors,
                skip_exemplar_raw_meta=skip_exemplar_raw_meta,
            )
        return
    if isinstance(obj, dict):
        for k, v in obj.items():
            if skip_exemplar_raw_meta and ".exemplars[" in path and k in ("title", "journal"):
                continue
            _scan_text_patterns(
                v,
                f"{path}.{k}",
                patterns,
                label,
                errors,
                skip_exemplar_raw_meta=skip_exemplar_raw_meta,
            )


def _http_get_json(url: str, params: dict[str, Any] | None = None) -> dict[str, Any] | None:
    global _LAST_HTTP_TS
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    for attempt in range(HTTP_MAX_RETRIES):
        elapsed = time.monotonic() - _LAST_HTTP_TS
        if elapsed < HTTP_PACING_SEC:
            time.sleep(HTTP_PACING_SEC - elapsed)
        _LAST_HTTP_TS = time.monotonic()
        try:
            resp = requests.get(url, params=params, headers=headers, timeout=HTTP_TIMEOUT)
            if resp.status_code == 200:
                return resp.json()
            if resp.status_code in (429, 500, 502, 503, 504):
                time.sleep((attempt + 1) * 1.0)
                continue
            return None
        except requests.RequestException:
            if attempt + 1 < HTTP_MAX_RETRIES:
                time.sleep((attempt + 1) * 1.0)
                continue
            return None
    return None


def _strip_tags_and_ws(text: str) -> str:
    cleaned = re.sub(r"<[^>]+>", " ", html.unescape(text))
    return re.sub(r"\s+", " ", cleaned).strip()


def _normalize_title_tokens(title: str) -> list[str]:
    clean = html.unescape(title)
    clean = re.sub(r"<[^>]+>", " ", clean)
    clean = re.sub(r"[‐‑‒–—―−/]", " ", clean)
    clean = clean.lower()
    return re.findall(r"[a-z0-9]+|[\u4e00-\u9fff]", clean)


def _titles_consistent(expected: str, observed: str) -> bool:
    t1 = _normalize_title_tokens(expected)
    t2 = _normalize_title_tokens(observed)
    if not t1 or not t2:
        return False
    if t1 == t2:
        return True
    s1, s2 = set(t1), set(t2)
    inter = len(s1 & s2)
    jaccard = inter / len(s1 | s2)
    containment = inter / min(len(s1), len(s2))
    return jaccard >= 0.65 or containment >= 0.80


def _normalize_journal(name: str) -> str:
    clean = html.unescape(name).lower()
    clean = re.sub(r"\([^)]*\)", " ", clean)
    clean = re.sub(r"[^a-z0-9\u4e00-\u9fff]+", " ", clean)
    return re.sub(r"\s+", " ", clean).strip()


def _journals_consistent(expected: str, candidates: list[str]) -> bool:
    exp_norm = _normalize_journal(expected)
    if not exp_norm:
        return False
    exp_words = [w for w in exp_norm.split() if w not in {"the", "of", "and", "in", "for", "on"}]
    for cand in candidates:
        cand_norm = _normalize_journal(cand)
        if not cand_norm:
            continue
        if exp_norm == cand_norm or exp_norm in cand_norm or cand_norm in exp_norm:
            return True
        cand_words = [w for w in cand_norm.split() if w not in {"the", "of", "and", "in", "for", "on"}]
        if not exp_words or not cand_words:
            continue
        # Compare word prefixes (handles ISO abbreviations like "Am J Epidemiol" vs "American Journal of Epidemiology")
        short, long_ = (exp_words, cand_words) if len(exp_words) <= len(cand_words) else (cand_words, exp_words)
        if len(short) >= 2:
            matched = 0
            j = 0
            for sw in short:
                while j < len(long_):
                    lw = long_[j]
                    j += 1
                    if lw.startswith(sw[: min(3, len(sw))]) or sw.startswith(lw[: min(3, len(lw))]):
                        matched += 1
                        break
            if matched >= max(2, len(short) - 1) and matched / len(short) >= 0.75:
                return True
    return False


def parse_local_jats_xml(xml_path: Path) -> dict[str, Any] | None:
    """Parse local JATS/PMC XML file into normalized metadata + abstract/body text."""
    try:
        tree = ET.parse(xml_path)
    except Exception:
        return None
    root = tree.getroot()
    article = root.find(".//article") if root.tag != "article" else root
    if article is None:
        return None

    doi = ""
    pmid = ""
    pmcid = ""
    for aid in article.findall(".//article-meta/article-id"):
        kind = (aid.attrib.get("pub-id-type") or "").lower()
        val = (aid.text or "").strip()
        if kind == "doi" and not doi:
            doi = val
        elif kind == "pmid" and not pmid:
            pmid = val
        elif kind == "pmcid" and not pmcid:
            pmcid = val if val.upper().startswith("PMC") else f"PMC{val}"

    title_el = article.find(".//article-meta/title-group/article-title")
    title = _strip_tags_and_ws("".join(title_el.itertext())) if title_el is not None else ""

    journals: list[str] = []
    for jpath in (
        ".//journal-meta/journal-title-group/journal-title",
        ".//journal-meta/journal-id[@journal-id-type='nlm-ta']",
        ".//journal-meta/journal-id[@journal-id-type='iso-abbrev']",
    ):
        for el in article.findall(jpath):
            t = _strip_tags_and_ws("".join(el.itertext()))
            if t and t not in journals:
                journals.append(t)

    year: int | None = None
    for pub_type in ("epub", "ppub", "collection", ""):
        qp = f".//article-meta/pub-date[@pub-type='{pub_type}']/year" if pub_type else ".//article-meta/pub-date/year"
        yel = article.find(qp)
        if yel is not None and yel.text and yel.text.strip().isdigit():
            year = int(yel.text.strip()[:4])
            break

    abs_parts = [
        _strip_tags_and_ws("".join(el.itertext()))
        for el in article.findall(".//article-meta/abstract")
    ]
    body_parts = [
        _strip_tags_and_ws("".join(el.itertext()))
        for el in article.findall(".//body")
    ]
    return {
        "source": f"local_xml:{xml_path.name}",
        "doi": doi,
        "pmid": pmid,
        "pmcid": pmcid,
        "title": title,
        "journals": journals,
        "year": year,
        "abstract": " ".join(p for p in abs_parts if p),
        "body": " ".join(p for p in body_parts if p),
    }


def build_local_xml_index(xml_dir: Path | None) -> dict[str, Path]:
    """Index local PMC XML files by PMCID (without scanning file bodies upfront)."""
    index: dict[str, Path] = {}
    if not xml_dir or not xml_dir.exists():
        return index
    candidates: list[Path] = []
    sub_xml = xml_dir / "xml"
    if sub_xml.is_dir():
        candidates.extend(sub_xml.glob("*.xml"))
    candidates.extend(xml_dir.glob("pmc*.xml"))
    candidates.extend(xml_dir.glob("PMC*.xml"))
    for p in candidates:
        m = re.search(r"pmc(\d+)", p.stem, re.IGNORECASE)
        if m:
            key = f"PMC{m.group(1)}"
            index.setdefault(key, p)
    return index


def lookup_europepmc(doi: str = "", pmid: str = "", pmcid: str = "") -> dict[str, Any] | None:
    queries: list[str] = []
    if pmcid:
        queries.append(f"PMCID:{pmcid}")
    if pmid:
        queries.append(f"EXT_ID:{pmid} AND SRC:MED")
    if doi:
        queries.append(f'DOI:"{doi}"')

    for q in queries:
        data = _http_get_json(
            "https://www.ebi.ac.uk/europepmc/webservices/rest/search",
            params={"query": q, "format": "json", "resultType": "core", "pageSize": 3},
        )
        results = (data or {}).get("resultList", {}).get("result") or []
        if not results:
            continue
        rec = results[0]
        jinfo = rec.get("journalInfo", {}).get("journal", {})
        journals = [
            j
            for j in (
                jinfo.get("title"),
                jinfo.get("medlineAbbreviation"),
                jinfo.get("isoAbbreviation"),
                rec.get("journalTitle"),
            )
            if isinstance(j, str) and j.strip()
        ]
        pub_year = rec.get("pubYear")
        year = int(str(pub_year)[:4]) if pub_year and str(pub_year)[:4].isdigit() else None
        return {
            "source": "europepmc",
            "doi": (rec.get("doi") or "").strip(),
            "pmid": str(rec.get("pmid") or "").strip(),
            "pmcid": str(rec.get("pmcid") or "").strip(),
            "title": _strip_tags_and_ws(rec.get("title") or ""),
            "journals": journals,
            "year": year,
            "abstract": _strip_tags_and_ws(rec.get("abstractText") or ""),
        }
    return None


def lookup_pubmed(pmid: str = "", doi: str = "") -> dict[str, Any] | None:
    target_pmid = pmid.strip()
    if not target_pmid and doi:
        esearch = _http_get_json(
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
            params={"db": "pubmed", "term": f"{doi}[DOI]", "retmode": "json"},
        )
        idlist = (esearch or {}).get("esearchresult", {}).get("idlist") or []
        if idlist:
            target_pmid = str(idlist[0])
    if not target_pmid:
        return None

    esum = _http_get_json(
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi",
        params={"db": "pubmed", "id": target_pmid, "retmode": "json"},
    )
    rec = (esum or {}).get("result", {}).get(target_pmid)
    if not isinstance(rec, dict) or rec.get("error"):
        return None

    resolved_doi = ""
    resolved_pmcid = ""
    for aid in rec.get("articleids") or []:
        idtype = (aid.get("idtype") or "").lower()
        val = (aid.get("value") or "").strip()
        if idtype == "doi" and not resolved_doi:
            resolved_doi = val
        elif idtype in ("pmc", "pmcid") and not resolved_pmcid:
            resolved_pmcid = val if val.upper().startswith("PMC") else f"PMC{val}"

    pubdate = str(rec.get("pubdate") or rec.get("epubdate") or "")
    ymatch = re.search(r"\b(19\d{2}|20\d{2})\b", pubdate)
    year = int(ymatch.group(1)) if ymatch else None
    journals = [j for j in (rec.get("fulljournalname"), rec.get("source")) if isinstance(j, str) and j.strip()]
    return {
        "source": "pubmed",
        "doi": resolved_doi,
        "pmid": target_pmid,
        "pmcid": resolved_pmcid,
        "title": _strip_tags_and_ws(rec.get("title") or ""),
        "journals": journals,
        "year": year,
        "abstract": "",
    }


def lookup_crossref(doi: str) -> dict[str, Any] | None:
    if not doi:
        return None
    encoded = urllib.parse.quote(doi.strip(), safe="")
    data = _http_get_json(f"https://api.crossref.org/works/{encoded}")
    msg = (data or {}).get("message")
    if not isinstance(msg, dict):
        return None

    titles = msg.get("title") or []
    title = _strip_tags_and_ws(titles[0]) if titles else ""
    journals = [
        j
        for j in (*(msg.get("container-title") or []), *(msg.get("short-container-title") or []))
        if isinstance(j, str) and j.strip()
    ]
    year: int | None = None
    for date_key in ("published-print", "published-online", "issued", "created"):
        parts = (msg.get(date_key) or {}).get("date-parts") or []
        if parts and parts[0] and isinstance(parts[0][0], int):
            year = parts[0][0]
            break
    return {
        "source": "crossref",
        "doi": (msg.get("DOI") or doi).strip(),
        "pmid": "",
        "pmcid": "",
        "title": title,
        "journals": journals,
        "year": year,
        "abstract": _strip_tags_and_ws(msg.get("abstract") or ""),
    }


def resolve_paper_metadata(
    *,
    doi: str = "",
    pmid: str = "",
    pmcid: str = "",
    xml_index: dict[str, Path] | None = None,
    allow_network: bool = True,
) -> dict[str, Any] | None:
    """Resolve paper metadata from local XML first, then EuropePMC / PubMed / Crossref."""
    if pmcid and xml_index and pmcid.upper() in xml_index:
        parsed = parse_local_jats_xml(xml_index[pmcid.upper()])
        if parsed:
            return parsed

    if not allow_network:
        return None

    meta = lookup_europepmc(doi=doi, pmid=pmid, pmcid=pmcid)
    if meta:
        return meta

    meta = lookup_pubmed(pmid=pmid, doi=doi)
    if meta:
        return meta

    if doi:
        meta = lookup_crossref(doi)
        if meta:
            return meta

    return None


def _validate_exemplar(
    ex: Any,
    prefix: str,
    errors: list[str],
) -> dict[str, Any] | None:
    if not isinstance(ex, dict):
        errors.append(f"{prefix}: expected object")
        return None

    title = _check_string_field(ex.get("title"), f"{prefix}.title", errors)
    doi = _check_string_field(ex.get("doi"), f"{prefix}.doi", errors, single_line=True)
    if doi and not DOI_RE.match(doi):
        errors.append(f"{prefix}.doi: invalid DOI format {doi!r}")

    pmid_raw = ex.get("pmid")
    pmcid_raw = ex.get("pmcid")
    if not isinstance(pmid_raw, str):
        errors.append(f"{prefix}.pmid: expected string")
        pmid = ""
    else:
        pmid = pmid_raw.strip()
        if pmid_raw != pmid:
            errors.append(f"{prefix}.pmid: must be trimmed")
        if pmid and not PMID_RE.match(pmid):
            errors.append(f"{prefix}.pmid: invalid PMID format {pmid!r}")

    if not isinstance(pmcid_raw, str):
        errors.append(f"{prefix}.pmcid: expected string")
        pmcid = ""
    else:
        pmcid = pmcid_raw.strip()
        if pmcid_raw != pmcid:
            errors.append(f"{prefix}.pmcid: must be trimmed")
        if pmcid and not PMCID_RE.match(pmcid):
            errors.append(f"{prefix}.pmcid: invalid PMCID format {pmcid!r}")

    if not pmid and not pmcid:
        errors.append(f"{prefix}: at least one of pmid or pmcid must be non-empty")

    journal = _check_string_field(ex.get("journal"), f"{prefix}.journal", errors, single_line=True)

    year = ex.get("year")
    if isinstance(year, bool) or not isinstance(year, int) or not (1950 <= year <= 2030):
        errors.append(f"{prefix}.year: expected integer in [1950, 2030], got {year!r}")

    _check_string_field(
        ex.get("highlight"),
        f"{prefix}.highlight",
        errors,
        single_line=True,
        visual_limit=VISUAL_LIMITS["exemplar_highlight"],
    )

    verified_via = ex.get("verified_via")
    if verified_via not in VALID_VERIFIED_VIA:
        errors.append(f"{prefix}.verified_via: invalid value {verified_via!r}")

    _check_string_field(ex.get("verification_note"), f"{prefix}.verification_note", errors)

    if title and doi and journal and isinstance(year, int):
        return {
            "title": title,
            "doi": doi,
            "pmid": pmid,
            "pmcid": pmcid,
            "journal": journal,
            "year": year,
        }
    return None


def _validate_track_file(
    data: Any,
    expected_track: str,
    expected_cat_ids: tuple[str, ...],
    id_regex: re.Pattern[str],
    errors: list[str],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    track_label = f"{expected_track}_track"
    if not isinstance(data, dict):
        errors.append(f"{track_label}: top-level JSON must be an object")
        return [], {}

    if not _is_non_empty_trimmed_str(data.get("schema_version")):
        errors.append(f"{track_label}.schema_version: must be a non-empty trimmed string")

    if data.get("track") != expected_track:
        errors.append(f"{track_label}.track: expected {expected_track!r}, got {data.get('track')!r}")

    categories = data.get("categories")
    cat_ids_seen: list[str] = []
    if not isinstance(categories, list):
        errors.append(f"{track_label}.categories: expected list")
    else:
        for idx, cat in enumerate(categories):
            cp = f"{track_label}.categories[{idx}]"
            if not isinstance(cat, dict):
                errors.append(f"{cp}: expected object")
                continue
            cid = _check_string_field(cat.get("id"), f"{cp}.id", errors, single_line=True)
            _check_string_field(cat.get("slug"), f"{cp}.slug", errors, single_line=True)
            _check_string_field(cat.get("name_zh"), f"{cp}.name_zh", errors, single_line=True)
            _check_string_field(cat.get("name_en"), f"{cp}.name_en", errors, single_line=True)
            _check_string_field(cat.get("description"), f"{cp}.description", errors)
            _scan_text_patterns(cat, cp, BANNED_PHRASES, "banned phrase", errors)
            _scan_text_patterns(cat, cp, TMLE_BANNED_TERMS, "TMLE mistranslation", errors)
            _scan_text_patterns(cat, cp, POLLUTION_PATTERNS, "pollution pattern", errors)
            if cid:
                cat_ids_seen.append(cid)

        if len(cat_ids_seen) != len(set(cat_ids_seen)):
            errors.append(f"{track_label}.categories: duplicate category IDs found")
        if set(cat_ids_seen) != set(expected_cat_ids) or len(categories) != len(expected_cat_ids):
            errors.append(
                f"{track_label}.categories: expected exact categories {list(expected_cat_ids)}, got {cat_ids_seen}"
            )

    cards = data.get("cards")
    if not isinstance(cards, list) or not cards:
        errors.append(f"{track_label}.cards: expected non-empty list")
        return [], {}

    summary: dict[str, Any] = {
        "categories": len(cat_ids_seen),
        "total_cards": len(cards),
        "populated": 0,
        "待补范例": 0,
        "exemplars": 0,
        "by_category": {cid: {"total": 0, "populated": 0, "待补范例": 0} for cid in expected_cat_ids},
    }
    valid_cards: list[dict[str, Any]] = []

    for idx, card in enumerate(cards):
        if not isinstance(card, dict):
            errors.append(f"{track_label}.cards[{idx}]: expected object")
            continue
        cid_raw = card.get("id")
        card_id = cid_raw.strip() if isinstance(cid_raw, str) and cid_raw.strip() else f"{track_label}.cards[{idx}]"

        if not _is_non_empty_trimmed_str(cid_raw):
            errors.append(f"{card_id}.id: must be a non-empty trimmed string")
        else:
            m = id_regex.match(cid_raw)
            if not m:
                errors.append(f"{card_id}.id: does not match required pattern {id_regex.pattern}")

        if card.get("track") != expected_track:
            errors.append(f"{card_id}.track: expected {expected_track!r}, got {card.get('track')!r}")

        cat_id = card.get("category_id")
        if cat_id not in expected_cat_ids:
            errors.append(f"{card_id}.category_id: invalid category {cat_id!r}")
        elif isinstance(cid_raw, str) and id_regex.match(cid_raw) and not cid_raw.startswith(f"{cat_id}-"):
            errors.append(f"{card_id}.category_id: category {cat_id!r} mismatches card id {cid_raw!r}")

        status = card.get("status")
        if status not in VALID_STATUSES:
            errors.append(f"{card_id}.status: invalid status {status!r}")

        priority = card.get("priority")
        if priority not in VALID_PRIORITIES:
            errors.append(f"{card_id}.priority: invalid priority {priority!r}")

        if expected_track == "side":
            _check_string_field(card.get("problem"), f"{card_id}.problem", errors)
            _check_string_field(card.get("solution"), f"{card_id}.solution", errors)
            pitfall_stage = card.get("pitfall_stage")
            expected_stage = PITFALL_STAGE_BY_CAT.get(cat_id)
            if not _is_non_empty_trimmed_str(pitfall_stage):
                errors.append(f"{card_id}.pitfall_stage: must be a non-empty trimmed string")
            elif expected_stage and pitfall_stage != expected_stage:
                errors.append(
                    f"{card_id}.pitfall_stage: expected {expected_stage!r} for {cat_id}, got {pitfall_stage!r}"
                )

        _check_string_field(
            card.get("tag_name"),
            f"{card_id}.tag_name",
            errors,
            single_line=True,
            visual_limit=VISUAL_LIMITS["tag_name"],
        )
        _check_string_field(card.get("name_zh"), f"{card_id}.name_zh", errors, single_line=True)
        _check_string_field(card.get("name_en"), f"{card_id}.name_en", errors, single_line=True)
        _check_string_field(
            card.get("one_line_def"),
            f"{card_id}.one_line_def",
            errors,
            single_line=True,
            visual_limit=VISUAL_LIMITS["one_line_def"],
        )
        _check_string_field(
            card.get("mini_scenario"),
            f"{card_id}.mini_scenario",
            errors,
            single_line=True,
            visual_limit=VISUAL_LIMITS["mini_scenario"],
        )

        aliases = card.get("aliases")
        if not isinstance(aliases, list):
            errors.append(f"{card_id}.aliases: expected list")
        else:
            for a_idx, alias in enumerate(aliases):
                _check_string_field(alias, f"{card_id}.aliases[{a_idx}]", errors, single_line=True)

        wtu = card.get("when_to_use")
        if not isinstance(wtu, list) or not (1 <= len(wtu) <= 3):
            errors.append(f"{card_id}.when_to_use: expected 1..3 items")
        else:
            for w_idx, item in enumerate(wtu):
                _check_string_field(
                    item,
                    f"{card_id}.when_to_use[{w_idx}]",
                    errors,
                    single_line=True,
                    visual_limit=VISUAL_LIMITS["when_to_use"],
                )

        comp = card.get("comparison_table")
        if not isinstance(comp, list) or len(comp) < 1:
            errors.append(f"{card_id}.comparison_table: expected >= 1 row")
        else:
            for r_idx, row in enumerate(comp):
                rp = f"{card_id}.comparison_table[{r_idx}]"
                if not isinstance(row, dict):
                    errors.append(f"{rp}: expected object")
                    continue
                _check_string_field(row.get("similar_method"), f"{rp}.similar_method", errors)
                _check_string_field(row.get("key_difference"), f"{rp}.key_difference", errors)

        frl = card.get("failure_red_lines")
        if not isinstance(frl, list) or not (1 <= len(frl) <= 3):
            errors.append(f"{card_id}.failure_red_lines: expected 1..3 items")
        else:
            for f_idx, item in enumerate(frl):
                _check_string_field(
                    item,
                    f"{card_id}.failure_red_lines[{f_idx}]",
                    errors,
                    single_line=True,
                    visual_limit=VISUAL_LIMITS["failure_red_lines"],
                )

        combos = card.get("innovative_combos")
        if not isinstance(combos, list):
            errors.append(f"{card_id}.innovative_combos: expected list")
        else:
            for c_idx, item in enumerate(combos):
                _check_string_field(item, f"{card_id}.innovative_combos[{c_idx}]", errors)
            if status == "populated" and not (1 <= len(combos) <= 3):
                errors.append(f"{card_id}.innovative_combos: populated card requires 1..3 items, got {len(combos)}")

        facets = card.get("facets")
        if not isinstance(facets, dict):
            errors.append(f"{card_id}.facets: expected object")
        else:
            for dim, allowed in (
                ("outcome_type", OUTCOME_TYPE_IDS),
                ("exposure_form", EXPOSURE_FORM_IDS),
                ("pain_point", PAIN_POINT_IDS),
            ):
                vals = facets.get(dim)
                if not isinstance(vals, list) or len(vals) < 1:
                    errors.append(f"{card_id}.facets.{dim}: expected >= 1 valid enum")
                else:
                    for v_idx, v in enumerate(vals):
                        if v not in allowed:
                            errors.append(f"{card_id}.facets.{dim}[{v_idx}]: invalid enum {v!r}")

        db_tags = card.get("database_tags")
        if not isinstance(db_tags, list):
            errors.append(f"{card_id}.database_tags: expected list")
        else:
            for d_idx, tag in enumerate(db_tags):
                if tag not in DATABASE_TAG_SET:
                    errors.append(f"{card_id}.database_tags[{d_idx}]: invalid database tag {tag!r}")
            if status == "populated" and len(db_tags) < 1:
                errors.append(f"{card_id}.database_tags: populated card requires >= 1 tag")

        prereqs = card.get("data_prerequisites")
        if not isinstance(prereqs, list):
            errors.append(f"{card_id}.data_prerequisites: expected list")
        else:
            for p_idx, item in enumerate(prereqs):
                _check_string_field(item, f"{card_id}.data_prerequisites[{p_idx}]", errors)
            if status == "populated" and len(prereqs) < 1:
                errors.append(f"{card_id}.data_prerequisites: populated card requires >= 1 item")

        pkgs = card.get("packages")
        if not isinstance(pkgs, dict):
            errors.append(f"{card_id}.packages: expected object")
        else:
            total_pkgs = 0
            for lang in ("r", "stata"):
                plist = pkgs.get(lang)
                if not isinstance(plist, list):
                    errors.append(f"{card_id}.packages.{lang}: expected list")
                else:
                    for pk_idx, p_name in enumerate(plist):
                        _check_string_field(p_name, f"{card_id}.packages.{lang}[{pk_idx}]", errors, single_line=True)
                    total_pkgs += len(plist)
            if status == "populated" and total_pkgs < 1:
                errors.append(f"{card_id}.packages: populated card requires >= 1 package in r or stata")

        skel = card.get("code_skeleton")
        if not isinstance(skel, dict):
            errors.append(f"{card_id}.code_skeleton: expected object")
        else:
            r_code = skel.get("r")
            stata_code = skel.get("stata")
            if not isinstance(r_code, str):
                errors.append(f"{card_id}.code_skeleton.r: expected string")
                r_code = ""
            if not isinstance(stata_code, str):
                errors.append(f"{card_id}.code_skeleton.stata: expected string")
                stata_code = ""
            if status == "populated":
                if not r_code.strip() and not stata_code.strip():
                    errors.append(f"{card_id}.code_skeleton: populated card requires non-empty r or stata code")
                elif not r_code.strip():
                    errors.append(f"{card_id}.code_skeleton.r: populated card requires non-empty R skeleton")

        checklist = card.get("reviewer_checklist")
        if not isinstance(checklist, list):
            errors.append(f"{card_id}.reviewer_checklist: expected list")
        else:
            for ch_idx, item in enumerate(checklist):
                _check_string_field(item, f"{card_id}.reviewer_checklist[{ch_idx}]", errors)
            if status == "populated" and len(checklist) < 2:
                errors.append(f"{card_id}.reviewer_checklist: populated card requires >= 2 items")

        exemplars = card.get("exemplars")
        if not isinstance(exemplars, list):
            errors.append(f"{card_id}.exemplars: expected list")
        else:
            if status == "待补范例" and len(exemplars) != 0:
                errors.append(f"{card_id}.exemplars: skeleton card with status '待补范例' must have empty exemplars []")
            if status == "populated" and not (2 <= len(exemplars) <= 5):
                errors.append(f"{card_id}.exemplars: populated card requires 2..5 exemplars, got {len(exemplars)}")
            for e_idx, ex in enumerate(exemplars):
                _validate_exemplar(ex, f"{card_id}.exemplars[{e_idx}]", errors)
            summary["exemplars"] += len(exemplars)

        # Banned phrases & pollution checks (skip exemplars[].title / journal for BANNED_PHRASES)
        _scan_text_patterns(card, card_id, BANNED_PHRASES, "banned phrase", errors, skip_exemplar_raw_meta=True)
        _scan_text_patterns(card, card_id, POLLUTION_PATTERNS, "pollution pattern", errors, skip_exemplar_raw_meta=True)
        _scan_text_patterns(card, card_id, TMLE_BANNED_TERMS, "TMLE mistranslation", errors, skip_exemplar_raw_meta=False)

        if status == "populated":
            summary["populated"] += 1
            if cat_id in summary["by_category"]:
                summary["by_category"][cat_id]["populated"] += 1
        elif status == "待补范例":
            summary["待补范例"] += 1
            if cat_id in summary["by_category"]:
                summary["by_category"][cat_id]["待补范例"] += 1
        if cat_id in summary["by_category"]:
            summary["by_category"][cat_id]["total"] += 1

        valid_cards.append(card)

    return valid_cards, summary


def _validate_cross_card_rules(all_cards: list[dict[str, Any]], errors: list[str]) -> None:
    seen_ids: dict[str, str] = {}
    seen_tags: dict[str, str] = {}
    seen_zh: dict[str, str] = {}
    seen_en: dict[str, str] = {}
    seen_terms: dict[str, str] = {}
    m3_04_found = False

    for card in all_cards:
        cid = str(card.get("id") or "<unknown>")
        if cid in seen_ids:
            errors.append(f"{cid}.id: duplicate card ID (already used by {seen_ids[cid]})")
        else:
            seen_ids[cid] = cid

        tag = card.get("tag_name")
        if isinstance(tag, str) and tag.strip():
            nt = normalize_term(tag)
            if nt in seen_tags:
                errors.append(f"{cid}.tag_name: duplicate normalized tag_name {tag!r} (conflicts with {seen_tags[nt]})")
            else:
                seen_tags[nt] = cid

        nzh = card.get("name_zh")
        if isinstance(nzh, str) and nzh.strip():
            nz = normalize_term(nzh)
            if nz in seen_zh:
                errors.append(f"{cid}.name_zh: duplicate name_zh {nzh!r} (conflicts with {seen_zh[nz]})")
            else:
                seen_zh[nz] = cid

        nen = card.get("name_en")
        if isinstance(nen, str) and nen.strip():
            ne = normalize_term(nen)
            if ne in seen_en:
                errors.append(f"{cid}.name_en: duplicate name_en {nen!r} (conflicts with {seen_en[ne]})")
            else:
                seen_en[ne] = cid

        # Term disjointness across {tag_name, name_zh, name_en} U aliases
        card_terms: set[str] = set()
        for fld in (tag, nzh, nen):
            if isinstance(fld, str) and fld.strip():
                card_terms.add(normalize_term(fld))
        if isinstance(card.get("aliases"), list):
            for al in card["aliases"]:
                if isinstance(al, str) and al.strip():
                    card_terms.add(normalize_term(al))

        if cid in ("M4-03", "M5-04") and "msm" in card_terms:
            errors.append(
                f"{cid}: bare 'MSM' is forbidden on M4-03 / M5-04; use 'MSM (时变混杂)' or 'MSM (多状态转移)'"
            )

        for term in sorted(card_terms):
            owner = seen_terms.get(term)
            if owner and owner != cid:
                errors.append(f"{cid}: normalized term {term!r} collides with {owner}")
            else:
                seen_terms[term] = cid

        if cid == "M3-04":
            m3_04_found = True
            blob = json.dumps(card, ensure_ascii=False)
            if "目标最大似然估计" not in blob:
                errors.append("M3-04: must contain canonical translation '目标最大似然估计'")

    if not m3_04_found:
        errors.append("M3-04: required TMLE card M3-04 is missing")


def _compare_resolved_metadata(
    *,
    title: str,
    journal: str,
    year: Any,
    doi: str,
    pmid: str,
    pmcid: str,
    resolved: dict[str, Any],
) -> list[str]:
    mismatches: list[str] = []
    if resolved.get("title") and not _titles_consistent(title, resolved["title"]):
        mismatches.append(f"title mismatch (expected {title!r}, resolved {resolved['title']!r})")
    if resolved.get("journals") and not _journals_consistent(journal, resolved["journals"]):
        mismatches.append(f"journal mismatch (expected {journal!r}, resolved {resolved['journals']!r})")
    if isinstance(year, int) and isinstance(resolved.get("year"), int):
        if abs(year - resolved["year"]) > 1:
            mismatches.append(f"year mismatch (expected {year}, resolved {resolved['year']})")

    res_doi = str(resolved.get("doi") or "").strip()
    if doi and res_doi and doi.lower() != res_doi.lower():
        mismatches.append(f"doi mismatch (expected {doi!r}, resolved {res_doi!r})")

    res_pmid = str(resolved.get("pmid") or "").strip()
    if pmid and res_pmid and pmid != res_pmid:
        mismatches.append(f"pmid mismatch (expected {pmid!r}, resolved {res_pmid!r})")

    res_pmcid = str(resolved.get("pmcid") or "").strip()
    if pmcid and res_pmcid:
        exp_pmc = pmcid.upper()
        obs_pmc = res_pmcid.upper()
        if obs_pmc.isdigit():
            obs_pmc = f"PMC{obs_pmc}"
        if exp_pmc != obs_pmc:
            mismatches.append(f"pmcid mismatch (expected {pmcid!r}, resolved {res_pmcid!r})")
    return mismatches


def _verify_network_and_xml(
    all_cards: list[dict[str, Any]],
    xml_dir: Path | None,
    errors: list[str],
) -> list[dict[str, Any]]:
    xml_index = build_local_xml_index(xml_dir)
    cache: dict[tuple[str, str, str], dict[str, Any] | None] = {}
    records: list[dict[str, Any]] = []

    for card in all_cards:
        cid = str(card.get("id") or "")
        exemplars = card.get("exemplars")
        if not isinstance(exemplars, list):
            continue
        for idx, ex in enumerate(exemplars):
            if not isinstance(ex, dict):
                continue
            doi = str(ex.get("doi") or "").strip()
            pmid = str(ex.get("pmid") or "").strip()
            pmcid = str(ex.get("pmcid") or "").strip()
            title = str(ex.get("title") or "").strip()
            journal = str(ex.get("journal") or "").strip()
            year = ex.get("year")
            prefix = f"{cid}.exemplars[{idx}]"

            cache_key = (doi.lower(), pmid, pmcid.upper())
            if cache_key not in cache:
                cache[cache_key] = resolve_paper_metadata(
                    doi=doi,
                    pmid=pmid,
                    pmcid=pmcid,
                    xml_index=xml_index,
                    allow_network=True,
                )
            resolved = cache[cache_key]
            if not resolved:
                errors.append(f"{prefix}: could not verify doi={doi!r} pmid={pmid!r} pmcid={pmcid!r} via local XML or APIs")
                records.append({"card_id": cid, "index": idx, "doi": doi, "verified": False, "source": None})
                continue

            mismatches = _compare_resolved_metadata(
                title=title,
                journal=journal,
                year=year,
                doi=doi,
                pmid=pmid,
                pmcid=pmcid,
                resolved=resolved,
            )

            # If local XML didn't match or missed a field, allow Crossref/EuropePMC fallback check once
            if mismatches and str(resolved.get("source", "")).startswith("local_xml:"):
                api_meta = resolve_paper_metadata(doi=doi, pmid=pmid, pmcid=pmcid, xml_index=None, allow_network=True)
                if api_meta:
                    api_mismatches = _compare_resolved_metadata(
                        title=title,
                        journal=journal,
                        year=year,
                        doi=doi,
                        pmid=pmid,
                        pmcid=pmcid,
                        resolved=api_meta,
                    )
                    if not api_mismatches:
                        resolved = api_meta
                        mismatches = []

            for mm in mismatches:
                errors.append(f"{prefix}: {mm}")

            records.append(
                {
                    "card_id": cid,
                    "index": idx,
                    "doi": doi,
                    "pmid": pmid,
                    "pmcid": pmcid,
                    "verified": len(mismatches) == 0,
                    "source": resolved.get("source"),
                }
            )
    return records


def validate_all(
    data_dir: str | Path,
    check_network: bool = False,
    xml_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Run all offline (and optional live provenance) validation gates."""
    base = Path(data_dir)
    errors: list[str] = []
    warnings: list[str] = []

    main_path = base / "main_track.json"
    side_path = base / "side_track.json"

    if not main_path.exists():
        errors.append(f"main_track: missing file {main_path}")
    if not side_path.exists():
        errors.append(f"side_track: missing file {side_path}")
    if errors:
        return {
            "valid": False,
            "error_count": len(errors),
            "errors": errors,
            "warnings": warnings,
            "summary": {},
            "network_checks": [],
        }

    main_raw, side_raw = load_kb_tracks(base)
    main_cards, main_sum = _validate_track_file(
        main_raw, "main", MAIN_CATEGORY_IDS, MAIN_ID_RE, errors
    )
    side_cards, side_sum = _validate_track_file(
        side_raw, "side", SIDE_CATEGORY_IDS, SIDE_ID_RE, errors
    )

    all_cards = main_cards + side_cards
    _validate_cross_card_rules(all_cards, errors)

    # Batch R syntax check for populated cards with non-empty R skeleton
    r_items: list[tuple[str, str]] = []
    for card in all_cards:
        if card.get("status") == "populated":
            skel = card.get("code_skeleton") or {}
            r_code = skel.get("r")
            if isinstance(r_code, str) and r_code.strip():
                r_items.append((str(card.get("id") or ""), r_code))
    r_failures = check_r_skeletons_syntax(r_items)
    for cid, msg in sorted(r_failures.items()):
        errors.append(f"{cid}.code_skeleton.r: R syntax check failed: {msg}")

    network_records: list[dict[str, Any]] = []
    if check_network:
        resolved_xml = Path(xml_dir) if xml_dir else None
        network_records = _verify_network_and_xml(all_cards, resolved_xml, errors)

    summary = {
        "main": main_sum,
        "side": side_sum,
        "total_cards": len(all_cards),
        "total_populated": main_sum.get("populated", 0) + side_sum.get("populated", 0),
        "total_skeletons": main_sum.get("待补范例", 0) + side_sum.get("待补范例", 0),
        "total_exemplars": main_sum.get("exemplars", 0) + side_sum.get("exemplars", 0),
    }

    return {
        "valid": len(errors) == 0,
        "error_count": len(errors),
        "errors": errors,
        "warnings": warnings,
        "summary": summary,
        "network_checks": network_records,
    }


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    parser = argparse.ArgumentParser(description="Validate clinical_method_kb JSON SSOT.")
    parser.add_argument("--data-dir", default="data", help="Directory containing main_track.json and side_track.json")
    parser.add_argument("--json-report", default=None, help="Optional path to write JSON validation report")
    parser.add_argument("--check-network", action="store_true", help="Live-verify exemplars against APIs and local XML")
    parser.add_argument(
        "--xml-dir",
        default=None,
        help="Optional read-only archive dir containing xml/PMC*.xml and pmc*.xml",
    )
    args = parser.parse_args(argv)

    result = validate_all(args.data_dir, check_network=args.check_network, xml_dir=args.xml_dir)

    if args.json_report:
        save_json(args.json_report, result)

    s = result.get("summary") or {}
    m = s.get("main") or {}
    sd = s.get("side") or {}
    print(
        f"[validate] main: {m.get('total_cards', 0)} cards "
        f"(populated={m.get('populated', 0)}, 待补范例={m.get('待补范例', 0)}, exemplars={m.get('exemplars', 0)}) | "
        f"side: {sd.get('total_cards', 0)} cards "
        f"(populated={sd.get('populated', 0)}, 待补范例={sd.get('待补范例', 0)}, exemplars={sd.get('exemplars', 0)})"
    )
    if result["valid"]:
        print(f"[validate] PASS (0 errors across {s.get('total_cards', 0)} cards)")
        return 0

    print(f"[validate] FAIL ({result['error_count']} error(s)):", file=sys.stderr)
    for err in result["errors"]:
        print(f"  - {err}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
