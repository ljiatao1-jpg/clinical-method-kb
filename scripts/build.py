"""Compile clinical_method_kb SSOT JSON into docs/ Markdown library, kb_bundle.json, and index.html."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from scripts.schema import (
    DATABASE_TAGS,
    FACET_LABELS,
    SCHEMA_VERSION,
    load_kb_tracks,
    save_json,
)
from scripts.validate import validate_all

TEMPLATE_PLACEHOLDER = "/* __KB_DATA_JSON__ */"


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


def _build_payload(main_data: dict[str, Any], side_data: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema_version": main_data.get("schema_version") or SCHEMA_VERSION,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "main": {
            "categories": main_data["categories"],
            "cards": main_data["cards"],
        },
        "side": {
            "categories": side_data["categories"],
            "cards": side_data["cards"],
        },
        "facets": FACET_LABELS,
        "database_tags": list(DATABASE_TAGS),
    }


def _render_card_markdown(card: dict[str, Any]) -> str:
    lines: list[str] = []
    cid = card["id"]
    lines.append(f"## {cid} · {card['tag_name']} — {card['name_zh']}")
    lines.append("")
    lines.append(
        f"- **English Name**: {card['name_en']}  \n"
        f"- **Status**: `{card['status']}` | **Priority**: `{card['priority']}`"
    )
    if card.get("aliases"):
        lines.append(f"- **Aliases**: {', '.join(card['aliases'])}")
    if card.get("pitfall_stage"):
        lines.append(f"- **Pitfall Stage**: `{card['pitfall_stage']}`")
    lines.append("")

    if card.get("track") == "side":
        lines.append(f"> **问题 (Problem)**: {card.get('problem', '')}")
        lines.append(f"> **解法 (Solution)**: {card.get('solution', '')}")
        lines.append("")

    lines.append(f"**一句话定位**: {card['one_line_def']}")
    if card.get("mini_scenario"):
        lines.append(f"**新手小情景 (Beginner Scenario)**: {card['mini_scenario']}")
    lines.append("")

    lines.append("**何时使用 (When to Use)**")
    for item in card.get("when_to_use", []):
        lines.append(f"- {item}")
    lines.append("")

    if card.get("comparison_table"):
        lines.append("**易混方法对比**")
        lines.append("")
        lines.append("| 相似方法 | 核心差异 |")
        lines.append("|---|---|")
        for row in card["comparison_table"]:
            sim = str(row.get("similar_method", "")).replace("|", "\\|")
            diff = str(row.get("key_difference", "")).replace("|", "\\|")
            lines.append(f"| {sim} | {diff} |")
        lines.append("")

    lines.append("**失效红线 (Failure Red Lines)**")
    for item in card.get("failure_red_lines", []):
        lines.append(f"- {item}")
    lines.append("")

    if card.get("innovative_combos"):
        lines.append(f"**顶刊创新组合**: {' · '.join(card['innovative_combos'])}")
        lines.append("")

    facets = card.get("facets") or {}
    lines.append(
        f"**检索分面**: outcome=`{', '.join(facets.get('outcome_type', []))}` | "
        f"exposure=`{', '.join(facets.get('exposure_form', []))}` | "
        f"pain_point=`{', '.join(facets.get('pain_point', []))}`"
    )
    if card.get("database_tags"):
        lines.append(f"**适配数据库**: {', '.join(card['database_tags'])}")
    lines.append("")

    if card.get("data_prerequisites"):
        lines.append("**数据前提**")
        for item in card["data_prerequisites"]:
            lines.append(f"- {item}")
        lines.append("")

    pkgs = card.get("packages") or {}
    r_pkgs = ", ".join(pkgs.get("r", [])) or "无"
    stata_pkgs = ", ".join(pkgs.get("stata", [])) or "无"
    lines.append(f"**核心工具包**: R: `{r_pkgs}` | Stata: `{stata_pkgs}`")
    lines.append("")

    skel = card.get("code_skeleton") or {}
    if (skel.get("r") or "").strip():
        lines.append("**R 最小可运行骨架**")
        lines.append("```r")
        lines.append(skel["r"].rstrip())
        lines.append("```")
        lines.append("")
    if (skel.get("stata") or "").strip():
        lines.append("**Stata 代码骨架**")
        lines.append("```stata")
        lines.append(skel["stata"].rstrip())
        lines.append("```")
        lines.append("")

    if card.get("reviewer_checklist"):
        lines.append("**审稿人核查清单 (Reviewer Checklist)**")
        for item in card["reviewer_checklist"]:
            lines.append(f"- [ ] {item}")
        lines.append("")

    exemplars = card.get("exemplars") or []
    if exemplars:
        lines.append("**顶刊范例 (Verified Exemplars)**")
        for ex in exemplars:
            ids = [f"DOI: `{ex['doi']}`"]
            if ex.get("pmid"):
                ids.append(f"PMID: `{ex['pmid']}`")
            if ex.get("pmcid"):
                ids.append(f"PMCID: `{ex['pmcid']}`")
            lines.append(
                f"- **{ex['journal']} ({ex['year']})** — {ex['highlight']}  \n"
                f"  *{ex['title']}* ({' | '.join(ids)})"
            )
        lines.append("")
    else:
        lines.append("**顶刊范例**: `待补范例`")
        lines.append("")

    lines.append("---")
    lines.append("")
    return "\n".join(lines)


def _render_category_file(cat: dict[str, Any], cards: list[dict[str, Any]], track_title: str) -> str:
    pop_count = sum(1 for c in cards if c.get("status") == "populated")
    skel_count = sum(1 for c in cards if c.get("status") == "待补范例")
    header = [
        f"# {cat['id']} · {cat['name_zh']} ({cat['name_en']})",
        "",
        f"> **Track**: {track_title} | **卡片数**: {len(cards)}（已填充核心卡 {pop_count} / 待补范例 {skel_count}）",
        f"> **定位说明**: {cat['description']}",
        "",
        "---",
        "",
    ]
    body = [_render_card_markdown(card) for card in cards]
    return "\n".join(header + body)


def _render_docs_readme(main_data: dict[str, Any], side_data: dict[str, Any]) -> str:
    m_cards = main_data["cards"]
    s_cards = side_data["cards"]
    m_pop = sum(1 for c in m_cards if c["status"] == "populated")
    s_pop = sum(1 for c in s_cards if c["status"] == "populated")
    lines = [
        "# clinical_method_kb 文档库",
        "",
        "本目录由 `scripts/build.py` 根据单一事实来源（`data/main_track.json` 与 `data/side_track.json`）自动编译生成。",
        "",
        f"- **主线方法库 (Main Track)**: {len(main_data['categories'])} 大场景，{len(m_cards)} 张方法卡（已填充核心卡 {m_pop}，待补范例 {len(m_cards) - m_pop}）",
        f"- **支线防坑指南 (Side Track)**: {len(side_data['categories'])} 大类，{len(s_cards)} 张防坑卡（已填充核心卡 {s_pop}，待补范例 {len(s_cards) - s_pop}）",
        "- **AI 结构化索引**: [AI_INDEX.md](AI_INDEX.md) | **完整 JSON 包**: [kb_bundle.json](kb_bundle.json)",
        "",
        "## 主线目录 (Main Track)",
        "",
    ]
    for cat in main_data["categories"]:
        fname = f"main/{cat['id']}_{cat['slug']}.md"
        cat_cards = [c for c in m_cards if c["category_id"] == cat["id"]]
        pop = sum(1 for c in cat_cards if c["status"] == "populated")
        lines.append(f"- [{cat['id']} {cat['name_zh']} ({cat['name_en']})]({fname}) — {len(cat_cards)} 卡（已验证 {pop}）")
    lines.extend(["", "## 支线目录 (Side Track)", ""])
    for cat in side_data["categories"]:
        fname = f"side/{cat['id']}_{cat['slug']}.md"
        cat_cards = [c for c in s_cards if c["category_id"] == cat["id"]]
        pop = sum(1 for c in cat_cards if c["status"] == "populated")
        lines.append(f"- [{cat['id']} {cat['name_zh']} ({cat['name_en']})]({fname}) — {len(cat_cards)} 卡（已验证 {pop}）")
    lines.append("")
    return "\n".join(lines)


def _escape_md_cell(value: Any) -> str:
    return str(value or "").replace("|", "\\|")


def _render_ai_index(main_data: dict[str, Any], side_data: dict[str, Any]) -> str:
    lines = [
        "# AI_INDEX — clinical_method_kb 机器/AI 决策索引",
        "",
        "> 供 AI 智能体在撰写临床研究统计分析计划 (SAP) 与 R/Stata 代码时快速检索。完整参数与范例请读取 `kb_bundle.json`。",
        "",
        "## 1. Main Track Index",
        "",
        "| ID | Tag | Name (ZH / EN) | Status | Outcome | Exposure | Pain Point | R Packages | One-Line Definition |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for card in main_data["cards"]:
        facets = card.get("facets") or {}
        r_pkgs = _escape_md_cell(", ".join((card.get("packages") or {}).get("r", [])) or "-")
        tag_name = _escape_md_cell(card.get("tag_name", ""))
        name_zh = _escape_md_cell(card.get("name_zh", ""))
        name_en = _escape_md_cell(card.get("name_en", ""))
        one_line = _escape_md_cell(card.get("one_line_def", ""))
        lines.append(
            f"| `{_escape_md_cell(card['id'])}` | {tag_name} | {name_zh} / {name_en} | "
            f"`{_escape_md_cell(card['status'])}` | `{_escape_md_cell(','.join(facets.get('outcome_type', [])))}` | "
            f"`{_escape_md_cell(','.join(facets.get('exposure_form', [])))}` | "
            f"`{_escape_md_cell(','.join(facets.get('pain_point', [])))}` | "
            f"`{r_pkgs}` | {one_line} |"
        )
    lines.extend(
        [
            "",
            "## 2. Side Track Pitfall Index",
            "",
            "| ID | Stage | Tag | Name (ZH) | Status | Problem | Solution |",
            "|---|---|---|---|---|---|---|",
        ]
    )
    for card in side_data["cards"]:
        prob = _escape_md_cell(card.get("problem", ""))
        sol = _escape_md_cell(card.get("solution", ""))
        lines.append(
            f"| `{_escape_md_cell(card['id'])}` | `{_escape_md_cell(card.get('pitfall_stage', ''))}` | "
            f"{_escape_md_cell(card['tag_name'])} | {_escape_md_cell(card['name_zh'])} | "
            f"`{_escape_md_cell(card['status'])}` | {prob} | {sol} |"
        )
    lines.append("")
    return "\n".join(lines)


def build_all(
    *,
    data_dir: str | Path = "data",
    docs_dir: str | Path = "docs",
    template_path: str | Path = "templates/index.html",
    out_html_path: str | Path = "index.html",
    skip_validate: bool = False,
) -> dict[str, Any]:
    """Validate SSOT (unless skipped), generate docs/, kb_bundle.json, and standalone index.html."""
    if not skip_validate:
        val_res = validate_all(data_dir, check_network=False)
        if not val_res["valid"]:
            raise ValueError(
                "Validation failed before build:\n" + "\n".join(f"  - {e}" for e in val_res["errors"])
            )

    main_data, side_data = load_kb_tracks(data_dir)
    payload = _build_payload(main_data, side_data)

    docs_base = Path(docs_dir)
    main_docs_dir = docs_base / "main"
    side_docs_dir = docs_base / "side"
    main_docs_dir.mkdir(parents=True, exist_ok=True)
    side_docs_dir.mkdir(parents=True, exist_ok=True)

    # Clean stale category markdown files inside docs/main and docs/side
    for old_md in list(main_docs_dir.glob("*.md")) + list(side_docs_dir.glob("*.md")):
        old_md.unlink()

    written_files: list[str] = []

    readme_path = docs_base / "README.md"
    readme_path.write_text(_render_docs_readme(main_data, side_data), encoding="utf-8", newline="\n")
    written_files.append(str(readme_path))

    ai_index_path = docs_base / "AI_INDEX.md"
    ai_index_path.write_text(_render_ai_index(main_data, side_data), encoding="utf-8", newline="\n")
    written_files.append(str(ai_index_path))

    bundle_path = docs_base / "kb_bundle.json"
    save_json(bundle_path, payload, indent=2)
    written_files.append(str(bundle_path))

    for cat in main_data["categories"]:
        cat_cards = [c for c in main_data["cards"] if c["category_id"] == cat["id"]]
        out_md = main_docs_dir / f"{cat['id']}_{cat['slug']}.md"
        out_md.write_text(_render_category_file(cat, cat_cards, "Main Track"), encoding="utf-8", newline="\n")
        written_files.append(str(out_md))

    for cat in side_data["categories"]:
        cat_cards = [c for c in side_data["cards"] if c["category_id"] == cat["id"]]
        out_md = side_docs_dir / f"{cat['id']}_{cat['slug']}.md"
        out_md.write_text(_render_category_file(cat, cat_cards, "Side Track"), encoding="utf-8", newline="\n")
        written_files.append(str(out_md))

    tmpl_file = Path(template_path)
    if not tmpl_file.exists():
        raise FileNotFoundError(f"Template file not found: {tmpl_file}")
    tmpl_html = tmpl_file.read_text(encoding="utf-8")
    if TEMPLATE_PLACEHOLDER not in tmpl_html:
        raise ValueError(f"Template {tmpl_file} is missing placeholder {TEMPLATE_PLACEHOLDER!r}")

    compact_json = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    rendered_html = tmpl_html.replace(TEMPLATE_PLACEHOLDER, compact_json, 1)

    html_out = Path(out_html_path)
    html_out.parent.mkdir(parents=True, exist_ok=True)
    html_out.write_text(rendered_html, encoding="utf-8", newline="\n")
    written_files.append(str(html_out))

    return {
        "main_cards": len(main_data["cards"]),
        "side_cards": len(side_data["cards"]),
        "written_files": written_files,
    }


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    parser = argparse.ArgumentParser(description="Build clinical_method_kb docs/ and standalone index.html.")
    parser.add_argument("--data-dir", default="data", help="Directory containing main_track.json and side_track.json")
    parser.add_argument("--docs-dir", default="docs", help="Output docs directory")
    parser.add_argument("--template", default="templates/index.html", help="HTML template path")
    parser.add_argument("--out-html", default="index.html", help="Output standalone HTML path")
    parser.add_argument("--skip-validate", action="store_true", help="Skip validate.py gate before building")
    args = parser.parse_args(argv)

    try:
        res = build_all(
            data_dir=args.data_dir,
            docs_dir=args.docs_dir,
            template_path=args.template,
            out_html_path=args.out_html,
            skip_validate=args.skip_validate,
        )
    except Exception as exc:
        print(f"[build] FAIL: {exc}", file=sys.stderr)
        return 1

    print(
        f"[build] OK: compiled {res['main_cards']} main + {res['side_cards']} side cards "
        f"into {len(res['written_files'])} files (including {args.out_html})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
