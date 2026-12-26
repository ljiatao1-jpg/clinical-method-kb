"""Neutral multi-journal and local-pool candidate method scanner (read-only)."""

from __future__ import annotations

import argparse
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from scripts.schema import (
    compile_term_pattern,
    load_json,
    load_kb_tracks,
    normalize_term,
    save_json,
)
from scripts.validate import (
    HTTP_MAX_RETRIES,
    HTTP_PACING_SEC,
    HTTP_TIMEOUT,
    USER_AGENT,
    build_local_xml_index,
    parse_local_jats_xml,
)

TARGET_JOURNALS: tuple[str, ...] = (
    "New England Journal of Medicine",
    "Lancet",
    "JAMA",
    "BMJ",
    "Nature Medicine",
    "Nature Communications",
    "Circulation",
    "Neurology",
    "American Journal of Epidemiology",
    "International Journal of Epidemiology",
    "eClinicalMedicine",
    "Lancet Regional Health",
)

# Emerging biostatistical/epidemiological methods to watch in online journal abstracts & neutral pool titles
EMERGING_WATCHLIST: tuple[tuple[str, str], ...] = (
    ("Causal Forest", "main"),
    ("Double Machine Learning", "main"),
    ("Super Learner", "main"),
    ("Bayesian Additive Regression Trees", "main"),
    ("Win Ratio", "main"),
    ("Restricted Mean Time Lost", "main"),
    ("Synthetic Control", "main"),
    ("Conformal Prediction", "main"),
    ("Federated Learning", "main"),
    ("Inverse Probability of Censoring Weighting", "main"),
    ("IPCW", "main"),
    ("Bayesian Hierarchical Model", "main"),
    ("Generalized Additive Model", "main"),
    ("Competing Risks Nomogram", "main"),
    ("Negative Control Outcome", "main"),
    ("Disproportionality Analysis", "main"),
    ("Interrupted Time Series", "main"),
    ("Aalen-Johansen", "main"),
    ("Reverse Kaplan-Meier", "main"),
    ("Joint Frailty Model", "main"),
    ("Record Linkage Validation", "side"),
    ("Computable Phenotype Validation", "side"),
)

SIDE_HINT_KEYWORDS = (
    "数据处理",
    "缺失",
    "设计:",
    "前提:",
    "随访完整性",
    "phenotype",
    "coding",
    "linkage",
    "immortal",
    "bias",
    "washout",
    "lookback",
)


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


def _extract_year(pubdate: str) -> int | None:
    m = re.search(r"\b(19\d{2}|20\d{2})\b", str(pubdate or ""))
    return int(m.group(1)) if m else None


def _norm_pmcid(raw: str) -> str:
    val = str(raw or "").strip().upper()
    if not val:
        return ""
    return val if val.startswith("PMC") else f"PMC{val}"


_GENERIC_SINGLE_WORDS: frozenset[str] = frozenset(
    {
        "method",
        "methods",
        "model",
        "models",
        "analysis",
        "analyses",
        "score",
        "scores",
        "test",
        "tests",
        "curve",
        "curves",
        "time",
        "risk",
        "risks",
        "event",
        "events",
        "difference",
        "differences",
        "regression",
        "interaction",
        "interactions",
        "calibration",
        "generalized",
        "proportional",
        "reverse",
        "internal",
        "external",
        "follow-up",
        "imputation",
        "meta",
        "design",
        "effect",
        "effects",
        "rate",
        "rates",
        "ratio",
        "ratios",
        "data",
        "variable",
        "variables",
        "validation",
        "strategies",
        "strategy",
        "approach",
        "families",
        "scale",
        "measure",
        "index",
        "level",
        "bias",
        "control",
        "weighted",
        "weighting",
        "matching",
        "estimation",
        "estimator",
        "linear",
        "counts",
        "count",
        "survival",
        "prediction",
        "modeling",
        "ml",
        "or",
        "hr",
        "rr",
        "rd",
        "pr",
        "cs",
        "fg",
    }
)


