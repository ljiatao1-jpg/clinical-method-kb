# clinical_method_kb 文档库

本目录由 `scripts/build.py` 根据单一事实来源（`data/main_track.json` 与 `data/side_track.json`）自动编译生成。

- **主线方法库 (Main Track)**: 9 大场景，61 张方法卡（已填充核心卡 61，待补范例 0）
- **支线防坑指南 (Side Track)**: 4 大类，16 张防坑卡（已填充核心卡 16，待补范例 0）
- **AI 结构化索引**: [AI_INDEX.md](AI_INDEX.md) | **完整 JSON 包**: [kb_bundle.json](kb_bundle.json)

## 主线目录 (Main Track)

- [M1 基础结局与效应建模 (Basic Outcome & Effect Modeling)](main/M1_basic_modeling.md) — 6 卡（已验证 6）
- [M2 生存分析与时间到事件 (Survival & Time-to-Event Analysis)](main/M2_survival_time_to_event.md) — 7 卡（已验证 7）
- [M3 混杂控制与因果估计 (Confounding Control & Causal Estimation)](main/M3_confounding_causal.md) — 6 卡（已验证 6）
- [M4 时变混杂与动态方案 (Time-Varying Confounding & Dynamic Regimes)](main/M4_time_varying_dynamic.md) — 5 卡（已验证 5）
- [M5 纵向轨迹与多状态转移 (Longitudinal Trajectories & Multi-State Models)](main/M5_longitudinal_multistate.md) — 6 卡（已验证 6）
- [M6 复杂暴露与机制分析 (Complex Exposure & Mechanism Analysis)](main/M6_complex_exposure_mechanism.md) — 10 卡（已验证 10）
- [M7 临床预测与诊断评价 (Clinical Prediction, ML & Diagnostics)](main/M7_prediction_ml_diagnostics.md) — 7 卡（已验证 7）
- [M8 准实验与遗传因果推断 (Quasi-Experiments & Genetic Causal Inference)](main/M8_quasi_exp_genetic.md) — 7 卡（已验证 7）
- [M9 缺失/交互/敏感/跨队列 (Missing Data, Interaction, Sensitivity & IPD Meta)](main/M9_missing_interaction_meta.md) — 7 卡（已验证 7）

## 支线目录 (Side Track)

- [S1 表型定义与编码效度 (Phenotype Definition & Coding Validity)](side/S1_phenotype_coding.md) — 4 卡（已验证 4）
- [S2 多源链接与数据治理 (Multi-Source Linkage & Data Governance)](side/S2_linkage_governance.md) — 4 卡（已验证 4）
- [S3 数据库特有偏倚防护 (Database-Specific Bias Prevention)](side/S3_database_biases.md) — 4 卡（已验证 4）
- [S4 特殊研究设计与结构选择 (Special Study Design & Structural Selection)](side/S4_special_design.md) — 4 卡（已验证 4）
