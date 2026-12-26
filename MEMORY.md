# clinical_method_kb 记忆档案 (Project Memory)

## 一、项目定位与当前状态
- **当前版本/阶段**：`v2.1.0`（**已上线 GitHub Pages**：`https://ljiatao1-jpg.github.io/clinical-method-kb/`，仓库 `https://github.com/ljiatao1-jpg/clinical-method-kb` `main` 分支根目录；**77/77** 张卡 100% 满血含 **251** 篇实网/XML 核验顶刊范例、77 条三段式新手小情景、77 份 R+Stata 骨架、26/26 单测通过、51/77 本地 R 骨架端到端实跑通过）
- **核心目标**：构建人机协同的临床数据库研究方法决策知识库——支持人类学者在零后端静态网页中 30 秒完成统计方法选型，同时为 AI 代理提供结构化 JSON 与 Markdown 索引以撰写分析计划和可运行 R/Stata 代码。
- **技术栈/关键依赖**：Python `3.11.4`（`requests`, `lxml`, `bs4`, `fitz`/`pypdf`, `unittest`）、纯原生 HTML/CSS/JS（无外链 CDN）、R `4.5.0`（`D:\Rstudio\R-4.5.0\bin\Rscript.exe`）、Node.js（`D:\Node\node.exe`）、Headless Chrome/Edge。

## 二、关键路径与核心文件
- `data/main_track.json`: 主线方法库唯一事实源（9 大临床分析场景，61/61 张全部已填充核心卡，共 203 篇核验顶刊范例与 61 条新手三段式小情景）。
- `data/side_track.json`: 支线防坑指南唯一事实源（4 大上游治理/偏倚场景，16/16 张全部已填充防坑卡，共 48 篇核验顶刊范例与 16 条新手三段式小情景）。
- `scripts/schema.py`: 共享枚举（`outcome_type` / `exposure_form` / `pain_point` / `DATABASE_TAGS`）、视觉宽度 `half_width()`、违禁词与污染拦截常量。
- `scripts/validate.py`: 自动化质检硬门禁（视觉宽度、单行限制、AI 套话与槽位污染拦截、TMLE 术语规范、跨卡去重/互斥、`Side Track` 阶段 1-to-1 映射、R 语法解析及 `--check-network` 文献元数据与次要标识符一致性核验）。
- `scripts/build.py`: 校验 SSOT 后编译输出 `index.html` 与 `docs/`（`docs/README.md`、`docs/AI_INDEX.md`、`docs/kb_bundle.json`、`docs/main/M1..M9.md`、`docs/side/S1..S4.md`）。
- `scripts/scan_journals.py`: 多顶刊 + 本地 650 篇中性文献池候选方法扫描器（支持 `--offline` 零联网、全量别名归一匹配及 `EMERGING_WATCHLIST` 去重合并，输出 `docs/candidate_methods.json`）。
- `scripts/ingest_paper.py`: 单篇/批量文献增量纳新校验器（支持 DOI/PMID/PMCID/PDF/JSON、离线重复预检返回退出码 2、`--apply` 原子备份与校验失败自动回滚、缺失/异常路径结构化 JSON 报错）。
- `templates/index.html` & `index.html`: 零后端单入口静态网页（主/支线双标签、3 维反向筛选向导、全局即时检索、30 秒卡片正面与可折叠代码/审稿清单抽屉）。
- `tests/`: `unittest` 自动化测试套件（`test_validate.py`、`test_build_and_web.py`、`test_scripts_cli.py`、`test_r_skeletons.py`，共 26 项测试）。

## 三、最新数据规范与核心约定
- **视觉宽度硬限**（ASCII=0.5 单位，非 ASCII/CJK=1.0 单位，严禁换行）：`tag_name <= 12`、`one_line_def <= 45`、`mini_scenario <= 240`、`when_to_use[i] <= 28`、`failure_red_lines[i] <= 32`、`exemplars[].highlight <= 45`。
- **术语与防污染铁律**：
  - TMLE 必须译为 `目标最大似然估计`，全局禁用 `目标微调最小二乘`；
  - 禁用 AI 套话词（`依托`、`标杆`、`彻底杜绝`、`全面赋能`、`卓越`、`全量`、`深刻` 等，仅对外部文献原始 `title`/`journal` 豁免）；
  - 禁用模板化 `absent` 语句及非标阶段词（`前置准备`、`清洗入组`、`统计建模`）；
  - 禁用跨卡模糊简称撞车（`M4-03` 用 `MSM (时变混杂)`、`M5-04` 用 `MSM (多状态转移)`，禁止裸 `"MSM"`）。
