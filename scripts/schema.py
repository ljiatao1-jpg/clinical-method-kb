"""Canonical schema constants, width calculations, normalization, and JSON I/O."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.0.0"

MAIN_CATEGORY_IDS: tuple[str, ...] = ("M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8", "M9")
SIDE_CATEGORY_IDS: tuple[str, ...] = ("S1", "S2", "S3", "S4")

PITFALL_STAGE_BY_CAT: dict[str, str] = {
    "S1": "表型与编码",
    "S2": "多源链接治理",
    "S3": "数据库偏倚",
    "S4": "特殊设计选择",
}

OUTCOME_TYPES: list[dict[str, str]] = [
    {"id": "binary", "label_zh": "二分类结局", "label_en": "Binary"},
    {"id": "continuous", "label_zh": "连续型结局", "label_en": "Continuous"},
    {"id": "time_to_event", "label_zh": "生存/时间到事件", "label_en": "Time-to-Event"},
    {"id": "competing_risk", "label_zh": "竞争风险结局", "label_en": "Competing Risk"},
    {"id": "count_rate", "label_zh": "计数与人时发生率", "label_en": "Count / Rate"},
    {"id": "longitudinal_repeated", "label_zh": "纵向重复测量", "label_en": "Longitudinal Repeated"},
    {"id": "multistate", "label_zh": "多状态转移", "label_en": "Multi-State"},
    {"id": "diagnostic_prediction", "label_zh": "临床预测与诊断", "label_en": "Prediction / Diagnostic"},
]

EXPOSURE_FORMS: list[dict[str, str]] = [
    {"id": "binary_treatment", "label_zh": "二分类暴露/治疗策略", "label_en": "Binary / Treatment"},
    {"id": "continuous_nonlinear", "label_zh": "连续型/非线性暴露", "label_en": "Continuous / Non-Linear"},
    {"id": "categorical_ordinal", "label_zh": "多分类/有序暴露", "label_en": "Categorical / Ordinal"},
    {"id": "time_varying", "label_zh": "时变暴露/动态方案", "label_en": "Time-Varying / Dynamic"},
    {"id": "mixture_compositional", "label_zh": "混合暴露/成分数据", "label_en": "Mixture / Compositional"},
    {"id": "trajectory_latent", "label_zh": "纵向轨迹/潜在类别", "label_en": "Trajectory / Latent Class"},
    {"id": "genetic_instrument", "label_zh": "遗传工具变量", "label_en": "Genetic / Instrument"},
    {"id": "area_contextual", "label_zh": "区域/多层次环境暴露", "label_en": "Area / Contextual"},
]

PAIN_POINTS: list[dict[str, str]] = [
    {"id": "confounding_selection", "label_zh": "混杂控制与选择偏倚", "label_en": "Confounding / Selection"},
    {"id": "time_zero_immortal", "label_zh": "时间零点与永生时间偏倚", "label_en": "Time-Zero / Immortal Time"},
    {"id": "non_ph_time_varying", "label_zh": "非比例风险与时变效应", "label_en": "Non-PH / Time-Varying"},
    {"id": "non_linearity_threshold", "label_zh": "非线性剂量反应与阈值", "label_en": "Non-Linearity / Threshold"},
    {"id": "competing_events", "label_zh": "竞争事件干扰", "label_en": "Competing Events"},
    {"id": "unmeasured_confounding", "label_zh": "未测量混杂与敏感性", "label_en": "Unmeasured Confounding"},
    {"id": "missing_data", "label_zh": "缺失数据与插补", "label_en": "Missing Data"},
    {"id": "mediation_mechanism", "label_zh": "中介机制与交互作用", "label_en": "Mediation / Interaction"},
    {"id": "mixture_collinearity", "label_zh": "多暴露共线性与联合效应", "label_en": "Mixture Collinearity"},
    {"id": "prediction_validation", "label_zh": "预测模型校准与外推验证", "label_en": "Prediction Validation"},
    {"id": "effect_scale_interpretation", "label_zh": "效应尺度转换与报告", "label_en": "Effect Scale Interpretation"},
    {"id": "cross_cohort_pooling", "label_zh": "跨队列合并与异质性", "label_en": "Cross-Cohort Pooling"},
    {"id": "coding_phenotype_bias", "label_zh": "表型定义与编码错分", "label_en": "Coding / Phenotype Bias"},
    {"id": "database_sampling_bias", "label_zh": "数据库抽样/链接/随访偏倚", "label_en": "Database / Sampling Bias"},
]

OUTCOME_TYPE_IDS: frozenset[str] = frozenset(item["id"] for item in OUTCOME_TYPES)
EXPOSURE_FORM_IDS: frozenset[str] = frozenset(item["id"] for item in EXPOSURE_FORMS)
PAIN_POINT_IDS: frozenset[str] = frozenset(item["id"] for item in PAIN_POINTS)

DATABASE_TAGS: tuple[str, ...] = (
    "UKB",
    "HRS",
    "CHARLS",
    "SHARE",
    "ELSA",
    "NHANES",
    "TriNetX",
    "CPRD",
    "MIMIC",
    "SEER",
    "Medicare",
    "WONDER",
    "Registry",
    "Claims",
    "EHR",
    "Multi-Cohort",
)
DATABASE_TAG_SET: frozenset[str] = frozenset(DATABASE_TAGS)

VALID_STATUSES: frozenset[str] = frozenset({"populated", "待补范例"})
VALID_PRIORITIES: frozenset[str] = frozenset({"core", "standard"})
VALID_VERIFIED_VIA: frozenset[str] = frozenset(
    {"pubmed", "europepmc", "crossref", "local_xml", "multi_api"}
)

BANNED_PHRASES: tuple[str, ...] = (
    "依托",
    "标杆",
    "彻底杜绝",
    "全面赋能",
    "卓越",
    "全量",
    "深刻",
    "赋能",
    "生态闭环",
    "抓手",
    "破局",
    "降维打击",
    "天花板",
    "完美解决",
    "无缝衔接",
    "全新范式",
    "范式转移",
    "一站式",
    "颠覆性",
)

TMLE_BANNED_TERMS: tuple[str, ...] = ("目标微调最小二乘",)

POLLUTION_PATTERNS: tuple[str, ...] = (
    "未采用限制性平均生存时间差",
    "未采用四路分解法",
    "未采用联合纵向-生存模型",
    "未采用病例-时间-对照设计",
    "前置准备",
    "清洗入组",
    "统计建模",
)

VISUAL_LIMITS: dict[str, int] = {
    "tag_name": 12,
    "one_line_def": 45,
    "mini_scenario": 240,
    "when_to_use": 28,
    "failure_red_lines": 32,
    "exemplar_highlight": 45,
}

FACET_LABELS: dict[str, list[dict[str, str]]] = {
    "outcome_type": OUTCOME_TYPES,
    "exposure_form": EXPOSURE_FORMS,
    "pain_point": PAIN_POINTS,
}


def half_width(text: str) -> int:
    """Compute integer half-width units: ASCII=1, non-ASCII=2 (after stripping)."""
    return sum(1 if ord(ch) < 128 else 2 for ch in text.strip())


def visual_width(text: str) -> float:
    """Compute visual width units: ASCII=0.5, non-ASCII=1.0."""
    return half_width(text) / 2.0


def normalize_term(text: str) -> str:
    """Normalize method names and aliases: lowercase and collapse [-\\s_]+ to single space."""
    return re.sub(r"[-\s_]+", " ", text.strip().lower()).strip()


def compile_term_pattern(term: str) -> re.Pattern[str] | None:
    """Compile a boundary-aware regex for matching statistical method terms in text."""
    clean = term.strip()
    if not clean:
        return None
    # Short/uppercase ASCII acronyms require case-sensitive word-boundary match.
    if clean.isascii() and len(clean) <= 6 and clean.isupper() and re.fullmatch(r"[A-Z0-9]+", clean):
        return re.compile(rf"(?<![A-Za-z0-9]){re.escape(clean)}(?![A-Za-z0-9])")
    # Multi-word or mixed-case terms: allow space/hyphen variations with word boundaries for ASCII edges.
    parts = [re.escape(p) for p in re.split(r"[-\s_]+", clean) if p]
    if not parts:
        return None
    body = r"[-\s_]+".join(parts)
    prefix = r"(?<![A-Za-z0-9])" if clean[0].isascii() and clean[0].isalnum() else ""
    suffix = r"(?![A-Za-z0-9])" if clean[-1].isascii() and clean[-1].isalnum() else ""
    return re.compile(f"{prefix}{body}{suffix}", re.IGNORECASE)


def load_json(path: str | Path) -> Any:
    """Load UTF-8 JSON file cleanly."""
    with Path(path).open("r", encoding="utf-8") as fh:
        return json.load(fh)


def save_json(path: str | Path, data: Any, indent: int = 2) -> None:
    """Write UTF-8 JSON file cleanly with trailing newline."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=indent)
        fh.write("\n")


def load_kb_tracks(data_dir: str | Path) -> tuple[dict[str, Any], dict[str, Any]]:
    """Load both main_track.json and side_track.json from data_dir."""
    base = Path(data_dir)
    main_data = load_json(base / "main_track.json")
    side_data = load_json(base / "side_track.json")
    return main_data, side_data
