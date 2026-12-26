"""Black-box acceptance and regression test suite for clinical_method_kb."""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

from scripts.schema import (
    MAIN_CATEGORY_IDS,
    PITFALL_STAGE_BY_CAT,
    SCHEMA_VERSION,
    SIDE_CATEGORY_IDS,
    save_json,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
SCRIPTS_DIR = REPO_ROOT / "scripts"
DOCS_DIR = REPO_ROOT / "docs"
TEMPLATE_PATH = REPO_ROOT / "templates" / "index.html"
INDEX_HTML_PATH = REPO_ROOT / "index.html"
POOL_DIR = Path(r"D:\antigravity工作目录\method_kg")
RSCRIPT_EXE = Path(r"D:\Rstudio\R-4.5.0\bin\Rscript.exe")
NODE_EXE = Path(r"D:\Node\node.exe")
CHROME_EXE = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
EDGE_EXE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")


def make_exemplar(
    idx: int = 1,
    *,
    doi: str | None = None,
    pmid: str | None = None,
    pmcid: str | None = None,
    title: str | None = None,
    journal: str = "BMJ",
    year: int = 2023,
    highlight: str = "使用合成临床数据验证方法可行性与稳健性",
) -> dict[str, Any]:
    return {
        "title": title or f"Clinical methodology exemplar study {idx}",
        "doi": doi or f"10.1136/bmj.test.{idx:04d}",
        "pmid": pmid if pmid is not None else str(30000000 + idx),
        "pmcid": pmcid if pmcid is not None else "",
        "journal": journal,
        "year": year,
        "highlight": highlight,
        "verified_via": "pubmed",
        "verification_note": f"Fixture exemplar #{idx} verified for testing.",
    }


def make_main_card(
    card_id: str,
    cat_id: str,
    seq: int,
    *,
    status: str = "populated",
    priority: str = "core",
) -> dict[str, Any]:
    if card_id == "M3-04":
        tag_name = "目标最大似然TMLE"
        name_zh = "目标最大似然估计"
        name_en = "Targeted Maximum Likelihood Estimation"
        aliases = ["TMLE", "Double Robust TMLE"]
        one_line_def = "目标最大似然估计结合机器学习与靶向更新实现双重稳健因果估计"
    elif card_id == "M4-03":
        tag_name = "边际结构模型"
        name_zh = "边际结构模型（时变混杂）"
        name_en = "Marginal Structural Models"
        aliases = ["MSM (时变混杂)", "IPTW-MSM"]
        one_line_def = "利用逆概率治疗与删失加权控制时变混杂与反馈偏倚"
    elif card_id == "M5-04":
        tag_name = "多状态转移模型"
        name_zh = "多状态转移模型"
        name_en = "Multi-State Transition Models"
        aliases = ["MSM (多状态转移)", "Illness-Death Model"]
        one_line_def = "刻画患者在健康、疾病与死亡等多状态间的动态转移概率"
    else:
        tag_name = f"测试方法{cat_id}{seq:02d}"
        name_zh = f"临床统计测试方法 {card_id}"
        name_en = f"Clinical Test Method {card_id}"
        aliases = [f"Method {card_id}", f"Alias {card_id}"]
        one_line_def = f"方法 {card_id} 用于评估临床队列暴露与结局之间的关联"

    is_pop = status == "populated"
    exemplars = (
        [
            make_exemplar(seq * 10 + 1, doi=f"10.1001/jama.{cat_id.lower()}.{seq:02d}1", pmid=f"310{seq:02d}1"),
            make_exemplar(seq * 10 + 2, doi=f"10.1093/ije/{cat_id.lower()}.{seq:02d}2", pmid=f"310{seq:02d}2"),
        ]
        if is_pop
        else []
    )
    return {
        "id": card_id,
        "track": "main",
        "category_id": cat_id,
        "status": status,
        "priority": priority,
        "tag_name": tag_name,
        "name_zh": name_zh,
        "name_en": name_en,
        "aliases": aliases,
        "one_line_def": one_line_def,
        "mini_scenario": f"在临床队列评估暴露与结局关联时，选用 {card_id} 应对目标数据结构与混杂。",
        "when_to_use": [
            "临床观察性队列效应估计",
            "需要控制多维混杂偏倚",
        ],
        "comparison_table": [
            {
                "similar_method": "传统回归模型",
                "key_difference": "适用场景与假设前提不同",
            }
        ],
        "failure_red_lines": [
            "违背模型基本假设时估计偏倚",
            "有效样本量过小导致方差膨胀",
        ],
        "innovative_combos": ["RCS + E-value 敏感性分析"] if is_pop else [],
        "facets": {
            "outcome_type": ["binary"] if cat_id != "M2" else ["time_to_event"],
            "exposure_form": ["binary_treatment"],
            "pain_point": ["confounding_selection"],
        },
        "database_tags": ["UKB", "NHANES"] if is_pop else [],
        "data_prerequisites": ["具备唯一受试者ID与完整基线协变量"] if is_pop else [],
        "packages": {"r": ["survival"], "stata": ["stcox"]} if is_pop else {"r": [], "stata": []},
        "code_skeleton": (
            {
                "r": "set.seed(1)\nx <- rnorm(20)\nmean(x)\n",
                "stata": "regress y x c1 c2\n",
            }
            if is_pop
            else {"r": "", "stata": ""}
        ),
        "reviewer_checklist": (
            ["报告点估计与95%置信区间", "说明协变量选择依据与敏感性分析"]
            if is_pop
            else []
        ),
        "exemplars": exemplars,
    }


def make_side_card(
    card_id: str,
    cat_id: str,
    seq: int,
    *,
    status: str = "待补范例",
) -> dict[str, Any]:
    stage = PITFALL_STAGE_BY_CAT[cat_id]
    is_pop = status == "populated"
    return {
        "id": card_id,
        "track": "side",
        "category_id": cat_id,
        "status": status,
        "priority": "standard",
        "pitfall_stage": stage,
        "problem": f"上游数据阶段 {card_id} 存在编码错分或时间零点偏差风险",
        "solution": f"在建模前执行 {card_id} 清洗规则与时间窗核查",
        "tag_name": f"防坑{cat_id}{seq:02d}",
        "name_zh": f"上游防坑测试卡 {card_id}",
        "name_en": f"Upstream Pitfall {card_id}",
        "aliases": [f"Pitfall {card_id}", f"Side {card_id}"],
        "one_line_def": f"识别并纠正在{stage}阶段的常见数据治理陷阱",
        "mini_scenario": f"在多源电子病历分析中，提前排查 {card_id} 对应的{stage}偏倚风险。",
        "when_to_use": [
            "多源电子病历或医保库清洗",
            "暴露与结局时间顺序界定",
        ],
        "comparison_table": [
            {
                "similar_method": "直接建模分析",
                "key_difference": "未处理上游错分会导致方向性偏倚",
            }
        ],
        "failure_red_lines": [
            "忽略清洗期引入现患病例偏倚",
            "使用未来信息定义基线暴露",
        ],
        "innovative_combos": ["清洗期验证 + 阴性对照结局"] if is_pop else [],
        "facets": {
            "outcome_type": ["time_to_event"],
            "exposure_form": ["binary_treatment"],
            "pain_point": ["coding_phenotype_bias"],
        },
        "database_tags": ["CPRD", "EHR"] if is_pop else [],
        "data_prerequisites": ["具备纵向时间戳与诊断编码来源"] if is_pop else [],
        "packages": {"r": ["survival"], "stata": ["stset"]} if is_pop else {"r": [], "stata": []},
        "code_skeleton": (
            {
                "r": "t0 <- 0\nt1 <- 10\nstopifnot(t1 > t0)\n",
                "stata": "stset futime, failure(event==1)\n",
            }
            if is_pop
            else {"r": "", "stata": ""}
        ),
        "reviewer_checklist": (
            ["说明索引日期定义", "报告编码验证阳性预测值"] if is_pop else []
        ),
        "exemplars": (
            [
                make_exemplar(900 + seq * 10 + 1, doi=f"10.1093/aje/side.{seq:03d}a", pmid=f"320{seq:02d}1"),
                make_exemplar(900 + seq * 10 + 2, doi=f"10.1093/aje/side.{seq:03d}b", pmid=f"320{seq:02d}2"),
            ]
            if is_pop
            else []
        ),
    }


def build_fixture_kb(data_dir: Path, *, populated_count: int = 24) -> tuple[dict[str, Any], dict[str, Any]]:
    """Write a complete valid 54-main + 16-side KB fixture into data_dir."""
    main_categories = [
        {
            "id": cid,
            "slug": f"cat_{cid.lower()}",
            "name_zh": f"主线场景{cid}",
            "name_en": f"Main Scenario {cid}",
            "description": f"主线场景 {cid} 的统计方法选择说明",
        }
        for cid in MAIN_CATEGORY_IDS
    ]
    side_categories = [
        {
            "id": cid,
            "slug": f"side_{cid.lower()}",
            "name_zh": PITFALL_STAGE_BY_CAT[cid],
            "name_en": f"Side Stage {cid}",
            "description": f"支线阶段 {cid} 的上游数据治理说明",
        }
        for cid in SIDE_CATEGORY_IDS
    ]

    # Build 54 main cards (6 per category M1..M9), ensuring M3-04 is populated
    main_cards: list[dict[str, Any]] = []
    seq_global = 0
    for cat_id in MAIN_CATEGORY_IDS:
        for idx in range(1, 7):
            seq_global += 1
            card_id = f"{cat_id}-{idx:02d}"
            # Ensure M3-04 and first populated_count cards are populated
            is_pop = (seq_global <= populated_count) or (card_id == "M3-04")
            if seq_global > populated_count and card_id == "M3-04":
                is_pop = True
            status = "populated" if is_pop else "待补范例"
            priority = "core" if is_pop else "standard"
            main_cards.append(make_main_card(card_id, cat_id, seq_global, status=status, priority=priority))

    # Build 16 side cards (4 per category S1..S4)
    side_cards: list[dict[str, Any]] = []
    s_seq = 0
    for cat_id in SIDE_CATEGORY_IDS:
        for idx in range(1, 5):
            s_seq += 1
            card_id = f"{cat_id}-{idx:02d}"
            side_cards.append(make_side_card(card_id, cat_id, s_seq, status="待补范例"))

    main_data = {
        "schema_version": SCHEMA_VERSION,
        "track": "main",
        "categories": main_categories,
        "cards": main_cards,
    }
    side_data = {
        "schema_version": SCHEMA_VERSION,
        "track": "side",
        "categories": side_categories,
        "cards": side_cards,
    }

    save_json(data_dir / "main_track.json", copy.deepcopy(main_data))
    save_json(data_dir / "side_track.json", copy.deepcopy(side_data))
    return main_data, side_data