- **文献溯源约定**：所有已填充范例须包含真实核验的 `doi` + `pmid`/`pmcid` + `journal` + `year`，且方法陈述须与原文摘要/正文一致；未核验骨架卡须标记 `status: "待补范例"` 且 `exemplars: []`。
- **只读归档保护**：`D:\antigravity工作目录\method_kg` 与 `D:\Qoder任务\method_kg` 严格保持只读归档，禁止写入或覆盖。

## 四、近期进展与待办事项 (TODO)
- [x] 完成项目脚手架、JSON Schema 与 4 个核心自动化脚本（`validate.py`, `build.py`, `scan_journals.py`, `ingest_paper.py`）。
- [x] 完成 54 张主线卡（24 张核心方法全量填充 + 92 篇核验顶刊范例 + 30 张 `待补范例`）与 16 张支线防坑骨架卡构建。
- [x] 完成独立静态网页 `index.html` 与 `docs/` Markdown/JSON 编译产物生成及无头浏览器交互核验。
- [x] 完成 Gate 2 独立审查与对抗测试发现的全量修复：修正 `M9-01`/`M3-02`/`M6-06`/`M5-01` 4 篇范例表述/替换实证文献、修复 `M6-03` `acomp(raw, total = 1440)` 与 `M3-03` Stata 重叠加权语法、补全原子别名并修复 `scan_journals.py` 已知方法漏出与 `ingest_paper.py` 缺失文件结构化报错。
- [x] 完成 `unittest` 全量回归验证（26/26 OK；24/24 R 骨架语法解析通过，12/24 本地已装包端到端运行通过；92/92 范例实网+本地 XML 校验通过）。
- [x] `v1.0.1`：为全部 70 张卡（主线 54 + 副线 16）补齐临床小情景 `mini_scenario`（视觉宽 48.5–57.5 ≤ 65），接入 `schema.py` / `validate.py` 视觉宽度与禁用词强校验、前端卡片正面 `.mini-scenario-box` 展示、全局即时搜索与 `docs/` Markdown 输出，全量 `validate.py` 0 错误、`build.py` 重编完成且 `unittest` 26/26 全通过。
- [x] `v1.0.2`：将全部 70 张卡的 `mini_scenario` 升级为面向新手的三段式详细说明（主线 54 卡「情景 / 为什么用 / 有啥用」，副线 16 卡「情景 / 为啥踩坑 / 怎么破」，视觉宽 177.5–237.5 ≤ 240），前端 `renderMiniScenarioHtml` 自动分行配标签渲染；`validate.py` 0 错误、`build.py` 重编与 `unittest` 26/26 全通过。
- [x] `v2.0.0`（Step 2 全量补满 + 顶刊盲区反查）：补齐全部剩余 46 张卡片（主线 M1–M9 30 卡 + 副线 S1–S4 16 卡，共新增 138 篇真实抽象核验顶刊范例 + 46 份自包含 R/Stata 骨架 + 审稿清单 + 适配数据库标签），实现 **70/70 全库 100% 满血（0 `待补范例`）**；`validate.py --check-network` **230/230 范例全数核验通过**（200 篇 EuropePMC + 30 篇本地 XML，0 错误）；`build.py` 重编 `index.html`（455 KB）与全套 `docs/`；`unittest` **26/26 全部通过**（70/70 R 语法解析通过，45/70 本地已装包 R 骨架端到端执行通过，含全部 16/16 副线卡）；完成实网 5 年 12 本顶刊 + 899 篇中立池盲区扫描并存档至 `docs/candidate_methods_live.json`（47 条候选）。
- [x] `v2.1.0`（盲区扩充 7 张高频统计方法卡）：从 `docs/candidate_methods_live.json` 精选补齐 7 张核心盲区卡——`M2-07`（限制性平均生存损失时间 RMTL）、`M6-09`（广义可加模型 GAM）、`M6-10`（降维与无监督表型分型 PCA/因子/LPA）、`M7-07`（诊断试验准确性与时依 ROC/DeLong/timeROC）、`M8-06`（中断时间序列 ITS）、`M8-07`（药物警戒不成比例分析 ROR/PRR/BCPNN）、`M9-07`（多重比较校正 BH-FDR/Bonferroni/Holm），新增 21 篇实查顶刊范例、7 条三段式新手小情景与 7 份 R+Stata 骨架，全库升级至 **77/77 全满血（61 主 + 16 副，251 篇范例）**；`validate.py --check-network` **251/251 范例全数核验通过**（221 篇 EuropePMC + 30 篇本地 XML，0 错误）；`build.py` 重编 `index.html` 与全套 `docs/`（`kb_bundle.json` 536,242 bytes）；`unittest` **26/26 全通过**（77/77 R 语法解析通过，51/77 本地已装包端到端运行通过，含 6/7 张新卡与全部 16/16 副线卡）；刷新离线盲区扫描 `docs/candidate_methods.json`（未覆盖候选收敛至 36 条）。
- [x] **上线 GitHub Pages（2026-12-26）**：在用户账号 `ljiatao1-jpg` 下创建公开仓库 `https://github.com/ljiatao1-jpg/clinical-method-kb`（配 `.gitignore` 与 `.nojekyll`），推送 `main` 分支并开启 GitHub Pages（`main / (root)` + HTTPS），线上实测 `https://ljiatao1-jpg.github.io/clinical-method-kb/` 返回 HTTP 200、0 JS 报错、61 主 + 16 副卡片与检索/抽屉交互正常，并顺手更新左上角版本角标为 `v2.1 · ZERO-BACKEND KB` 与内联 Base64 SVG favicon 消除 `/favicon.ico` 404。
- [ ] 后续迭代（v2.2 前沿拓展）：按需从 `docs/candidate_methods_live.json` 择优纳新前沿方法（如 Win Ratio、Causal Forest 异质处理效应、Synthetic Control 合成控制、IPCW 删失逆概率加权等）。

