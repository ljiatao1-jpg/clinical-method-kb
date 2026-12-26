# M7 · 临床预测与诊断评价 (Clinical Prediction, ML & Diagnostics)

> **Track**: Main Track | **卡片数**: 7（已填充核心卡 7 / 待补范例 0）
> **定位说明**: 规范样本量估算、模型构建、校准度、临床净获益与多层次验证。

---

## M7-01 · 临床预测与列线图 — 临床预测模型构建与列线图 (Nomogram)

- **English Name**: Clinical Prediction Modeling & Nomogram  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: Prediction model, Nomogram, TRIPOD, pmsampsize, 临床预测模型, 预测模型, 列线图

**一句话定位**: 遵循 TRIPOD+AI 规范与 Riley 样本量公式，将多变量风险方程转化为可视化临床列线图。
**新手小情景 (Beginner Scenario)**: 【情景】你手头有体检和眼底数据，想做一个给门诊医生用的工具，输入患者年龄、血压和视网膜指标就能算出他未来 5 年得脑卒中的百分比概率。【为什么用】预测研究不是看某个因素有没有因果关系，新手常犯的错是样本太小却塞进 30 个变量导致严重过拟合，或者只给一堆回归系数，临床医生根本没法用。【有啥用】按 TRIPOD+AI 规范先用 Riley 公式确认样本量够格，再构建精简多变量方程并画成可视化列线图（Nomogram）或在线计算器，让医生 10 秒打分算风险。

**何时使用 (When to Use)**
- 构建诊断概率或未来 1/3/5 年个体化预后风险评分
- 需要透明展示预测变量权重并转化为直观床旁列线图
- 研究起步前预先测算避免过拟合所需的最小样本量

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 病因关联回归模型 | 病因模型重在消除单一暴露混杂，预测模型重在联合校准与判别外推 |
| 黑箱 ML (XGBoost/RF) | 回归列线图参数透明、极少过拟合且易于网页计算器部署 |
| 单变量 p<0.05 筛选 | 单变量初筛易丢强联合预测因子且抬高一类错误，应基于领域知识与惩罚回归 |

**失效红线 (Failure Red Lines)**
- 按单变量p<0.05筛选+直接套用EPV=10而不核算Riley样本量
- 直接用开发集表观AUC替代重抽样或外部验证表现
- 在预测模型中掺入结局发生后才能获取的未来指标

**顶刊创新组合**: Riley pmsampsize 样本量规划 + LASSO/Bootstrap 筛选 + 列线图 · Nomogram + 校准曲线 + 临床决策曲线 DCA

**检索分面**: outcome=`diagnostic_prediction, binary, time_to_event` | exposure=`categorical_ordinal, continuous_nonlinear` | pain_point=`prediction_validation, confounding_selection`
**适配数据库**: EHR, MIMIC, SEER, UKB, Registry

**数据前提**
- 明确目标预测时间点与所有预测因子均在预测做出时刻可获得（无未来信息泄漏）
- 按 Riley 公式计算最小样本量与候选参数上限

**核心工具包**: R: `rms, survival` | Stata: `nomolog`

**R 最小可运行骨架**
```r
library(rms)
set.seed(42)
n <- 300
age <- rnorm(n, 62, 10); sbp <- rnorm(n, 132, 16); dm <- rbinom(n, 1, 0.25)
y <- rbinom(n, 1, plogis(-5.5 + 0.05 * age + 0.02 * sbp + 0.9 * dm))
df <- data.frame(age = age, sbp = sbp, dm = factor(dm), y = y)
dd <- datadist(df); options(datadist = "dd")
fit <- lrm(y ~ age + sbp + dm, data = df, x = TRUE, y = TRUE)
nom <- nomogram(fit, fun = plogis, funlabel = "Predicted Risk")
print(fit)
plot(nom)
```

