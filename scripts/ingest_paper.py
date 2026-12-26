"""Single/batch paper ingestion validator and atomic applier for clinical_method_kb."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from scripts.build import build_all
from scripts.schema import (
    compile_term_pattern,
    half_width,
    load_json,
    load_kb_tracks,
    normalize_term,
    save_json,
)
from scripts.validate import (
    build_local_xml_index,
    resolve_paper_metadata,
    validate_all,
)

DOI_EXTRACT_RE = re.compile(r"\b(10\.\d{4,9}/[^\s\],;>)\"']+)")
PMCID_EXTRACT_RE = re.compile(r"\b(PMC\d{4,})\b", re.IGNORECASE)
PMID_EXTRACT_RE = re.compile(r"\bPMID[:\s]+(\d{5,})\b", re.IGNORECASE)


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


def _trim_to_visual_width(text: str, max_visual: int) -> str:
    clean = re.sub(r"\s+", " ", text).strip()
    if half_width(clean) <= 2 * max_visual:
        return clean
    out: list[str] = []
    used = 0
    limit = 2 * max_visual - 3  # leave room for "..."
    for ch in clean:
        w = 1 if ord(ch) < 128 else 2
        if used + w > limit:
            break
        out.append(ch)
        used += w
    return "".join(out).rstrip() + "..."


def _extract_pdf_text(pdf_path: Path) -> str:
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    if not pdf_path.is_file():
        raise OSError(f"PDF path is not a regular file: {pdf_path}")
    try:
        import fitz  # type: ignore

        doc = fitz.open(str(pdf_path))
        chunks = [page.get_text("text") for page in doc]
        doc.close()
        text = "\n".join(chunks).strip()
        if text:
            return text
    except Exception:
        pass

    try:
        from pypdf import PdfReader  # type: ignore

        reader = PdfReader(str(pdf_path))
        chunks = [(page.extract_text() or "") for page in reader.pages]
        return "\n".join(chunks).strip()
    except Exception as exc:
        raise RuntimeError(f"Failed to extract text from PDF {pdf_path}: {exc}") from exc


def _collect_kb_identifiers(
    main_data: dict[str, Any],
    side_data: dict[str, Any],
    target_card: str | None = None,
) -> tuple[dict[str, dict[str, Any]], dict[str, str], dict[str, str]]:
    """Index existing cards and exemplar identifiers."""
    cards_by_id: dict[str, dict[str, Any]] = {}
    all_cards = list(main_data.get("cards", [])) + list(side_data.get("cards", []))
    for c in all_cards:
        cards_by_id[c["id"]] = c

    scope_cards = [cards_by_id[target_card]] if (target_card and target_card in cards_by_id) else all_cards
    seen_dois: dict[str, str] = {}
    seen_pmids: dict[str, str] = {}
    seen_pmcids: dict[str, str] = {}
    for card in scope_cards:
        cid = card["id"]
        for ex in card.get("exemplars") or []:
            doi = str(ex.get("doi") or "").strip().lower()
            pmid = str(ex.get("pmid") or "").strip()
            pmcid = str(ex.get("pmcid") or "").strip().upper()
            if doi:
                seen_dois[doi] = cid
            if pmid:
                seen_pmids[pmid] = cid
            if pmcid:
                seen_pmcids[pmcid] = cid
    return cards_by_id, seen_dois, seen_pmids | seen_pmcids


def _check_identifier_duplicate(
    *,
    doi: str = "",
    pmid: str = "",
    pmcid: str = "",
    main_data: dict[str, Any],
    side_data: dict[str, Any],
    target_card: str | None = None,
) -> dict[str, Any] | None:
    cards_by_id, seen_dois, seen_ids = _collect_kb_identifiers(main_data, side_data, target_card=target_card)
    if target_card and target_card not in cards_by_id:
        return None
    d_norm = doi.strip().lower()
    p_norm = pmid.strip()
    pmc_norm = pmcid.strip().upper()
    if pmc_norm and not pmc_norm.startswith("PMC") and pmc_norm.isdigit():
        pmc_norm = f"PMC{pmc_norm}"

    reasons: list[str] = []
    matched_card: str | None = None
    if d_norm and d_norm in seen_dois:
        matched_card = seen_dois[d_norm]
        reasons.append(f"DOI {doi} already exists in {matched_card}")
    if p_norm and p_norm in seen_ids:
        matched_card = seen_ids[p_norm]
        reasons.append(f"PMID {pmid} already exists in {matched_card}")
    if pmc_norm and pmc_norm in seen_ids:
        matched_card = seen_ids[pmc_norm]
        reasons.append(f"PMCID {pmc_norm} already exists in {matched_card}")

    if reasons:
        return {
            "status": "duplicate_rejected",
            "target_card": target_card or matched_card,
            "matched_card": matched_card,
            "reasons": reasons,
        }
    return None


def _check_new_card_duplicate(
    new_card: dict[str, Any],
    main_data: dict[str, Any],
    side_data: dict[str, Any],
) -> dict[str, Any] | None:
    all_cards = list(main_data.get("cards", [])) + list(side_data.get("cards", []))
    existing_ids = {c["id"] for c in all_cards}
    existing_terms: dict[str, str] = {}
    for c in all_cards:
        for fld in (c.get("tag_name"), c.get("name_zh"), c.get("name_en"), *(c.get("aliases") or [])):
            if isinstance(fld, str) and fld.strip():
                existing_terms[normalize_term(fld)] = c["id"]

    reasons: list[str] = []
    cid = str(new_card.get("id") or "").strip()
    if cid in existing_ids:
        reasons.append(f"Card ID {cid} already exists")
    for fld in (
        new_card.get("tag_name"),
        new_card.get("name_zh"),
        new_card.get("name_en"),
        *(new_card.get("aliases") or []),
    ):
        if isinstance(fld, str) and fld.strip():
            nt = normalize_term(fld)
            if nt in existing_terms:
                reasons.append(f"Term {fld!r} collides with existing card {existing_terms[nt]}")

    for ex in new_card.get("exemplars") or []:
        if isinstance(ex, dict):
            dup = _check_identifier_duplicate(
                doi=str(ex.get("doi") or ""),
                pmid=str(ex.get("pmid") or ""),
                pmcid=str(ex.get("pmcid") or ""),
                main_data=main_data,
                side_data=side_data,
                target_card=None,
            )
            if dup:
                reasons.extend(dup["reasons"])

    if reasons:
        return {
            "status": "duplicate_rejected",
            "target_card": cid or None,
            "reasons": reasons,
        }
    return None


def _match_cards_in_text(text: str, all_cards: list[dict[str, Any]]) -> list[dict[str, Any]]:
    matches: list[dict[str, Any]] = []
    if not text.strip():
        return matches
    for card in all_cards:
        terms = [card.get("name_en", ""), *(card.get("aliases") or [])]
        hits: list[str] = []
        for term in terms:
            if not isinstance(term, str) or len(term.strip()) < 2:
                continue
            pat = compile_term_pattern(term)
            if pat and pat.search(text):
                hits.append(term)
        if hits:
            matches.append(
                {
                    "card_id": card["id"],
                    "tag_name": card["tag_name"],
                    "status": card["status"],
                    "matched_terms": hits[:5],
                    "score": len(hits),
                }
            )
    matches.sort(key=lambda x: (-x["score"], x["card_id"]))
    return matches


def _evaluate_contribution(
    *,
    target_card: dict[str, Any] | None,
    matched_cards: list[dict[str, Any]],
    text: str,
) -> str:
    if target_card is not None:
        if target_card.get("status") == "待补范例":
            return "missing_exemplar"
        if len(matched_cards) >= 2:
            return "innovative_combo"
        if re.search(r"\b(modified|penalized|weighted|doubly robust|extension|variant)\b", text, re.IGNORECASE):
            return "new_variant"
        return "missing_exemplar"
    if not matched_cards:
        return "new_method"
    if any(m["status"] == "待补范例" for m in matched_cards[:2]):
        return "missing_exemplar"
    if len(matched_cards) >= 2:
        return "innovative_combo"
    return "new_variant"


def _build_exemplar_from_meta(meta: dict[str, Any], target_card: dict[str, Any]) -> dict[str, Any]:
    src = str(meta.get("source") or "europepmc")
    if src.startswith("local_xml"):
        verified_via = "local_xml"
    elif src in ("pubmed", "europepmc", "crossref"):
        verified_via = src
    else:
        verified_via = "multi_api"
    title = meta.get("title") or "Untitled clinical methodology paper"
    journals = meta.get("journals") or []
    journal = journals[0] if journals else "Unknown Journal"
    year = meta.get("year") if isinstance(meta.get("year"), int) else 2025
    highlight = _trim_to_visual_width(f"{target_card['tag_name']}实证应用: {title}", 45)
    return {
        "title": title,
        "doi": meta.get("doi") or "",
        "pmid": meta.get("pmid") or "",
        "pmcid": meta.get("pmcid") or "",
        "journal": journal,
        "year": year,
        "highlight": highlight,
        "verified_via": verified_via,
        "verification_note": f"Resolved via {src}; candidate exemplar for {target_card['id']} ({target_card['name_en']}).",
    }


def _apply_atomically(
    *,
    data_dir: Path,
    main_data: dict[str, Any],
    side_data: dict[str, Any],
    updater: Any,
) -> dict[str, Any]:
    """Backup data/*.json, apply update, run validate.py + build.py, rollback on any error."""
    main_path = data_dir / "main_track.json"
    side_path = data_dir / "side_track.json"
    repo_root = data_dir.resolve().parent
    docs_dir = repo_root / "docs"
    template_path = repo_root / "templates" / "index.html"
    if not template_path.exists():
        template_path = Path(__file__).resolve().parent.parent / "templates" / "index.html"
    out_html_path = repo_root / "index.html"

    with tempfile.TemporaryDirectory(prefix="cmkb_backup_") as tmpdir:
        bak_dir = Path(tmpdir)
        bak_main = bak_dir / "main_track.json"
        bak_side = bak_dir / "side_track.json"
        shutil.copy2(main_path, bak_main)
        shutil.copy2(side_path, bak_side)
        try:
            updater(main_data, side_data)
            save_json(main_path, main_data, indent=2)
            save_json(side_path, side_data, indent=2)

            val_res = validate_all(data_dir, check_network=False)
            if not val_res["valid"]:
                raise ValueError(
                    "Validation gate failed after ingest:\n"
                    + "\n".join(f"  - {e}" for e in val_res["errors"])
                )

            build_res = build_all(
                data_dir=data_dir,
                docs_dir=docs_dir,
                template_path=template_path,
                out_html_path=out_html_path,
                skip_validate=True,
            )
            return {"validation": val_res["summary"], "build": build_res}
        except Exception:
            shutil.copy2(bak_main, main_path)
            shutil.copy2(bak_side, side_path)
            raise


def run_ingest(args: argparse.Namespace) -> tuple[int, dict[str, Any]]:
    data_dir = Path(args.data_dir)
    try:
        main_data, side_data = load_kb_tracks(data_dir)
    except (FileNotFoundError, OSError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        return 1, {"status": "error", "message": f"Failed to load KB tracks from {data_dir}: {exc}"}
    all_cards = list(main_data.get("cards", [])) + list(side_data.get("cards", []))
    cards_by_id = {c["id"]: c for c in all_cards}

    target_card_id: str | None = args.target_card
    json_payload: dict[str, Any] | None = None

    if args.json:
        try:
            json_payload = load_json(args.json)
        except FileNotFoundError:
            return 1, {"status": "error", "message": f"JSON file not found: {args.json}"}
        except json.JSONDecodeError as exc:
            return 1, {"status": "error", "message": f"Invalid JSON file {args.json}: {exc}"}
        except (OSError, UnicodeDecodeError) as exc:
            return 1, {"status": "error", "message": f"Could not read JSON file {args.json}: {exc}"}
        if not isinstance(json_payload, dict):
            return 1, {"status": "error", "message": "--json file must contain a JSON object"}
        if "target_card" in json_payload and "exemplar" in json_payload:
            j_target = str(json_payload["target_card"])
            if target_card_id and target_card_id != j_target:
                return 1, {
                    "status": "error",
                    "message": f"Conflicting target_card: CLI={target_card_id} vs JSON={j_target}",
                }
            target_card_id = j_target

    if target_card_id and target_card_id not in cards_by_id:
        return 1, {"status": "error", "message": f"Target card not found: {target_card_id}"}

    # 1) Local duplicate pre-check BEFORE any network call
    if json_payload is not None:
        if "new_card" in json_payload:
            new_card = json_payload["new_card"]
            dup = _check_new_card_duplicate(new_card, main_data, side_data)
            if dup:
                return 2, dup
            contribution = "new_method"
            summary: dict[str, Any] = {
                "status": "ready" if not args.apply else "applied",
                "contribution": contribution,
                "mode": "apply" if args.apply else "dry-run",
                "new_card_id": new_card.get("id"),
            }
            if not args.apply:
                return 0, summary
            try:
                def _add_card(m: dict[str, Any], s: dict[str, Any]) -> None:
                    track = new_card.get("track")
                    if track == "main":
                        m["cards"].append(new_card)
                    elif track == "side":
                        s["cards"].append(new_card)
                    else:
                        raise ValueError(f"Invalid new_card.track: {track!r}")

                apply_info = _apply_atomically(
                    data_dir=data_dir, main_data=main_data, side_data=side_data, updater=_add_card
                )
                summary["apply_result"] = apply_info
                return 0, summary
            except Exception as exc:
                return 1, {"status": "rolled_back", "message": str(exc)}

        if "exemplar" in json_payload and target_card_id:
            ex = json_payload["exemplar"]
            dup = _check_identifier_duplicate(
                doi=str(ex.get("doi") or ""),
                pmid=str(ex.get("pmid") or ""),
                pmcid=str(ex.get("pmcid") or ""),
                main_data=main_data,
                side_data=side_data,
                target_card=target_card_id,
            )
            if dup:
                return 2, dup
            target_card = cards_by_id[target_card_id]
            contribution = _evaluate_contribution(
                target_card=target_card,
                matched_cards=[],
                text=f"{ex.get('title', '')} {ex.get('highlight', '')}",
            )
            summary = {
                "status": "ready" if not args.apply else "applied",
                "contribution": contribution,
                "mode": "apply" if args.apply else "dry-run",
                "target_card": target_card_id,
                "exemplar": ex,
            }
            if not args.apply:
                return 0, summary
            try:
                def _add_ex(m: dict[str, Any], s: dict[str, Any]) -> None:
                    for c in m["cards"] + s["cards"]:
                        if c["id"] == target_card_id:
                            c["exemplars"].append(ex)
                            return
                    raise KeyError(target_card_id)

                apply_info = _apply_atomically(
                    data_dir=data_dir, main_data=main_data, side_data=side_data, updater=_add_ex
                )
                summary["apply_result"] = apply_info
                return 0, summary
            except Exception as exc:
                return 1, {"status": "rolled_back", "message": str(exc)}

        return 1, {
            "status": "error",
            "message": "--json must contain either {'target_card', 'exemplar'} or {'new_card'}",
        }

    # Check supplied DOI/PMID/PMCID locally before network/PDF resolution
    cli_doi = (args.doi or "").strip()
    cli_pmid = (args.pmid or "").strip()
    cli_pmcid = (args.pmcid or "").strip().upper()
    if cli_pmcid and not cli_pmcid.startswith("PMC") and cli_pmcid.isdigit():
        cli_pmcid = f"PMC{cli_pmcid}"

    dup = _check_identifier_duplicate(
        doi=cli_doi,
        pmid=cli_pmid,
        pmcid=cli_pmcid,
        main_data=main_data,
        side_data=side_data,
        target_card=target_card_id,
    )
    if dup:
        return 2, dup

    # Extract text/identifiers from PDF if supplied
    pdf_text = ""
    if args.pdf:
        try:
            pdf_text = _extract_pdf_text(Path(args.pdf))
        except FileNotFoundError:
            return 1, {"status": "error", "message": f"PDF file not found: {args.pdf}"}
        except (OSError, RuntimeError, ValueError) as exc:
            return 1, {"status": "error", "message": f"Could not read PDF file {args.pdf}: {exc}"}
        if not cli_doi:
            dm = DOI_EXTRACT_RE.search(pdf_text)
            if dm:
                cli_doi = dm.group(1).rstrip(".")
        if not cli_pmcid:
            pmcm = PMCID_EXTRACT_RE.search(pdf_text)
            if pmcm:
                cli_pmcid = pmcm.group(1).upper()
        if not cli_pmid:
            pmm = PMID_EXTRACT_RE.search(pdf_text)
            if pmm:
                cli_pmid = pmm.group(1)

        dup = _check_identifier_duplicate(
            doi=cli_doi,
            pmid=cli_pmid,
            pmcid=cli_pmcid,
            main_data=main_data,
            side_data=side_data,
            target_card=target_card_id,
        )
        if dup:
            return 2, dup

    xml_index = build_local_xml_index(Path(args.xml_dir) if args.xml_dir else None)
    meta = None
    if cli_doi or cli_pmid or cli_pmcid:
        meta = resolve_paper_metadata(
            doi=cli_doi,
            pmid=cli_pmid,
            pmcid=cli_pmcid,
            xml_index=xml_index,
            allow_network=True,
        )
        if meta:
            dup = _check_identifier_duplicate(
                doi=meta.get("doi") or "",
                pmid=meta.get("pmid") or "",
                pmcid=meta.get("pmcid") or "",
                main_data=main_data,
                side_data=side_data,
                target_card=target_card_id,
            )
            if dup:
                return 2, dup

    if not meta and not pdf_text:
        return 1, {
            "status": "error",
            "message": f"Could not resolve paper metadata for doi={cli_doi!r} pmid={cli_pmid!r} pmcid={cli_pmcid!r}",
        }

    combined_text = " ".join(
        part
        for part in (
            (meta or {}).get("title", ""),
            (meta or {}).get("abstract", ""),
            (meta or {}).get("body", ""),
            pdf_text,
        )
        if part
    )
    matched_cards = _match_cards_in_text(combined_text, all_cards)
    target_card = cards_by_id.get(target_card_id) if target_card_id else None
    contribution = _evaluate_contribution(
        target_card=target_card,
        matched_cards=matched_cards,
        text=combined_text,
    )

    result_payload: dict[str, Any] = {
        "status": "ready" if not args.apply else "applied",
        "mode": "apply" if args.apply else "dry-run",
        "contribution": contribution,
        "target_card": target_card_id,
        "resolved_metadata": {
            "doi": (meta or {}).get("doi") or cli_doi,
            "pmid": (meta or {}).get("pmid") or cli_pmid,
            "pmcid": (meta or {}).get("pmcid") or cli_pmcid,
            "title": (meta or {}).get("title") or "",
            "journal": ((meta or {}).get("journals") or [""])[0],
            "year": (meta or {}).get("year"),
            "source": (meta or {}).get("source") or ("pdf" if pdf_text else ""),
        },
        "candidate_cards": matched_cards[:5],
    }

    if not args.apply:
        return 0, result_payload

    if not target_card_id or not target_card:
        return 1, {
            "status": "error",
            "message": "--apply requires --target-card (or --json with target_card / new_card)",
        }

    if not meta:
        return 1, {
            "status": "error",
            "message": "Cannot --apply from raw PDF without resolved DOI and PMID/PMCID metadata; supply --json instead.",
        }

    new_exemplar = _build_exemplar_from_meta(meta, target_card)
    try:
        def _append_ex(m: dict[str, Any], s: dict[str, Any]) -> None:
            for c in m["cards"] + s["cards"]:
                if c["id"] == target_card_id:
                    c["exemplars"].append(new_exemplar)
                    return
            raise KeyError(target_card_id)

        apply_info = _apply_atomically(
            data_dir=data_dir, main_data=main_data, side_data=side_data, updater=_append_ex
        )
        result_payload["exemplar"] = new_exemplar
        result_payload["apply_result"] = apply_info
        return 0, result_payload
    except Exception as exc:
        return 1, {"status": "rolled_back", "message": str(exc)}


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    parser = argparse.ArgumentParser(description="Validate and ingest a paper into clinical_method_kb.")
    src_group = parser.add_mutually_exclusive_group(required=True)
    src_group.add_argument("--doi", help="Paper DOI")
    src_group.add_argument("--pmid", help="PubMed ID")
    src_group.add_argument("--pmcid", help="PMC ID (e.g. PMC10016347)")
    src_group.add_argument("--pdf", help="Path to local PDF file")
    src_group.add_argument("--json", help="Path to structured ingestion JSON")

    parser.add_argument("--target-card", default=None, help="Target KB card ID (e.g. M2-01)")
    parser.add_argument("--data-dir", default="data", help="KB data directory")
    parser.add_argument(
        "--xml-dir",
        default=r"D:\antigravity工作目录\method_kg",
        help="Optional read-only directory containing local PMC XML files",
    )

    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument("--dry-run", action="store_true", help="Evaluate only (default)")
    mode_group.add_argument("--apply", action="store_true", help="Apply atomically, validate, and rebuild")

    args = parser.parse_args(argv)
    code, payload = run_ingest(args)
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    if code == 2:
        print(f"[ingest_paper] DUPLICATE REJECTED: {'; '.join(payload.get('reasons', []))}", file=sys.stderr)
    elif code != 0:
        print(f"[ingest_paper] ERROR: {payload.get('message', 'failed')}", file=sys.stderr)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