## 五、踩坑记录与重要约束 (Gotchas)
- **R 本地包覆盖边界**：本地 R 4.5.0 已安装 `survival`/`rms`/`cmprsk`/`MatchIt`/`WeightIt`/`dcurves`/`cobalt`/`mice`/`mediation`/`metafor`/`ggplot2`/`boot`/`survey`/`meta`/`glmnet`/`sandwich`/`lmtest`/`MASS`/`nnet`/`lme4`/`geepack`/`xgboost`/`dplyr`/`tidyr`/`data.table`/`mgcv`/`pROC`/`timeROC`/`nlme`（**51/77** 张卡端到端运行通过，含全部 16/16 副线卡及 6/7 张 v2.1 新卡）；其余 26 张卡依赖本地未安装的扩展包（含 v2.1 新增 `M6-10` 的 `mclust`），测试中均已通过 `parse()` 语法级校验并按缺包干净跳过执行。
- **R `timeROC` 隐式依赖陷阱**：`timeROC::timeROC()` 内部直接调用 `Surv()` 却未自动挂载 `survival` 命名空间，脚本中必须在调用 `timeROC()` 前显式执行 `library(survival)`，否则报错 `could not find function "Surv"`（已在 `M7-07` 骨架中固化修复并实跑通过）。
- **R `compositions::acomp` 运算符陷阱**：`acomp(raw) * 1440` 在 `compositions` 中执行的是单纯形幂变换（导致浮点下溢 `NaN`），闭合并定标至 1440 分钟必须使用 `acomp(raw, total = 1440)`。
- **Stata ATO 语法陷阱**：Stata 官方 `teffects overlap` 仅为重叠诊断图，SSC `psweight` 亦无 `estimand(ato)` 参数；应使用 `logit` 估计倾向评分并构造 `ow = cond(trt==1, 1-ps, ps)` 后接 `stcox [pw=ow], vce(robust)`。
- **Windows GBK 控制台兼容**：所有 Python 脚本输出尽量保持 UTF-8/ASCII 安全，测试与脚本在 PowerShell 下运行时注意环境编码。
- **双 GitHub 账号注意**：本机 Windows Git Credential Manager 与线上 Pages 仓库（`shuatifuxi`、`clinical-method-kb`）均归属 `ljiatao1-jpg`；而 MCP `github` 服务绑定的是 `buchuozhen307-ux`，后续 `clinical_method_kb` 更新请直接通过本地 `git push origin main`（自动检测 Windows 系统代理 `127.0.0.1:7890`）推送即可触发 GitHub Pages 自动刷新。