**Stata 代码骨架**
```stata
logit y age sbp i.dm
nomolog
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 遵循 TRIPOD / TRIPOD+AI 清单报告完整回归方程（含截距或基线生存概率）与样本量依据
- [ ] 禁止仅凭单变量 P<0.05 筛选变量，说明缺失处理与非线性拟合策略
- [ ] 配套呈现区分度 (C-index/AUROC)、校准斜率/截距与决策曲线 (DCA)

**顶刊范例 (Verified Exemplars)**
- **BMC medicine (2015)** — Collins 等发表 TRIPOD 声明，确立临床多变量预测模型开发、验证与报告黄金规范。  
  *Transparent reporting of a multivariable prediction model for individual prognosis or diagnosis (TRIPOD): the TRIPOD Statement* (DOI: `10.1186/s12916-014-0241-z` | PMID: `25563062` | PMCID: `PMC4284921`)
- **BMJ (Clinical research ed.) (2024)** — 2024 BMJ 发布 TRIPOD+AI 更新声明，统一回归与机器学习临床预测模型报告标准。  
  *TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods* (DOI: `10.1136/bmj-2023-078378` | PMID: `38626948` | PMCID: `PMC11019967`)
- **BMJ (Clinical research ed.) (2020)** — Riley 等在 BMJ 给出基于事件率、参数数与目标收缩度的预测模型最小样本量计算法。  
  *Calculating the sample size required for developing a clinical prediction model* (DOI: `10.1136/bmj.m441` | PMID: `32188600`)
- **JAMA network open (2023)** — JAMA Network Open 多中心前列腺癌队列遵循规范开发并外部验证临床列线图模型。  
  *Development and Validation of a Multi-institutional Nomogram of Outcomes for PSMA-PET-Based Salvage Radiotherapy for Recurrent Prostate Cancer* (DOI: `10.1001/jamanetworkopen.2023.14748` | PMID: `37219907` | PMCID: `PMC10208140`)

---

## M7-02 · 校准度与决策曲线 DCA — 模型校准度与决策曲线分析 (DCA)

- **English Name**: Calibration & Decision Curve Analysis (DCA)  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: Decision curve analysis, Calibration slope, Net benefit, 决策曲线分析

**一句话定位**: 超越单一 AUC，同时评估预测概率与真实风险的一致性(校准)及临床干预净获益(DCA)。
**新手小情景 (Beginner Scenario)**: 【情景】你建了一个预测模型，AUC 高达 0.85，但仔细一看，模型预测“风险 30%”的那批病人里其实只有 8% 真正发病，医生按它开药全给过度治疗了。【为什么用】AUC 只看“能不能把发病者和健康人排对先后顺序”，压根不管预测出的具体概率准不准，也不管按这个模型做临床决策到底划不划算。【有啥用】校准曲线检验“预测概率和真实发病率是不是贴着 45 度对角线”，决策曲线（DCA）量化在不同风险阈值下用这个模型指导干预比“全治/全不治”多赚多少临床净获益。

**何时使用 (When to Use)**
- 任何临床预测/诊断模型的全面性能评价阶段
- 比较新生物标志物或新模型相对传统评分的增量临床价值
- 确定某临床风险阈值区间内模型是否优于全治或全不治

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| AUROC / C-index | AUC 仅测排序区分度，即使系统高估 2 倍概率 AUC 仍可很高，须查校准 |
| Hosmer-Lemeshow 检验 | HL 检验对样本量与分组极其敏感，现代推荐校准斜率+平滑校准曲线 |
| NRI / IDI 重分类 | NRI 对未校准模型易假阳性偏高，DCA 从决策净获益角度评估实用性 |

**失效红线 (Failure Red Lines)**
- 仅报AUC/C-index不绘校准曲线也不报校准斜率与截距
- 大样本只跑Hosmer-Lemeshow检验P值而无平滑校准图
- DCA阈值范围全取0-100%而未聚焦真实临床合理决策区间

**顶刊创新组合**: AUROC + Smooth Calibration (Slope/CITL) + DCA 三维评价 · 多中心外部验证校准重校准 (Recalibration)

**检索分面**: outcome=`diagnostic_prediction, binary, time_to_event` | exposure=`categorical_ordinal, continuous_nonlinear` | pain_point=`prediction_validation`
**适配数据库**: EHR, MIMIC, UKB, Registry, Multi-Cohort

**数据前提**
- 模型输出必须为真实校准后的绝对风险概率 (0~1)，而非未校准的 ML 原始得分
- 生存结局 DCA 需在预设时间窗下采用逆概率删失加权处理删失

**核心工具包**: R: `rms, dcurves` | Stata: `dca, pmcalplot`

**R 最小可运行骨架**
```r
library(rms)
library(dcurves)
set.seed(42)
n <- 350
x1 <- rnorm(n); x2 <- rnorm(n)
y <- rbinom(n, 1, plogis(-1.1 + 0.9 * x1 + 0.6 * x2))
df <- data.frame(x1 = x1, x2 = x2, y = y)
fit <- lrm(y ~ x1 + x2, data = df, x = TRUE, y = TRUE)
df$pred <- predict(fit, type = "fitted")
cal <- calibrate(fit, method = "boot", B = 40)
print(summary(cal))
dca_res <- dca(y ~ pred, data = df, thresholds = seq(0.05, 0.50, by = 0.05))
print(head(dca_res$dca, 12))
```

**Stata 代码骨架**
```stata
pmcalplot pred y
dca y pred, xstart(0.05) xstop(0.50) xby(0.05)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 按 Van Calster 分级报告校准指标：校准截距 (CITL)、校准斜率 (Calibration Slope) 与平滑校准曲线
- [ ] 同时给出 Brier Score（或缩放 Brier）作为综合准确度度量
- [ ] 明确解释 DCA 横轴阈值概率区间选取的临床决策依据及净获益 (Net Benefit) 优势区间