def _normalize_punctuation(text: str) -> str:
    return (
        text.replace("／", "/")
        .replace("（", "(")
        .replace("）", ")")
        .replace("＋", "+")
        .replace("、", "/")
        .strip()
    )


def _expand_subterms(text: str) -> list[str]:
    """Normalize full-width punctuation and extract parenthetical/slash/compound sub-terms."""
    s = _normalize_punctuation(text)
    if not s:
        return []

    seeds: list[str] = [s]
    no_parens = re.sub(r"\([^)]*\)", " ", s)
    no_parens = re.sub(r"\s+", " ", no_parens).strip()
    if no_parens and no_parens != s:
        seeds.append(no_parens)
    for m in re.finditer(r"\(([^)]+)\)", s):
        inner = m.group(1).strip()
        if inner:
            seeds.append(inner)

    expanded: list[str] = []
    for item in seeds:
        expanded.append(item)
        if "(" not in item and ")" not in item:
            if "/" in item:
                parts = [p.strip() for p in item.split("/") if p.strip()]
                expanded.extend(parts)
                # Shared Chinese suffix e.g. "内/外部验证策略" or "敏感性/稳健性分析"
                if len(parts) == 2 and not parts[0].isascii() and not parts[1].isascii():
                    for common_suf in ("分析", "验证策略", "验证", "回归", "模型", "估计"):
                        if (
                            parts[1].endswith(common_suf)
                            and not parts[0].endswith(common_suf)
                            and len(parts[0]) <= 5
                        ):
                            expanded.append(parts[0] + common_suf)
            if "&" in item:
                parts = [p.strip() for p in item.split("&") if p.strip()]
                expanded.extend(parts)
                # Shared English suffix e.g. "Internal & External Validation Strategies"
                if len(parts) == 2 and len(parts[0].split()) == 1 and len(parts[1].split()) >= 2:
                    rest = parts[1].split(None, 1)[1]
                    expanded.append(f"{parts[0]} {rest}")
                    rest_words = rest.split()
                    if len(rest_words) >= 2 and rest_words[-1].lower() in (
                        "strategies",
                        "strategy",
                        "design",
                        "models",
                        "model",
                    ):
                        expanded.append(f"{parts[0]} {' '.join(rest_words[:-1])}")
                        expanded.append(f"{parts[1].split()[0]} {' '.join(rest_words[:-1])}")
            if "与" in item and not item.isascii():
                for part in item.split("与"):
                    part = part.strip()
                    if len(part) >= 2:
                        expanded.append(part)
            # Split mixed-script CJK + ASCII acronym boundaries (e.g. "广义估计方程 GEE", "OLS 线性回归")
            m_tail = re.match(r"^([^\x00-\x7F].*?)\s+([A-Za-z][A-Za-z0-9/\-]{1,12})$", item)
            if m_tail:
                expanded.append(m_tail.group(1).strip())
                expanded.append(m_tail.group(2).strip())
            m_head = re.match(r"^([A-Za-z][A-Za-z0-9/\-]{1,12})\s+([^\x00-\x7F].*)$", item)
            if m_head:
                expanded.append(m_head.group(1).strip())
                expanded.append(m_head.group(2).strip())

    # Strip common generic wrappers on sufficiently specific terms
    extra: list[str] = []
    for item in expanded:
        if not item.isascii() and len(item) >= 4:
            for suf in ("模型", "设计", "策略", "回归"):
                if item.endswith(suf) and len(item) - len(suf) >= 3:
                    extra.append(item[: -len(suf)])
            if item.startswith("系统") and len(item) >= 6:
                extra.append(item[2:])
        if item.isascii() and len(item.split()) >= 2:
            words = item.split()
            if (
                words[-1].lower() in ("models", "model", "strategies", "strategy", "design", "families")
                and len(words) >= 3
            ):
                extra.append(" ".join(words[:-1]))
            if (
                words[-1].lower().endswith("s")
                and len(words[-1]) > 4
                and not words[-1].lower().endswith("ss")
            ):
                extra.append(" ".join([*words[:-1], words[-1][:-1]]))
    expanded.extend(extra)

    seen: set[str] = set()
    result: list[str] = []
    for x in expanded:
        nx = normalize_term(x)
        if nx and len(nx) >= 2 and nx not in seen:
            seen.add(nx)
            result.append(x)
    return result