**顶刊范例 (Verified Exemplars)**
- **Medical decision making : an international journal of the Society for Medical Decision Making (2006)** — Vickers & Elkin 原创提出决策曲线分析 (DCA)，确立临床净获益评估标准。  
  *Decision curve analysis: a novel method for evaluating prediction models* (DOI: `10.1177/0272989x06295361` | PMID: `17099194` | PMCID: `PMC2577036`)
- **BMC medicine (2019)** — Van Calster 等在 BMC Medicine 确立现代预测模型校准度四层级诊断标准与常见误区。  
  *Calibration: the Achilles heel of predictive analytics* (DOI: `10.1186/s12916-019-1466-7` | PMID: `31842878` | PMCID: `PMC6912996`)
- **JAMA (2017)** — Alba 等在 JAMA 系统解读临床预测模型区分度与校准度的联合判读框架。  
  *Discrimination and Calibration of Clinical Prediction Models: Users' Guides to the Medical Literature* (DOI: `10.1001/jama.2017.12126` | PMID: `29049590`)
- **EClinicalMedicine (2026)** — EClinicalMedicine 多中心急诊脓毒症预测模型全面汇报外部队列校准曲线与 DCA 净获益。  
  *Development and external validation of an interpretable machine learning score for early sepsis identification in the emergency department: a multicentre retrospective cohort study* (DOI: `10.1016/j.eclinm.2026.104346` | PMID: `43141415` | PMCID: `PMC13835007`)

---

## M7-03 · 内/外部验证策略 — 预测模型内/外部验证策略

- **English Name**: Internal & External Validation Strategies  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: Internal validation, External validation, Cross-validation, Internal-external validation, Bootstrap optimism correction, 内部验证, 外部验证, 交叉验证, 模型内外部验证

**一句话定位**: 用 Bootstrap 乐观度校正做内部验证，用时间/地域/多中心交叉验证检验外部可迁移性。
**新手小情景 (Beginner Scenario)**: 【情景】你在自己医院 2018–2021 年病历里建了个急性肾损伤预测模型，训练集上 AUC 高达 0.91，结果拿到隔壁医院一试跌到 0.65。【为什么用】新手只把原数据随机 7:3 拆一份验证，不仅白白少用 30% 数据建模，而且同医院同年代数据太像，根本测不出模型换年代或换医院会不会水土不服。【有啥用】内部验证用 1,000 次 Bootstrap 扣除乐观偏倚，外部验证跨时间、跨医院或跨国队列实测，才能向顶刊审稿人证明你的模型真能外推落地，不是自娱自乐。

**何时使用 (When to Use)**
- 开发新临床预测模型需定量评估过拟合乐观度 (optimism)
- 拥有多中心、多医院或跨时段队列需验证模型外推能力
- 需决定是否按 Steyerberg 框架行内部-外部交叉验证 (IECV)

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 随机 7:3 切分验证 | 单次随机划分白白损失 30% 开发样本且结果随种子抖动，应改用 Bootstrap |
| Bootstrap 乐观度校正 | 利用 100% 样本建模并全程重演筛选步骤估计乐观度，高效稳健 |
| 独立时空外部验证 | 检验不同医院、年代、人群特征漂移下的校准与判别迁移力 |

**失效红线 (Failure Red Lines)**
- 仅做单次随机切分当“外部验证”或把全部变量筛选做在切分之前
- Bootstrap仅重抽样固定最终模型却漏掉变量筛选步骤重演
- 外部验证发现校准截距/斜率漂移却不报告也不做更新校准

**顶刊创新组合**: 全样本建模 + 1000× Bootstrap 收缩 + 跨院区时间外部验证 · 多中心数据内部-外部交叉验证 (Leave-One-Cluster-Out)

**检索分面**: outcome=`diagnostic_prediction, binary, time_to_event` | exposure=`categorical_ordinal, continuous_nonlinear` | pain_point=`prediction_validation`
**适配数据库**: EHR, MIMIC, UKB, Registry, Multi-Cohort

**数据前提**
- 任何插补、标准化及特征筛选步骤必须嵌套在重抽样/交叉验证折内部（严防数据泄漏）
- 外部验证队列尽量保证结局定义、预测因子测量口径与预测时距一致

**核心工具包**: R: `rms, boot` | Stata: `roctab, bsvalidation`