def _is_short_uppercase_acronym(text: str) -> bool:
    return text.isascii() and 2 <= len(text) <= 4 and text.isupper() and bool(re.fullmatch(r"[A-Z0-9]+", text))


def _build_kb_index(kb_dir: Path) -> tuple[set[str], set[str], list[re.Pattern[str]]]:
    main_data, side_data = load_kb_tracks(kb_dir)
    all_cards = list(main_data.get("cards", [])) + list(side_data.get("cards", []))
    known_norms: set[str] = set()
    known_acronyms: set[str] = set()
    patterns: list[re.Pattern[str]] = []
    for card in all_cards:
        raw_terms = [card.get("tag_name", ""), card.get("name_zh", ""), card.get("name_en", "")]
        raw_terms.extend(card.get("aliases") or [])
        for raw_term in raw_terms:
            if not isinstance(raw_term, str) or not raw_term.strip():
                continue
            for sub in _expand_subterms(raw_term):
                nt = normalize_term(sub)
                if _is_short_uppercase_acronym(sub):
                    known_acronyms.add(sub)
                    if len(sub) >= 3 and sub not in ("OLS", "GLM", "ROC", "AUC"):
                        pat = compile_term_pattern(sub)
                        if pat is not None:
                            patterns.append(pat)
                    continue
                if nt in _GENERIC_SINGLE_WORDS:
                    continue
                known_norms.add(nt)
                words = nt.split()
                if (len(words) >= 2 and len(nt) >= 8) or (not sub.isascii() and len(nt) >= 3):
                    pat = compile_term_pattern(sub)
                    if pat is not None:
                        patterns.append(pat)
    return known_norms, known_acronyms, patterns


def _is_known_in_kb(
    term: str,
    aliases: list[str],
    known_norms: set[str],
    kb_patterns: list[re.Pattern[str]],
    known_acronyms: set[str] | None = None,
) -> bool:
    acronyms = known_acronyms or set()
    # Check ALL aliases (no [:10] slice) with full-width punctuation normalization and sub-term splitting
    for cand in [term, *aliases]:
        if not isinstance(cand, str) or not cand.strip():
            continue
        for sub in _expand_subterms(cand):
            if sub in acronyms:
                return True
            if normalize_term(sub) in known_norms:
                return True
    # Check boundary-aware patterns on the canonical node name and its expanded sub-terms
    for probe in _expand_subterms(term):
        for pat in kb_patterns:
            if pat.search(probe):
                return True
    return False


def _suggest_track(branch: str, term: str) -> str:
    combined = f"{branch} {term}".lower()
    if any(k in combined for k in SIDE_HINT_KEYWORDS):
        return "side"
    return "main"


def _load_neutral_pool(pool_dir: Path) -> tuple[int, dict[str, dict[str, Any]], dict[str, Any]]:
    unique_pmcids: set[str] = set()
    for fname in ("pool_neutral.json", "pool_neutral_b2.json", "pool_neutral_b3.json"):
        fpath = pool_dir / fname
        if fpath.exists():
            pdata = load_json(fpath)
            pool_map = pdata.get("pool") or {}
            for pid in pool_map.keys():
                unique_pmcids.add(_norm_pmcid(str(pid)))

    triage_by_pmcid: dict[str, dict[str, Any]] = {}
    triage_path = pool_dir / "triage_neutral_all.json"
    if triage_path.exists():
        triage_rows = load_json(triage_path)
        if isinstance(triage_rows, list):
            for row in triage_rows:
                if isinstance(row, dict) and row.get("pmcid"):
                    triage_by_pmcid[_norm_pmcid(str(row["pmcid"]))] = row

    registry: dict[str, Any] = {}
    reg_path = pool_dir / "method_alias_registry.json"
    if reg_path.exists():
        registry = load_json(reg_path)
        if not unique_pmcids and isinstance(registry.get("n_docs"), int):
            unique_pmcids = {f"DOC_{i}" for i in range(registry["n_docs"])}

    return len(unique_pmcids) or int(registry.get("n_docs") or 0), triage_by_pmcid, registry