**R 最小可运行骨架**
```r
library(rms)
library(boot)
set.seed(42)
n <- 400
x1 <- rnorm(n); x2 <- rnorm(n); x3 <- rnorm(n)
y <- rbinom(n, 1, plogis(-0.8 + 0.9 * x1 + 0.5 * x2))
dev <- data.frame(x1 = x1[1:250], x2 = x2[1:250], x3 = x3[1:250], y = y[1:250])
ext <- data.frame(x1 = x1[251:400], x2 = x2[251:400], x3 = x3[251:400], y = y[251:400])
fit <- lrm(y ~ x1 + x2 + x3, data = dev, x = TRUE, y = TRUE)
val_int <- validate(fit, method = "boot", B = 40)
print(val_int)
ext_lp <- predict(fit, newdata = ext, type = "lp")
print(val.prob(plogis(ext_lp), ext$y, pl = FALSE))
```

**Stata 代码骨架**
```stata
logit y x1 x2 x3 if cohort==1
predict p_ext if cohort==2
pmcalplot p_ext y if cohort==2
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 内部验证优先用 Bootstrap 乐观度校正或重复交叉验证，并全程重演变量筛选/插补
- [ ] 汇报乐观度校正后的 C-index、校准斜率 (均匀收缩因子) 与外部验证性能
- [ ] 区分时间验证、地域验证与独立机构外部验证，并披露验证集样本量与事件数

**顶刊范例 (Verified Exemplars)**
- **Journal of clinical epidemiology (2016)** — Steyerberg & Harrell 确立内部、内部-外部交叉 (IECV) 与外部验证金标准框架。  
  *Prediction models need appropriate internal, internal-external, and external validation* (DOI: `10.1016/j.jclinepi.2015.04.005` | PMID: `25981519` | PMCID: `PMC5578404`)
- **Statistical methods in medical research (2017)** — Austin & Steyerberg 模拟证明低 EPV 下 Bootstrap 内部验证优于随机切分验证。  
  *Events per variable (EPV) and the relative performance of different strategies for estimating the out-of-sample validity of logistic regression models* (DOI: `10.1177/0962280214558972` | PMID: `25411322` | PMCID: `PMC5394463`)
- **EClinicalMedicine (2026)** — EClinicalMedicine 肾囊性病变深度学习模型完成多中心外部验证、读片试验与随机落地研究。  
  *CT-based AI risk support for cystic renal masses: multicenter validation, reader study, and a randomized implementation study* (DOI: `10.1016/j.eclinm.2026.104279` | PMID: `43022301` | PMCID: `PMC13755345`)

---

## M7-04 · 惩罚回归 LASSO — 惩罚回归 (LASSO / Ridge / Elastic Net)

- **English Name**: LASSO / Ridge / Elastic Net Regularization  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: LASSO regression, Elastic net, Penalized regression, 变量收缩筛选

**一句话定位**: 在损失函数中引入 L1/L2 惩罚压缩回归系数，防止高维特征共线性与小 EPV 过拟合。
**新手小情景 (Beginner Scenario)**: 【情景】你拿到蛋白组学或影像组学 150 个候选特征，但队列里真正发病的病例只有 110 人，想从中挑出最管用的几个特征建预测模型。【为什么用】用传统“先单因素 P<0.05 再逐步回归”筛变量，在特征多、共线强、事件少时极易把随机噪声选进来，导致系数虚高、换批数据就崩盘。【有啥用】LASSO / 弹性网在拟合时自动给系数加惩罚，把没用的冗余变量直接压缩到 0，同时适度缩小保留变量的系数以防过拟合，筛选和防虚高一步到位。

**何时使用 (When to Use)**
- 候选临床/组学/影像特征数十至上千维且高度共线
- 需同步完成变量稀疏筛选 (LASSO) 与系数收缩
- 交叉验证选择 lambda.min 或更稳健的 lambda.1se

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 逐步向后选择 (Stepwise) | Stepwise P值筛选不稳定且高估系数；LASSO 连续收缩并降低预测方差 |
| 随机森林/XGBoost | 惩罚回归保持线性可加方程，可直接导出评分公式与列线图 |

**失效红线 (Failure Red Lines)**
- 未对连续变量标准化(scale)直接跑LASSO导致量纲主宰惩罚
- 在全部数据先用LASSO筛出变量再放回普通回归不校正选择后推断
- 用lambda.min在极端小样本下仍保留大量噪音特征

**顶刊创新组合**: 嵌套交叉验证 LASSO/弹性网 + 外部队列校准验证 · LASSO Cox 压缩高维蛋白组/影像组特征构建精简风险评分

**检索分面**: outcome=`diagnostic_prediction, binary, time_to_event, continuous` | exposure=`continuous_nonlinear, categorical_ordinal` | pain_point=`prediction_validation, mixture_collinearity`
**适配数据库**: UKB, EHR, MIMIC, Registry, Multi-Cohort

**数据前提**
- 先完成训练集/验证集拆分后再在训练集内做标准化、插补与交叉验证调参
- 连续预测因子需标准化至同量纲以防惩罚项偏向大数值变量

**核心工具包**: R: `glmnet` | Stata: `lasso, elasticnet`

**R 最小可运行骨架**
```r
library(glmnet)
set.seed(704); n <- 300; p <- 40
X <- matrix(rnorm(n * p), n, p); colnames(X) <- paste0('v', 1:p)
y <- rbinom(n, 1, plogis(-0.5 + 0.9 * X[, 1] - 0.7 * X[, 2] + 0.5 * X[, 3]))
cvfit <- cv.glmnet(X, y, family = 'binomial', alpha = 1, nfolds = 5, type.measure = 'auc')
nz <- coef(cvfit, s = 'lambda.1se')
sel <- rownames(nz)[as.numeric(nz) != 0]
cat(sprintf('LASSO lambda.1se selected %d features: %s\n', length(sel) - 1, paste(sel[-1], collapse = ',')))
```

**Stata 代码骨架**
```stata
lasso logit y v1-v40, selection(cv, folds(10)) rseed(704)
lassocoef, display(coef, standardized)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 严防信息泄露：交叉验证选 lambda 与特征筛选必须在训练集内部独立完成
- [ ] 明确选用 lambda.min 还是更精简的 lambda.1se，并交代弹性网 alpha 调参网格
- [ ] 注意 LASSO 系数带有收缩偏倚，不可当成普通因果效应量直接做假设检验解读

**顶刊范例 (Verified Exemplars)**
- **The lancet. HIV (2019)** — Lancet HIV 用 81 项 EHR 变量经 LASSO 回归预测 3 年新发 HIV 风险  
  *Use of electronic health record data and machine learning to identify candidates for HIV pre-exposure prophylaxis: a modelling study.* (DOI: `10.1016/s2352-3018(19)30137-7` | PMID: `31285183` | PMCID: `PMC7152802`)
- **BMC medicine (2022)** — BMC Med 11 万 UKB 队列用 10 折交叉验证弹性网从代谢组筛选痴呆预测因子  
  *Plasma metabolomic profiles of dementia: a prospective study of 110,655 participants in the UK Biobank.* (DOI: `10.1186/s12916-022-02449-3` | PMID: `35965319` | PMCID: `PMC9377110`)
- **JAMA neurology (2022)** — JAMA Neurol 创伤性脑损伤队列采用自适应 LASSO 构建早期癫痫预测模型  
  *Risk Factors and Prognosis of Early Posttraumatic Seizures in Moderate to Severe Traumatic Brain Injury.* (DOI: `10.1001/jamaneurol.2021.5420` | PMID: `35188950` | PMCID: `PMC8861899`)

---

## M7-05 · 机器学习生存分析 — 机器学习生存分析 (RSF / XGBoost)

- **English Name**: ML Survival (RSF / XGBoost / DeepSurv)  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Random survival forest, XGBoost survival, DeepSurv, 机器学习生存模型

**一句话定位**: 用随机生存森林或梯度提升生存模型捕捉高维非线性特征与复杂交互，预测右删失风险。
**新手小情景 (Beginner Scenario)**: 【情景】在 MIMIC 重症数据库里，你有上百项生命体征、呼吸机参数和化验指标，想预测患者 90 天生存率，各指标间可能存在复杂的阈值和组合交互。【为什么用】传统 Cox 假设所有变量对风险都是简单线性叠加，遇到高维复杂非线性交互时捕捉能力受限；普通分类机器学习又不会正确处理中途出院/失访的右删失。【有啥用】随机生存森林（RSF）和 XGBoost 生存模型专为右删失时间数据设计，能自动挖掘高维非线性与交互，再通过时间依赖 AUC 和综合 Brier 分数与传统 Cox 公平比拼。

**何时使用 (When to Use)**
- 存在海量实验室/动态指标或强非线性特征交互
- 需要比较 ML 生存模型相对常规 Cox 是否有净增效
- 结合时间依赖 AUC、IBS (综合 Brier 分数) 综合评价

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 常规 Cox 比例风险 | Cox 可解释性强且不易过拟合；ML 需大样本与严格调参才有优势 |
| LASSO-Cox 惩罚生存 | LASSO-Cox 仍为线性可加，RSF/XGBoost 自动捕捉树型高阶交互 |

**失效红线 (Failure Red Lines)**
- 黑箱模型只报训练集C-index且未调参对比正则化Cox基线
- 未汇报时间依赖Brier Score/校准曲线仅凭排序AUC宣称优胜
- 缺失数据未纳入嵌套管道造成数据泄漏