def _fetch_online_journal_papers(years: int, max_per_journal: int) -> list[dict[str, Any]]:
    """Query EuropePMC for recent papers across TARGET_JOURNALS."""
    current_year = datetime.now(timezone.utc).year
    min_year = max(1950, current_year - max(1, years) + 1)
    papers: list[dict[str, Any]] = []
    last_ts = 0.0
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}

    for journal in TARGET_JOURNALS:
        query = (
            f'JOURNAL:"{journal}" AND PUB_YEAR:[{min_year} TO {current_year}] '
            f'AND (cohort OR registry OR "observational" OR "propensity" OR "survival" OR "prediction")'
        )
        for attempt in range(HTTP_MAX_RETRIES):
            elapsed = time.monotonic() - last_ts
            if elapsed < HTTP_PACING_SEC:
                time.sleep(HTTP_PACING_SEC - elapsed)
            last_ts = time.monotonic()
            try:
                resp = requests.get(
                    "https://www.ebi.ac.uk/europepmc/webservices/rest/search",
                    params={
                        "query": query,
                        "format": "json",
                        "resultType": "core",
                        "pageSize": min(max_per_journal, 50),
                    },
                    headers=headers,
                    timeout=HTTP_TIMEOUT,
                )
                if resp.status_code == 200:
                    results = resp.json().get("resultList", {}).get("result") or []
                    for rec in results:
                        pub_year = rec.get("pubYear")
                        y = int(str(pub_year)[:4]) if pub_year and str(pub_year)[:4].isdigit() else current_year
                        papers.append(
                            {
                                "doi": (rec.get("doi") or "").strip(),
                                "pmid": str(rec.get("pmid") or "").strip(),
                                "pmcid": _norm_pmcid(str(rec.get("pmcid") or "")),
                                "title": (rec.get("title") or "").strip(),
                                "journal": journal,
                                "year": y,
                                "abstract": (rec.get("abstractText") or "").strip(),
                            }
                        )
                    break
                if resp.status_code in (429, 500, 502, 503, 504):
                    time.sleep((attempt + 1) * 1.0)
                    continue
                break
            except requests.RequestException:
                if attempt + 1 < HTTP_MAX_RETRIES:
                    time.sleep((attempt + 1) * 1.0)
                    continue
                break
    return papers