**顶刊创新组合**: RSF / XGBoost 生存模型 + 时间依赖 AUC 与综合 Brier 分数对比 Cox · 机器学习生存模型 + 跨中心外部验证 + 校准重标定

**检索分面**: outcome=`time_to_event, diagnostic_prediction` | exposure=`continuous_nonlinear, time_varying` | pain_point=`prediction_validation, non_linearity_threshold`
**适配数据库**: MIMIC, UKB, EHR, SEER, Registry

**数据前提**
- 大样本量与足够事件数 (EPV 充足) 以支撑非线性树模型或神经网络训练
- 严守时间外或跨中心外部验证集隔离，避免纯内部拆分高估性能

**核心工具包**: R: `randomForestSRC, survival` | Stata: `stcox`

**R 最小可运行骨架**
```r
library(randomForestSRC); library(survival)
set.seed(705); n <- 250
dat <- data.frame(time = rexp(n, 0.1), status = rbinom(n, 1, 0.6),
                  x1 = rnorm(n), x2 = rnorm(n), x3 = rnorm(n))
fit <- rfsrc(Surv(time, status) ~ x1 + x2 + x3, data = dat, ntree = 200, importance = TRUE)
cat(sprintf('RSF OOB C-index=%.3f\n', 1 - tail(fit$err.rate, 1)))
```

**Stata 代码骨架**
```stata
* Stata 常以 Cox/灵活参数生存模型作基准对照，树模型生存预测多在 R/Python 完成
stset time, failure(status==1)
stcox x1 x2 x3
estat concordance
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 必须与精心调参的传统 Cox (+样条) 同台比较区分度、校准度与临床净获益
- [ ] 完整披露超参数调优策略、随机种子、交叉验证折数及事件删失处理方式
- [ ] 报告时间依赖 C-index 与综合 Brier 分数 (IBS)，不能只报单一截断点的二分类 AUC

**顶刊范例 (Verified Exemplars)**
- **Nature (2024)** — Nature 肿瘤真实世界队列融合 NLP 与结构化特征用机器学习预测总生存  
  *Automated real-world data integration improves cancer outcome prediction.* (DOI: `10.1038/s41586-024-08167-5` | PMID: `39506116` | PMCID: `PMC11655358`)
- **Nature medicine (2025)** — Nature Med 常规血检队列开发并验证 SCORPIO 机器学习免疫治疗生存预测系统  
  *Prediction of checkpoint inhibitor immunotherapy efficacy for cancer using routine blood tests and clinical data.* (DOI: `10.1038/s41591-024-03398-5` | PMID: `39762425` | PMCID: `PMC11922749`)
- **Nature communications (2022)** — Nat Commun 结直肠癌队列集成多种生存机器学习算法筛选共识预后特征  
  *Machine learning-based integration develops an immune-derived lncRNA signature for improving outcomes in colorectal cancer.* (DOI: `10.1038/s41467-022-28421-6` | PMID: `35145098` | PMCID: `PMC8831564`)

---

## M7-06 · 模型解释 SHAP — SHAP 可解释性与特征归因

- **English Name**: SHAP Explainability & Feature Attribution  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: SHAP values, Shapley additive explanations, 机器学习可解释性

**一句话定位**: 基于合作博弈论 Shapley 值定量分解每个特征对个体与全局机器学习预测结果的边际贡献。
**新手小情景 (Beginner Scenario)**: 【情景】你的 XGBoost 模型预测某患者术后大出血概率高达 68%，但临床医生不敢信一个只吐数字、不讲道理的“黑盒模型”。【为什么用】传统的特征重要性只能告诉你全局哪个变量重要，却没法给某一位具体病人解释“到底是因为他年纪大、血小板低，还是因为吃了抗凝药才高危”。【有啥用】SHAP 基于博弈论公平分摊贡献，既能画全局蜂群图看每个特征高低值如何推升或拉低风险，又能给单个病人画瀑布图逐项亮明“各项指标分别加减了多少风险”。

**何时使用 (When to Use)**
- 黑箱树模型或深度学习模型需向临床医生解释预测依据
- 展示全局特征重要度 beeswarm 图及非线性单特征依赖图
- 呈现单名典型患者风险升高/降低的局部瀑布图归因

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 树模型内置 Gini 重要度 | Gini 重要度偏爱高基数连续变量且无正负方向，SHAP 满足局部精确性与一致性 |
| 线性模型回归系数 | 回归系数仅给出固定全局斜率，SHAP 刻画个体化上下文交互归因 |

**失效红线 (Failure Red Lines)**
- 将预测特征的SHAP贡献误解为干预该特征能改变结局的因果效应
- 特征高度共线时未注意条件SHAP与边际SHAP的归因分摊偏差
- 仅对训练集画SHAP而不对独立测试集检查解释稳定性

**顶刊创新组合**: XGBoost/LightGBM + TreeSHAP 全局蜂群图与个体瀑布图双层解释 · SHAP 交互值拆解关键生物标志物非线性拐点与协同风险

**检索分面**: outcome=`diagnostic_prediction, binary, time_to_event` | exposure=`continuous_nonlinear, categorical_ordinal` | pain_point=`prediction_validation`
**适配数据库**: MIMIC, EHR, UKB, Registry, TriNetX

**数据前提**
- 已训练完成并经外部验证表现良好的黑盒机器学习预测模型
- 在独立测试集上计算 SHAP 值，注意高度共线特征会分散归因权重

**核心工具包**: R: `xgboost` | Stata: `logit`

**R 最小可运行骨架**
```r
library(xgboost)
set.seed(706); n <- 250
X <- matrix(rnorm(n * 5), n, 5); colnames(X) <- c('age','plt','lactate','sofa','cr')
y <- rbinom(n, 1, plogis(-0.6 + 0.9 * X[, 1] - 0.8 * X[, 2] + 0.7 * X[, 3]))
dtrain <- xgb.DMatrix(data = X, label = y)
bst <- xgb.train(params = list(objective = 'binary:logistic', max_depth = 3, eta = 0.1),
                 data = dtrain, nrounds = 30, verbose = 0)
shap <- predict(bst, X, predcontrib = TRUE)
imp <- sort(colMeans(abs(shap[, colnames(X)])), decreasing = TRUE)
cat('Mean |SHAP|:', paste(names(imp), round(imp, 3), sep = '=', collapse = ', '), '\n')
```

**Stata 代码骨架**
```stata
* SHAP 值计算通常在 Python(shap) 或 R(xgboost/kernelshap) 完成并导出汇总图
logit y age plt lactate sofa cr
margins, dydx(*)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 明确区分“特征对预测值的贡献 (SHAP)”与“临床因果效应”，严禁把 SHAP 解读为因果
- [ ] 同时给出全局平均绝对 SHAP 排序与至少 1-2 例典型高/低危患者个体解释图
- [ ] 说明是否存在高度共线特征导致重要性在相关变量间被稀释

**顶刊范例 (Verified Exemplars)**
- **BMC medical informatics and decision making (2026)** — MIMIC-IV 糖尿病脓毒症队列用 SHAP 量化机器学习院内死亡预测特征贡献  
  *Application of machine learning prediction models for in-hospital mortality in diabetic sepsis patients: a study based on the MIMIC IV database.* (DOI: `10.1186/s12911-026-03580-4` | PMID: `42907983` | PMCID: `PMC13688817`)
- **Frontiers in neurology (2026)** — MIMIC-IV 颈髓损伤队列开发可解释机器学习模型并用 SHAP 剖析 28 天死亡预测  
  *Interpretable machine learning for predicting 28-day mortality after cervical spinal cord injury: development and external validation.* (DOI: `10.3389/fneur.2026.1955966` | PMID: `43100944` | PMCID: `PMC13808919`)
- **PLOS digital health (2026)** — 多中心重症尿路感染队列用 SHAP 生成个体级决策归因可视化  
  *An explainable machine learning model for predicting in-hospital mortality in critically ill patients with urinary tract infection: A multicenter cohort study.* (DOI: `10.1371/journal.pdig.0001847` | PMID: `43118171` | PMCID: `PMC13822994`)

---

## M7-07 · 诊断ROC/时依ROC — 诊断试验准确性与时依 ROC (DeLong / timeROC)

- **English Name**: Diagnostic Accuracy & Time-Dependent ROC (DeLong / timeROC)  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: ROC analysis, DeLong test, Time-dependent ROC, AUROC, Youden index, 诊断试验准确性, 时依ROC

**一句话定位**: 评估生物标志物或影像工具的灵敏度、特异度与 AUC，并用 DeLong 检验或时依 ROC 比较优劣。
**新手小情景 (Beginner Scenario)**: 【情景】你开发了一个新的血液标志物或 AI 阅片模型，想证明它筛查早期肿瘤比现有传统指标更准，或者想知道它在随访第 1 年、第 3 年、第 5 年的区分能力会不会衰减。【为什么用】只看两个模型的 AUC 一个 0.85、一个 0.81 没法说明差异有统计学意义；如果结局是带删失的生存数据，直接套普通二分类 ROC 还会因为忽略失访时间而算错精度。【有啥用】二分类诊断用 ROC 算灵敏度/特异度/约登指数并用 DeLong 检验比高低；带删失随访结局则用时依 ROC（timeROC）按 IPCW 加权，精准汇报 1/3/5 年动态 AUC。