def scan_candidates(
    *,
    years: int = 5,
    max_per_journal: int = 25,
    pool_dir: str | Path = r"D:\antigravity工作目录\method_kg",
    kb_dir: str | Path = "data",
    offline: bool = False,
) -> dict[str, Any]:
    """Scan local neutral pool (and optionally online journals) for candidate methods not yet in KB."""
    pool_path = Path(pool_dir)
    kb_path = Path(kb_dir)

    known_norms, known_acronyms, kb_patterns = _build_kb_index(kb_path)
    n_pool_docs, triage_by_pmcid, registry = _load_neutral_pool(pool_path)
    xml_index = build_local_xml_index(pool_path)

    candidates_map: dict[str, dict[str, Any]] = {}
    candidate_alias_to_key: dict[str, str] = {}
    candidate_texts_by_key: dict[str, list[str]] = {}

    def _register_candidate_terms(cand_key: str, raw_terms: list[str]) -> None:
        texts = candidate_texts_by_key.setdefault(cand_key, [])
        for raw in raw_terms:
            if not isinstance(raw, str) or not raw.strip():
                continue
            texts.append(raw)
            for sub in _expand_subterms(raw):
                candidate_alias_to_key.setdefault(normalize_term(sub), cand_key)

    def _find_overlapping_candidate(term: str, pat: re.Pattern[str]) -> str | None:
        for sub in _expand_subterms(term):
            existing_key = candidate_alias_to_key.get(normalize_term(sub))
            if existing_key:
                return existing_key
        for cand_key, texts in candidate_texts_by_key.items():
            for txt in texts:
                if pat.search(txt):
                    return cand_key
        return None

    def _enrich_local_sample(pmcid_norm: str, fallback_snippet: str) -> dict[str, Any]:
        row = triage_by_pmcid.get(pmcid_norm) or {}
        doi = ""
        pmid = ""
        title = str(row.get("title") or "")
        journal = str(row.get("journal") or "")
        year = _extract_year(str(row.get("pubdate") or "")) or 2025
        if pmcid_norm in xml_index:
            parsed = parse_local_jats_xml(xml_index[pmcid_norm])
            if parsed:
                doi = parsed.get("doi") or doi
                pmid = parsed.get("pmid") or pmid
                title = parsed.get("title") or title
                if parsed.get("journals"):
                    journal = parsed["journals"][0]
                if parsed.get("year"):
                    year = parsed["year"]
        return {
            "doi": doi,
            "pmid": pmid,
            "pmcid": pmcid_norm,
            "title": title,
            "journal": journal,
            "year": year,
            "snippet": fallback_snippet,
        }

    # 1) Evaluate empirical nodes from method_alias_registry.json
    nodes = registry.get("nodes") or {}
    for node_name, info in nodes.items():
        if not isinstance(info, dict):
            continue
        branch = str(info.get("branch") or "")
        # Skip pure descriptive group comparison tests marked "[描述层：登记不建卡]" style
        if branch.startswith("描述:组间比较") or branch.startswith("描述:分布与正态性"):
            continue
        aliases = [str(a) for a in (info.get("aliases") or []) if isinstance(a, str)]
        if _is_known_in_kb(node_name, aliases, known_norms, kb_patterns, known_acronyms):
            continue

        norm_key = normalize_term(node_name)
        pmcids = [_norm_pmcid(str(p)) for p in (info.get("pmcids") or [])]
        sample_papers = [
            _enrich_local_sample(pid, f"Neutral pool node match: {node_name} ({branch})")
            for pid in pmcids[:5]
        ]
        candidates_map[norm_key] = {
            "method_term": node_name,
            "normalized_key": norm_key,
            "paper_count": int(info.get("n_papers") or len(pmcids)),
            "suggested_track": _suggest_track(branch, node_name),
            "status": "novel_candidate",
            "sample_papers": sample_papers,
        }
        _register_candidate_terms(norm_key, [node_name, *aliases])

    # 2) Scan watchlist terms across local triage titles + (if online) recent top-journal abstracts
    online_papers: list[dict[str, Any]] = []
    if not offline:
        online_papers = _fetch_online_journal_papers(years=years, max_per_journal=max_per_journal)

    local_docs = [
        {
            "doi": "",
            "pmid": "",
            "pmcid": pid,
            "title": str(row.get("title") or ""),
            "journal": str(row.get("journal") or ""),
            "year": _extract_year(str(row.get("pubdate") or "")) or 2025,
            "abstract": "",
        }
        for pid, row in triage_by_pmcid.items()
    ]
    searchable_docs = local_docs + online_papers

    for term, track in EMERGING_WATCHLIST:
        if _is_known_in_kb(term, [], known_norms, kb_patterns, known_acronyms):
            continue
        pat = compile_term_pattern(term)
        if pat is None:
            continue
        norm_key = normalize_term(term)
        existing_key = norm_key if norm_key in candidates_map else _find_overlapping_candidate(term, pat)
        matched_samples: list[dict[str, Any]] = []
        match_count = 0
        for doc in searchable_docs:
            text = f"{doc.get('title', '')} {doc.get('abstract', '')}"
            m = pat.search(text)
            if m:
                match_count += 1
                if len(matched_samples) < 5:
                    start = max(0, m.start() - 40)
                    end = min(len(text), m.end() + 80)
                    snippet = re.sub(r"\s+", " ", text[start:end]).strip()
                    sample = {
                        "doi": doc.get("doi", ""),
                        "pmid": doc.get("pmid", ""),
                        "pmcid": doc.get("pmcid", ""),
                        "title": doc.get("title", ""),
                        "journal": doc.get("journal", ""),
                        "year": doc.get("year") or 2025,
                        "snippet": snippet,
                    }
                    if sample["pmcid"] and not sample["doi"] and sample["pmcid"] in xml_index:
                        parsed = parse_local_jats_xml(xml_index[sample["pmcid"]])
                        if parsed:
                            sample["doi"] = parsed.get("doi") or ""
                            sample["pmid"] = parsed.get("pmid") or ""
                    matched_samples.append(sample)
        if existing_key:
            existing = candidates_map[existing_key]
            existing["paper_count"] = max(int(existing["paper_count"]), match_count)
            seen_ids = {
                (s.get("pmcid") or "", (s.get("doi") or "").lower(), s.get("title") or "")
                for s in existing["sample_papers"]
            }
            for sample in matched_samples:
                if len(existing["sample_papers"]) >= 5:
                    break
                sig = (sample.get("pmcid") or "", (sample.get("doi") or "").lower(), sample.get("title") or "")
                if sig not in seen_ids:
                    existing["sample_papers"].append(sample)
                    seen_ids.add(sig)
            _register_candidate_terms(existing_key, [term])
            continue
        if match_count > 0:
            candidates_map[norm_key] = {
                "method_term": term,
                "normalized_key": norm_key,
                "paper_count": match_count,
                "suggested_track": track,
                "status": "novel_candidate",
                "sample_papers": matched_samples,
            }
            _register_candidate_terms(norm_key, [term])

    candidates = sorted(
        candidates_map.values(),
        key=lambda item: (-int(item["paper_count"]), item["method_term"]),
    )

    return {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mode": "offline" if offline else "online",
        "journals_queried": [] if offline else list(TARGET_JOURNALS),
        "pool_stats": {
            "neutral_pool_docs": n_pool_docs,
            "kb_known_terms": len(known_norms) + len(known_acronyms),
        },
        "candidates": candidates,
    }


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    parser = argparse.ArgumentParser(description="Scan top journals and local neutral pool for candidate methods.")
    parser.add_argument("--years", type=int, default=5, help="Lookback window in years for online scan")
    parser.add_argument("--max-per-journal", type=int, default=25, help="Max online records per journal")
    parser.add_argument(
        "--pool-dir",
        default=r"D:\antigravity工作目录\method_kg",
        help="Read-only neutral pool archive directory",
    )
    parser.add_argument("--kb-dir", default="data", help="KB data directory (read-only)")
    parser.add_argument("--offline", action="store_true", help="Strictly offline mode (zero network calls)")
    parser.add_argument("--out", default="docs/candidate_methods.json", help="Output JSON path")
    args = parser.parse_args(argv)

    result = scan_candidates(
        years=args.years,
        max_per_journal=args.max_per_journal,
        pool_dir=args.pool_dir,
        kb_dir=args.kb_dir,
        offline=args.offline,
    )
    save_json(args.out, result, indent=2)
    print(
        f"[scan_journals] mode={result['mode']} | pool_docs={result['pool_stats']['neutral_pool_docs']} | "
        f"kb_known_terms={result['pool_stats']['kb_known_terms']} | "
        f"candidates={len(result['candidates'])} -> {args.out}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