**何时使用 (When to Use)**
- 对比新生物标志物/AI影像与现有标准工具的诊断区分度
- 需给出临床筛查截断值对应的灵敏度、特异度及PPV/NPV
- 含删失生存结局需评估特定随访时间点(1/3/5年)动态AUC

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 校准度与决策曲线 (DCA) | ROC/AUC 仅衡量排序区分能力；校准度与 DCA 进一步检验预测概率准不准及临床净获益 |
| Harrell C-index | C-index 给出全随访期单一综合区分度；时依 ROC 展示各具体时间点 t 的区分度演变 |

**失效红线 (Failure Red Lines)**
- 对含大量右删失的生存数据直接按结局0/1跑普通二分类ROC忽略删失偏倚
- 病例对照富集样本直接汇报PPV/NPV却未按目标人群真实患病率校正
- 在训练集内自选约登最佳切点直接报灵敏度/特异度未经外部验证

**顶刊创新组合**: ROC + DeLong 检验 + McNemar 配对检验同步比较 AUC 与固定阈值灵敏度/特异度 · 时依 ROC (timeROC) + 校准曲线 + 决策曲线 (DCA) 完整满足 STARD/TRIPOD 报告

**检索分面**: outcome=`diagnostic_prediction, binary, time_to_event` | exposure=`continuous_nonlinear, binary_treatment` | pain_point=`prediction_validation, effect_scale_interpretation`
**适配数据库**: EHR, Registry, MIMIC, UKB, NHANES, Multi-Cohort

**数据前提**
- 明确独立且统一的金标准参考诊断（病理、核酸或公认临床标准），防止验证偏倚
- 生存时依 ROC 需提供完整随访时间、事件状态及竞争风险编码（若有）

**核心工具包**: R: `pROC, timeROC, survival` | Stata: `roctab, roccomp`

**R 最小可运行骨架**
```r
library(pROC)
library(survival)
library(timeROC)
set.seed(707); n <- 260
y <- rbinom(n, 1, 0.35)
m1 <- rnorm(n, mean = 0.9 * y, sd = 1)
m2 <- rnorm(n, mean = 1.5 * y, sd = 1)
r1 <- roc(y, m1, quiet = TRUE); r2 <- roc(y, m2, quiet = TRUE)
dl <- roc.test(r1, r2, method = 'delong')
surv_t <- rexp(n, rate = exp(0.4 * m2 - 1.5)); ev <- rbinom(n, 1, 0.6)
troc <- timeROC(T = surv_t, delta = ev, marker = m2, cause = 1, times = c(1, 3), iid = TRUE)
cat(sprintf('AUC1=%.3f vs AUC2=%.3f (DeLong p=%.4g) | tAUC(1y)=%.3f, tAUC(3y)=%.3f\n',
            auc(r1), auc(r2), dl$p.value, troc$AUC[1], troc$AUC[2]))
```

**Stata 代码骨架**
```stata
roctab y m2, detail
roccomp y m1 m2
* Paired sensitivity/specificity comparison at fixed cutoffs
mcc test1_pos test2_pos if y == 1
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 遵循 STARD 2015 规范报告金标准定义、盲法判读流程及剔除不确定结果的比例
- [ ] 对比配对模型 AUC 使用 DeLong 检验（含 95% CI），极度不平衡结局加报 PR-AUC
- [ ] 生存结局区分度使用 IPCW 加权时依 ROC（存在竞争风险时指明 cause=1），而非朴素二分类 ROC

**顶刊范例 (Verified Exemplars)**
- **The Lancet. Digital health (2019)** — NLST训练+PanCan盲法验证，用时依ROC对比深度学习评分与Lung-RADS的1-3年AUC  
  *Prediction of lung cancer risk at follow-up screening with low-dose CT: a training and validation study of a deep learning method.* (DOI: `10.1016/s2589-7500(19)30159-1` | PMID: `32864596` | PMCID: `PMC7450858`)
- **Nature communications (2020)** — 多中心甲状腺癌影像队列跨设备验证AUC达0.90-0.93，并以DeLong检验与DCA证实占优  
  *Lymph node metastasis prediction of papillary thyroid carcinoma based on transfer learning radiomics.* (DOI: `10.1038/s41467-020-18497-3` | PMID: `32968067` | PMCID: `PMC7511309`)
- **Radiology (2021)** — 1.47万张EHR胸片以RT-PCR为金标准，联用McNemar与DeLong检验对比AI与5名放射科医生  
  *DeepCOVID-XR: An Artificial Intelligence Algorithm to Detect COVID-19 on Chest Radiographs Trained and Tested on a Large U.S. Clinical Data Set.* (DOI: `10.1148/radiol.2020203511` | PMID: `33231531` | PMCID: `PMC7993244`)

---
