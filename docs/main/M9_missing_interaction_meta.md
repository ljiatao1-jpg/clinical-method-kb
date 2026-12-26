# M9 · 缺失/交互/敏感/跨队列 (Missing Data, Interaction, Sensitivity & IPD Meta)

> **Track**: Main Track | **卡片数**: 7（已填充核心卡 7 / 待补范例 0）
> **定位说明**: 覆盖未测量混杂量化、相加交互作用、跨队列合并、多重插补与抽样设计。

---

## M9-01 · E值与阴性对照 — E 值与阴性对照检验 (未测量混杂量化)

- **English Name**: E-Value & Negative Control Outcomes/Exposures  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: E-value, Negative control outcome, Negative control exposure, 未测量混杂检验

**一句话定位**: 用 E 值量化推翻结果所需未测混杂强度，并用阴性对照结局或暴露实证侦测残留偏倚。
**新手小情景 (Beginner Scenario)**: 【情景】你用 EHR 算出新药降低全因死亡率 HR=0.72，审稿人直接灵魂发问：“你库里没录吸烟、运动和收入，会不会全是这些未测量混杂造出来的假象？”【为什么用】观察性研究永远没法把世上所有混杂都测全，光在讨论段嘴上写一句“可能存在残留混杂”根本说服不了顶刊审稿人。【有啥用】算 E 值告诉你“未测混杂至少要同时把用药和死亡风险拉高到 2.1 倍以上才能推翻结论”；再测一个阴性对照结局（如看这药会不会莫名降低车祸率），用实证数据自证偏倚很小。

**何时使用 (When to Use)**
- 观察性队列面临审稿人质疑“存在未测混杂或健康偏倚”
- 无法直接获取吸烟/虚弱/经济细节等潜在混杂数据时
- 用与目标结局生物学无关但共受同源混杂影响的指标作阴性对照

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| E-value 敏感性公式 | 纯数学下界计算不需新数据，定量告诉审稿人混杂需多强才能归零 |
| 阴性对照结局 (NCO) | 实证在真实队列中跑检验，若 NCO 也呈虚假显著即暴露残留混杂 |
| 定量偏倚分析 (QBA) | QBA 需指定先验偏倚参数分布，E-value 更简洁免先验 |

**失效红线 (Failure Red Lines)**
- 不管实际背景仅机械报一个E-value=1.3却宣称“绝对稳健”
- 挑选本身可能受药物/疾病影响的指标(如全因住院)当阴性对照
- 在效应量很微弱或接近1时只看点估计E-value而漏报CI下限E-value

**顶刊创新组合**: 主分析 IPTW/TTE + 阴性对照结局 (NCO) + E-value 双保险 · 多阴性对照结果校准 (Empirical Calibration)

**检索分面**: outcome=`binary, time_to_event, continuous` | exposure=`binary_treatment, continuous_nonlinear` | pain_point=`unmeasured_confounding, database_sampling_bias`
**适配数据库**: TriNetX, EHR, UKB, Medicare, CPRD, Claims

**数据前提**
- 计算 E-value 时需提供准确的相对效应估计（RR/OR/HR 及 95% CI），常见结局 HR 需注意罕见事件转换
- 阴性对照结局/暴露须具备明确可验证的“与暴露无因果关联”生物学先验

**核心工具包**: R: `EValue` | Stata: `evalue`

**R 最小可运行骨架**
```r
library(EValue)
# Compute E-value for an observed HR (rare outcome) or RR
res_rr <- evalues.RR(est = 1.65, lo = 1.28, hi = 2.13, true = 1)
print(res_rr)
res_hr <- evalues.HR(est = 0.72, lo = 0.58, hi = 0.89, rare = TRUE)
print(res_hr)
```

**Stata 代码骨架**
```stata
evalue hr 0.72, lcl(0.58) ucl(0.89) rare
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 同时报告点估计的 E-value 与靠近无效线一侧置信区间边界的 E-value
- [ ] 结合文献已知强混杂因素强度背景解读 E-value 是否具有实质可信度
- [ ] 选定阴性对照结局 (NCO) 时说明为何其与暴露无真实因果关系却共享相同就医/健康偏倚源

**顶刊范例 (Verified Exemplars)**
- **Annals of internal medicine (2017)** — VanderWeele & Ding 在 Annals of Internal Medicine 原创提出 E-value 度量未测混杂稳健性。  
  *Sensitivity Analysis in Observational Research: Introducing the E-Value* (DOI: `10.7326/m16-2607` | PMID: `28693043`)
- **Epidemiology (Cambridge, Mass.) (2010)** — Lipsitch 等在 Epidemiology 系统阐述阴性对照暴露与阴性对照结局识别偏倚的原理。  
  *Negative controls: a tool for detecting confounding and bias in observational studies* (DOI: `10.1097/ede.0b013e3181d61eeb` | PMID: `20335814` | PMCID: `PMC3053408`)
- **Current epidemiology reports (2020)** — Shi 等系统综述现代流行病学阴性对照设计及混杂矫正最新进展。  
  *A Selective Review of Negative Control Methods in Epidemiology* (DOI: `10.1007/s40471-020-00243-4` | PMID: `33996381` | PMCID: `PMC8118596`)
- **Diabetes, obesity & metabolism (2026)** — TriNetX 目标试验模拟联用五项阴性对照结局与 E-value 排查残留混杂。  
  *Cardiorenal Mortality and Safety Outcomes of GLP-1 Receptor Agonists in Type 2 Diabetes With BMI Below 27 kg/m2: A Target Trial Emulation* (DOI: `10.1111/dom.71266` | PMID: `42642357` | PMCID: `PMC13646335`)

---

## M9-02 · 亚组与相加交互 RERI — 亚组分析与相加交互作用 (RERI)

- **English Name**: Subgroup Analysis & Additive Interaction (RERI)  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: Subgroup analysis, Stratified analysis, RERI, Additive interaction, Effect modification, 亚组分析, 分层分析, 亚组交互检验

**一句话定位**: 除乘积交互 P-interaction 外，更需计算公共卫生意义更直接的相加交互指标 RERI/AP/SI。
**新手小情景 (Beginner Scenario)**: 【情景】你发现携带 CHIP 克隆突变会增高眼病风险，高血压也会增高眼病风险，你想知道“既有突变又有高血压”的人是不是惨上加惨、应该优先重点筛查。【为什么用】新手只会在回归里加一个乘积项看 P-interaction，但即使乘积交互不显著，两因素叠加在真实人群里多出来的绝对病例数仍可能远超简单相加。【有啥用】相加交互分析算出 RERI、AP 和 SI，直接量化“两个危险因素撞在一起额外多催生了多少比例的病人”，在公共卫生和精准干预优先级判断上比乘积交互更有说服力。

**何时使用 (When to Use)**
- 评估两种危险因素(如遗传风险+不良生活)联合作用是否超相加
- 按年龄/性别/共病做预设亚组森林图与正式交互检验
- 依 Knol & VanderWeele 标准呈现联合效应与各分层独立效应

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 乘积交互 (A×B 系数) | 乘积交互依赖模型尺度且常忽略联合超额绝对病例；RERI 直接对应公共卫生归因 |
| 单纯亚组分层汇报 | 仅在两组分开看 P 值极易产生假阳性异质性，必须检验组间正式交互 P |
| 线性风险差模型 | 直接估绝对风险差可求真实相加交互；Logistic/Cox 需藉 RERI 近似 |

**失效红线 (Failure Red Lines)**
- A组p=0.03而B组p=0.09即宣称存在亚组差异却不报P-interaction
- 探索数十个未预设亚组不做多重检验校正直接挑显著者写结论
- 计算RERI前对保护性暴露未重编码为危险侧导致RERI公式失效

**顶刊创新组合**: 联合 4 组效应表 + 相加交互 RERI/AP + 乘积交互 P · FDR 多重校正探索性亚组森林图

**检索分面**: outcome=`binary, time_to_event` | exposure=`binary_treatment, categorical_ordinal` | pain_point=`effect_scale_interpretation, confounding_selection`
**适配数据库**: UKB, NHANES, CHARLS, HRS

**数据前提**
- 计算 RERI 前必须将两暴露编码为“共同参考基线风险最低者 (0,0)”（即保护因素需反编码为缺失保护的风险侧）
- 区分效应修饰 (单一因果暴露在不同亚组差异) 与联合交互 (双暴露共同干预)

**核心工具包**: R: `interactionR, survival` | Stata: `ic`

**R 最小可运行骨架**
```r
library(interactionR)
set.seed(42)
n <- 400
e1 <- rbinom(n, 1, 0.35); e2 <- rbinom(n, 1, 0.35)
age <- rnorm(n, 60, 8)
y <- rbinom(n, 1, plogis(-2.2 + 0.6 * e1 + 0.5 * e2 + 0.8 * e1 * e2 + 0.02 * (age - 60)))
df <- data.frame(y = y, e1 = e1, e2 = e2, age = age)
fit <- glm(y ~ e1 * e2 + age, family = binomial(), data = df)
res <- interactionR(fit, exposure_names = c("e1", "e2"), ci.type = "delta")
print(res$dframe)
```

**Stata 代码骨架**
```stata
logistic y i.e1##i.e2 age
ic y e1 e2, cov(age)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 按照 Knol & VanderWeele 表格式同步呈现实体交叉表：双参考 (0,0)、单暴露 (1,0)/(0,1) 与联合暴露 (1,1)
- [ ] 同时报告相加交互 (RERI, AP, SI) 及乘积交互 P 值，且说明采用 Delta 法或 Bootstrap (MOVER) 求 CI
- [ ] 区分事前预设亚组与探索性亚组（必要时采用 FDR 校正多重交互检验）

**顶刊范例 (Verified Exemplars)**
- **International journal of epidemiology (2012)** — Knol & VanderWeele (2012) 在 IJE 制定效果修饰与相加/乘积交互标准表格汇报规范。  
  *Recommendations for presenting analyses of effect modification and interaction* (DOI: `10.1093/ije/dyr218` | PMID: `22253321` | PMCID: `PMC3324457`)
- **European journal of epidemiology (2005)** — Andersson 等经典阐述 RERI、AP、SI 相加生物交互计算与防反向编码陷阱。  
  *Calculating measures of biological interaction* (DOI: `10.1007/s10654-005-7835-x` | PMID: `16119429`)
- **The New England journal of medicine (2007)** — Wang 等在 NEJM 确立临床试验与队列亚组分析预设规则及防误读红线。  
  *Statistics in medicine--reporting of subgroup analyses in clinical trials* (DOI: `10.1056/nejmsr077003` | PMID: `18032770`)
- **BMC public health (2026)** — 2026 队列研究联用 Cox 模型与 RERI/AP 定量评估空气污染与低社会经济地位相加交互。  
  *Air pollution, socioeconomic status and the risk of incident rheumatic heart disease: a prospective cohort study* (DOI: `10.1186/s12889-026-27873-5` | PMID: `42192393` | PMCID: `PMC13386850`)

---

## M9-03 · 两阶段 IPD Meta — 两阶段跨队列个体数据合并 (Two-Stage IPD Meta)

- **English Name**: Two-Stage Cross-Cohort IPD Meta-Analysis  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: Two-stage IPD meta-analysis, Cross-cohort pooling, 多队列两阶段合并

**一句话定位**: 先在各协调队列独立拟合同一模型，再用随机效应 Meta 合并效应量，保留队列特有基线风险与权重。
**新手小情景 (Beginner Scenario)**: 【情景】你同时手握美国 HRS、中国 CHARLS、欧洲 SHARE 三个老龄队列，想做跨国大样本验证“握力弱增加卒中风险”，但各国抽样权重、基线发病率和人种差异明显。【为什么用】如果把三国原始行硬拼成一张大表跑单一回归，会强迫三国共享同一条基线风险曲线和混杂系数，还经常没法同时兼容各库独特的复杂抽样权重。【有啥用】两阶段 IPD Meta 先在三国各自用统一代码独立建模（保留各库专属基线风险和权重），再用随机效应 Meta 合并结果并汇报异质性 I²，既合规又极具说服力。

**何时使用 (When to Use)**
- 跨国多老龄队列(CHARLS/HRS/ELSA/SHARE/UKB)联合验证
- 各队列抽样权重结构、基线死亡率或协变量测量口径不完全一致
- 数据因隐私法规无法集中汇聚但可分布式输出聚合估计

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 一阶段直接混池 (One-Stage) | 直接拼接要求变量与权重完全同构，两阶段容许各队列用自身调查权重与分层基线 |
| 传统文献汇总 Meta | 两阶段 IPD 由研究者统一协调协变量定义与模型设定，彻底消除发表与口径偏倚 |
| 固定效应分队列验证 | 两阶段随机效应量化跨队列异质性 I² 与预测区间 |

**失效红线 (Failure Red Lines)**
- 把含不同调查抽样权重的跨国队列直接原始拼接混跑一阶段回归
- 未对各队列暴露/结局量纲与编码做事前协调(harmonization)就合并
- 仅3个队列硬跑复杂元回归或忽略汇报异质性I²与τ²

**顶刊创新组合**: CHARLS+HRS+ELSA+SHARE 协调变量 + 两阶段 REML Meta · 两阶段 IPD Meta + 留一队列敏感性 (Leave-One-Cohort-Out)

**检索分面**: outcome=`binary, continuous, time_to_event` | exposure=`binary_treatment, continuous_nonlinear, categorical_ordinal` | pain_point=`cross_cohort_pooling, database_sampling_bias`
**适配数据库**: CHARLS, HRS, ELSA, SHARE, UKB, Multi-Cohort

**数据前提**
- 先建立统一变量协调表 (Data Harmonization Dictionary)，核实各队列题项映射等价性
- 第一阶段各队列内独立使用等价模型结构（含各自抽样权重或聚类的稳健方差）

**核心工具包**: R: `metafor, meta` | Stata: `ipdmetan, meta`

**R 最小可运行骨架**
```r
library(metafor)
library(meta)
# Stage 1 outputs from harmonized cohorts (log HR and SE)
cohorts <- data.frame(
  study = c("UKB", "HRS", "CHARLS", "ELSA"),
  yi = log(c(1.24, 1.31, 1.18, 1.29)),
  sei = c(0.05, 0.08, 0.09, 0.10)
)
res_re <- rma(yi = yi, sei = sei, data = cohorts, method = "REML")
print(res_re)
m_gen <- metagen(TE = yi, seTE = sei, studlab = study, data = cohorts, sm = "HR", common = FALSE, random = TRUE)
summary(m_gen)
```

**Stata 代码骨架**
```stata
ipdmetan, study(cohort) re(reml): stcox i.exposure covariates
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 附跨队列变量协调对照表，明确说明测量口径差异（如学历/收入三分位重映射）
- [ ] 解释选用两阶段 IPD 合并的原因（保留各队列独立基线风险或复杂调查权重）
- [ ] 第二阶段汇报随机效应估计方法 (如 REML)、异质性 I²/τ² 及留一队列剔除稳健性

**顶刊范例 (Verified Exemplars)**
- **BMJ (Clinical research ed.) (2010)** — Riley 等在 BMJ 系统阐述个体参与者数据 (IPD) Meta 分析的实施规范与协调优势。  
  *Meta-analysis of individual participant data: rationale, conduct, and reporting* (DOI: `10.1136/bmj.c221` | PMID: `20139215`)
- **Statistics in medicine (2017)** — Burke 等在 Statistics in Medicine 详尽比较两阶段与一阶段 IPD Meta 的方法学等价条件与取舍。  
  *Meta-analysis using individual participant data: one-stage and two-stage approaches, and why they may differ* (DOI: `10.1002/sim.7141` | PMID: `27747915` | PMCID: `PMC5297998`)
- **BMC women's health (2026)** — 2026 研究在 CHARLS、ELSA 与 HRS 三大跨国队列应用两阶段 IPD Meta 分析妊娠丢失与代谢共病。  
  *Pregnancy loss and prevalent cardiometabolic multimorbidity: a two-stage individual participant data analysis of CHARLS, ELSA, and HRS* (DOI: `10.1186/s12905-026-04767-7` | PMID: `42972542` | PMCID: `PMC13729411`)
- **The journal of nutrition, health & aging (2026)** — 2026 跨国队列协调分析应用个体参与者数据合并模型验证内在能力下降预测痴呆。  
  *Intrinsic capacity impairment and incident dementia across three population-based cohorts: a harmonized individual participant data analysis* (DOI: `10.1016/j.jnha.2026.100983` | PMID: `42727174` | PMCID: `PMC13586862`)

---

## M9-04 · 多重插补 MICE — 链式方程多重插补 (MICE)

- **English Name**: Multiple Imputation by Chained Equations (MICE)  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: MICE, Multiple imputation, Rubin's rules, 链式方程插补

**一句话定位**: 在随机缺失 (MAR) 假定下生成 m 套插补数据集各自建模，按 Rubin 规则合并点估计与方差。
**新手小情景 (Beginner Scenario)**: 【情景】你的队列里有 2 万人，但 BMI、血脂、血糖、教育程度各缺 10%–15%，一旦只保留“所有变量全齐”的完整个案，瞬间砍掉将近一半样本。【为什么用】粗暴删掉缺失行既浪费样本又容易引入选择偏倚；用全体均值单次填补又会人为压扁方差，让标准误虚小、P 值假显著。【有啥用】链式方程多重插补（MICE）利用其他已知特征生成 20 套略带合理不确定性的完整数据集，分别跑完模型再用 Rubin 规则合并，既保住样本量又如实计入插补不确定性。

**何时使用 (When to Use)**
- 协变量存在 5%-40% 缺失且直接完整个案分析 (CCA) 丢样严重
- 缺失与已测变量相关（满足 MAR 而非 MCAR）
- 插补模型须将结局指标及 Nelson-Aalen 累积风险一并纳入

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 完整个案分析 CCA | CCA 在 MAR 下常产生严重偏倚，MICE 保留全部个案并还原不确定性 |
| 缺失指示哑变量法 | 缺失指标法仅适用预测模型中缺失本身有含义，病因研究中使用易致有偏估计 |

**失效红线 (Failure Red Lines)**
- 插补模型漏掉结局变量Y或Nelson-Aalen累积风险导致向零偏倚
- 先插补一次取均值当真数据跑回归严重低估标准误
- 跨多波面板数据直接宽格式/长格式混用忽略个体内聚类结构

**顶刊创新组合**: MICE 纳入 Nelson-Aalen 累积风险与结局变量 + Rubin 规则合并 · MICE (MAR 主分析) + Delta 偏移临界点 (MNAR) 双层敏感性验证

**检索分面**: outcome=`binary, continuous, time_to_event` | exposure=`binary_treatment, continuous_nonlinear` | pain_point=`missing_data`
**适配数据库**: UKB, HRS, CHARLS, CPRD, EHR, NHANES

**数据前提**
- 先诊断缺失率与缺失模式，确保插补模型包含结局变量及强相关辅助变量
- 插补次数 m 建议不少于最大缺失百分比 (常见 m=20-50)

**核心工具包**: R: `mice, survival` | Stata: `mi impute chained, mi estimate`

**R 最小可运行骨架**
```r
library(mice); library(survival)
set.seed(904); n <- 220
dat <- data.frame(time = rexp(n, 0.1), status = rbinom(n, 1, 0.5),
                  x = rnorm(n), bmi = rnorm(n, 26, 4), age = rnorm(n, 60, 8))
dat$bmi[sample(n, 35)] <- NA
dat$na_haz <- nelsonaalen(dat, time, status)
imp <- mice(dat, m = 5, method = 'pmm', maxit = 5, printFlag = FALSE, seed = 904)
fit <- with(imp, coxph(Surv(time, status) ~ x + bmi + age))
pooled <- summary(pool(fit), conf.int = TRUE, exponentiate = TRUE)
cat(sprintf('MICE pooled HR=%.2f\n', pooled$estimate[pooled$term == 'x']))
```

**Stata 代码骨架**
```stata
mi set mlong
mi register imputed bmi
mi impute chained (pmm, knn(5)) bmi = x age status na_haz, add(20) rseed(904)
mi stset time, failure(status==1)
mi estimate, hr: stcox x bmi age
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 生存分析做 MICE 时必须在插补模型里同时纳入事件指示符与 Nelson-Aalen 累积风险
- [ ] 明确汇报各变量缺失比例、插补次数 m、插补方法 (如 PMM/logreg) 及收敛轨迹图
- [ ] 与完整个案分析 (CCA) 并列对比，并针对疑似 MNAR 变量补充 Delta 临界点敏感性

**顶刊范例 (Verified Exemplars)**
- **Chest (2021)** — Chest 前瞻肺纤维化队列用链式方程多重插补 MICE 处理协变量缺失  
  *Tobacco Smoking and Risk for Pulmonary Fibrosis: A Prospective Cohort Study From the UK Biobank.* (DOI: `10.1016/j.chest.2021.04.035` | PMID: `33905677`)
- **JAMA network open (2020)** — JAMA Netw Open 外周动脉疾病队列用 MICE 预测均值匹配 (PMM) 插补缺失评分  
  *Association of Perceived Stress Levels With Long-term Mortality in Patients With Peripheral Artery Disease.* (DOI: `10.1001/jamanetworkopen.2020.8741` | PMID: `32573710` | PMCID: `PMC7312389`)
- **Pharmacoepidemiology and drug safety (2019)** — 老龄疫苗真实世界队列在匹配协变量平衡核查后应用 MICE 控制缺失混杂  
  *Zostavax vaccine effectiveness among US elderly using real-world evidence: Addressing unmeasured confounders by using multiple imputation after linking beneficiary surveys with Medicare claims.* (DOI: `10.1002/pds.4801` | PMID: `31168897`)

---

## M9-05 · 敏感性分析设计 — 系统敏感性与多元宇宙分析

- **English Name**: Systematic Sensitivity & Multiverse Design  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Sensitivity analysis, Multiverse analysis, Specification curve, 敏感性分析, 稳健性分析, 系统敏感性分析

**一句话定位**: 围绕每一项核心假设逐一构建对应替代分析并同图列示，检验结论对设计抉择的稳健性。
**新手小情景 (Beginner Scenario)**: 【情景】你的主分析选定了“1 年洗脱期 + PSM + Cox + 多重插补”，但几乎每一步都存在合理的替代方案，你担心审稿人挑刺说“换种做法结果就不显著了”。【为什么用】零散做一两项无关痛痒的重复检查显不出严谨，而只挑自己好看的结果展示又容易被怀疑在挑数据（p-hacking）。【有啥用】系统敏感性与多元宇宙分析围绕每条关键假设设计对应的替代方案（如拉长洗脱期、剔前 1 年事件、换 IPTW、改竞争风险），并排画成森林图，证明换哪条路结论都稳如磐石。

**何时使用 (When to Use)**
- 研究含多项主观窗设定(清洗期/Lag/删失规则/口径)
- 防范“事后挑最显著模型汇报”的质疑，增强透明可信度
- 以森林图或规格曲线汇总 6-12 项各司其职的敏感性检验

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 机械多调几个模型 | 机械增减协变量不针对核心偏倚；系统敏感性每项对应一个具体担忧 |
| 单一 E-value 检验 | E-value 只测未测混杂，系统敏感性覆盖定义、缺失、删失、竞争风险全链路 |

**失效红线 (Failure Red Lines)**
- 敏感性分析与主分析犯同样的错误(如同样忽略永生时间)
- 十几个敏感性分析毫无逻辑堆砌却不解释每一项检验的特定偏倚
- 敏感性结论与主模型大相径庭却强行略过不讨论

**顶刊创新组合**: 规范曲线分析 (Specification Curve) 枚举合理分析组合检视效应震荡 · 主分析 + 多假设定向敏感性森林图一图汇总稳健性

**检索分面**: outcome=`binary, time_to_event, continuous` | exposure=`binary_treatment, continuous_nonlinear` | pain_point=`confounding_selection, unmeasured_confounding, database_sampling_bias`
**适配数据库**: UKB, HRS, CHARLS, EHR, Claims, Multi-Cohort

**数据前提**
- 事前列出每个核心假设对应的合理替代规格 (暴露窗/混杂集/缺失法/模型族)
- 确保每一条替代分析在流行病学上均合理，而非堆砌无意义组合

**核心工具包**: R: `survival, dplyr` | Stata: `stcox`

**R 最小可运行骨架**
```r
library(survival); library(dplyr)
set.seed(905); n <- 350
dat <- data.frame(time = rexp(n, 0.1), status = rbinom(n, 1, 0.6),
                  x = rbinom(n, 1, 0.45), age = rnorm(n, 62, 8), bmi = rnorm(n, 25, 3))
specs <- list(
  base = coxph(Surv(time, status) ~ x + age, data = dat),
  full = coxph(Surv(time, status) ~ x + age + bmi, data = dat),
  lag1 = coxph(Surv(time, status) ~ x + age + bmi, data = filter(dat, time > 1))
)
hrs <- sapply(specs, function(f) round(exp(coef(f)['x']), 3))
cat('Specification HRs:', paste(names(hrs), hrs, sep = '=', collapse = ' | '), '\n')
```

**Stata 代码骨架**
```stata
stset time, failure(status==1)
stcox i.x age
stcox i.x age bmi
stcox i.x age bmi if time > 1
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 每项敏感性分析必须明确对应一条主分析假设 (如延迟期针对反向因果、竞争风险针对死亡)
- [ ] 做规范曲线/多元宇宙分析时公布全部分支效应分布与中位数，绝不事后挑选显著分支
- [ ] 用统一森林图或震荡图呈现主分析与全部敏感性分析的点估计及 95%CI 以便直观比对

**顶刊范例 (Verified Exemplars)**
- **Nature (2026)** — Nature 跨国健康研究跑 768 套替代规范曲线证实约 95% 模型结论一致稳健  
  *No meta-analytical effect of economic inequality on well-being or mental health.* (DOI: `10.1038/s41586-025-09797-z` | PMID: `41299182`)
- **BMJ medicine (2022)** — BMJ Medicine 汇总个体数据跑 16,000+ 次多元宇宙分析量化效应震荡幅度  
  *Vibration of effect in more than 16 000 pooled analyses of individual participant data from 12 randomised controlled trials comparing canagliflozin and placebo for type 2 diabetes mellitus: multiverse analysis.* (DOI: `10.1136/bmjmed-2022-000154` | PMID: `36936564` | PMCID: `PMC9978683`)
- **Nature communications (2025)** — Nat Commun TEDDY 纵向队列用规范曲线揭示分析规格选择对结论的巨大影响  
  *Specification curve analysis of the TEDDY study reveals large variation in microbiome-based T1D predictive performance.* (DOI: `10.1038/s41467-025-64497-6` | PMID: `41152258` | PMCID: `PMC12569274`)

---

## M9-06 · 抽样权重与聚类方差 — 复杂抽样权重与聚类稳健方差

- **English Name**: Complex Survey Weights & Cluster-Robust SE  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Complex survey design, NHANES sampling weights, Cluster robust SE, 复杂抽样加权

**一句话定位**: 在多阶段分层整群抽样调查或中心聚类队列中正确引入权重、PSU 与分层估计代表性总体。
**新手小情景 (Beginner Scenario)**: 【情景】你用美国 NHANES 或中国 CHARLS 这类全国抽样调查数据研究饮食与死亡，数据为了保证少数群体够数，刻意对部分人群做了过抽样，且按县/社区整群抽样。【为什么用】把这类数据当成普通简单随机样本直接跑回归，算出来的患病率和效应量代表不了全国人口，而且忽略社区整群相关会让置信区间过窄、大量出假阳性。【有啥用】在模型中正确声明抽样权重（WT）、分层（Strata）和初级抽样单元（PSU）并采用聚类稳健方差，才能得出真正能外推到全国总体的无偏估计和诚实标准误。

**何时使用 (When to Use)**
- 使用NHANES、CHARLS、HRS、ELSA等复杂抽样库
- 估计全国代表性患病率及加权人群归因风险
- 多中心/家庭内多成员聚类导致观测不独立

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 非加权样本回归 | 未加权回归在 NHANES 过采样老年/少数族裔下不能代表全美总体均值与方差 |
| 常规渐近标准误 | 忽视 PSU 整群设计效应 (DEFF) 会系统低估标准误造成假阳性 |

**失效红线 (Failure Red Lines)**
- 做NHANES分析却漏加WTMEC2YR/WTINT2YR及SDMVPSU/SDMVSTRA
- 加权亚组分析用subset()直接删行破坏抽样设计方差结构
- 多周期合并NHANES未按官方规则除以周期数调整权重

**顶刊创新组合**: 复杂抽样设计对象 (Weight + Strata + PSU) + 泰勒线性化稳健方差 · 子群分析用 subset(svydesign) 保留全样本自由度与方差结构

**检索分面**: outcome=`binary, continuous, time_to_event` | exposure=`binary_treatment, continuous_nonlinear, mixture_compositional` | pain_point=`database_sampling_bias, effect_scale_interpretation`
**适配数据库**: NHANES, HRS, CHARLS, SHARE, ELSA

**数据前提**
- 准确匹配对应周期的抽样权重变量 (如 NHANES MEC 权重跨周期需除以周期数)
- 同步提供分层变量 (SDMVSTRA) 与初级抽样单元 (SDMVPSU) 并处理单 PSU 层

**核心工具包**: R: `survey, survival` | Stata: `svyset, svy`

**R 最小可运行骨架**
```r
library(survey); library(survival)
set.seed(906); n <- 300
dat <- data.frame(id = 1:n, strata = rep(1:10, each = 30), psu = rep(1:30, each = 10),
                  wt = runif(n, 500, 3000), x = rbinom(n, 1, 0.4), age = rnorm(n, 55, 10),
                  time = rexp(n, 0.08), status = rbinom(n, 1, 0.35))
options(survey.lonely.psu = 'adjust')
des <- svydesign(id = ~psu, strata = ~strata, weights = ~wt, nest = TRUE, data = dat)
fit <- svycoxph(Surv(time, status) ~ x + age, design = des)
cat(sprintf('Survey-weighted HR=%.2f\n', exp(coef(fit)['x'])))
```

**Stata 代码骨架**
```stata
svyset sdmvpsu [pweight=wtmec_adj], strata(sdmvstra) singleunit(centered)
stset permth_int [pweight=wtmec_adj], failure(mortstat==1)
svy, subpop(if age >= 20): stcox i.x age
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 多周期合并抽样调查 (如 NHANES) 必须写明权重缩放公式及所选具体权重名 (MEC/饮食/空腹)
- [ ] 做人群子集分析时必须用 subset(design) 或 Stata subpop()，严禁先删样本再建抽样对象
- [ ] 同时报告未加权样本数 n 与加权推算总体构成比/发病率

**顶刊范例 (Verified Exemplars)**
- **BMJ (Clinical research ed.) (2021)** — BMJ 联合美国 NHANES 复杂抽样加权与 UK Biobank 评估生活方式与死亡风险  
  *Associations of healthy lifestyle and socioeconomic status with mortality and incident cardiovascular disease: two prospective cohort studies.* (DOI: `10.1136/bmj.n604` | PMID: `33853828` | PMCID: `PMC8044922`)
- **JAMA network open (2024)** — JAMA Netw Open 用 NHANES 全国代表性加权队列评估身体圆度指数与全因死亡  
  *Body Roundness Index and All-Cause Mortality Among US Adults.* (DOI: `10.1001/jamanetworkopen.2024.15051` | PMID: `38837158` | PMCID: `PMC11154161`)
- **JAMA cardiology (2023)** — JAMA Cardiol 用 NHANES 多周期抽样加权数据估全美心肾代谢综合征患病率  
  *Prevalence and Overlap of Cardiac, Renal, and Metabolic Conditions in US Adults, 1999-2020.* (DOI: `10.1001/jamacardio.2023.3241` | PMID: `37755728` | PMCID: `PMC10535010`)

---

## M9-07 · 多重比较校正 FDR — 多重比较校正 (BH-FDR / Bonferroni / Holm)

- **English Name**: Multiple Testing Correction (FDR / Bonferroni / Holm)  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: False discovery rate, Benjamini-Hochberg, Bonferroni correction, Holm-Bonferroni, FDR, 多重检验校正

**一句话定位**: 在多结局、多暴露、亚组或 PheWAS 筛选中控制假阳性膨胀，区分 FWER 与 FDR 口径。
**新手小情景 (Beginner Scenario)**: 【情景】你用 UK Biobank 一次性把一个标志物和 400 种疾病结局（或 50 个代谢物）全跑了 Cox 回归，挑出 25 个 p<0.05 的“显著结果”。【为什么用】哪怕该标志物完全没作用，单次 5% 假阳性率乘以 400 次检验，靠运气也能撞出 20 个假阳性，审稿人一眼就会批你“捞数据”。【有啥用】少数确证性主结局/多组比较用 Bonferroni 或效能更高的 Holm 严控“哪怕错一个”的概率（FWER）；上百项探索筛选用 BH-FDR 把阳性名单里的假货比例压在 5% 内，保住效能。

**何时使用 (When to Use)**
- PheWAS、代谢组/蛋白组等上百项探索性高通量筛选(BH-FDR)
- 确证性多主要终点或少量多组两两比较(Holm/Bonferroni)
- 大批量亚组交互或多结局探索需向审稿人展示校正后稳健性

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| Benjamini-Hochberg (FDR) | 控制所有阳性发现中假阳性的期望比例，适合几十到上万次探索性筛选，检验效能高 |
| Holm / Bonferroni (FWER) | 严控族系内至少犯一次I类错误的概率；Holm 严格优于 Bonferroni 且不增加额外假设 |

**失效红线 (Failure Red Lines)**
- 仅对挑出来放主表的10个结局做校正却隐瞒后台实际跑过的上百次检验
- 把本应严控FWER的少数确证性主要终点用宽松FDR敷衍放行
- 检验项高度负相关或复杂依赖时未核查BH前提(应考虑BY或置换检验)

**顶刊创新组合**: 探索筛查同时报告 BH-FDR (q<0.05) 与更严苛的 Bonferroni (α/m) 分层可信度 · 主表同时列原始 P 值、校正后 q/P_adj 值及效应量 95% CI 避免唯 P 论

**检索分面**: outcome=`binary, continuous, time_to_event` | exposure=`continuous_nonlinear, categorical_ordinal, genetic_instrument` | pain_point=`effect_scale_interpretation, cross_cohort_pooling`
**适配数据库**: UKB, NHANES, EHR, Registry, Multi-Cohort

**数据前提**
- 预先定义清晰的检验族系（family of hypotheses）及总检验次数 m，杜绝事后缩小分母
- 保留全部原始未截断精确 P 值向量，而非仅保留 p<0.05 的子集

**核心工具包**: R: `stats` | Stata: `qqvalue, multproc`

**R 最小可运行骨架**
```r
set.seed(907); m <- 200; n_true <- 20
# 20 true signals + 180 null hypotheses
z <- c(rnorm(n_true, mean = 3.2, sd = 1), rnorm(m - n_true, mean = 0, sd = 1))
p_raw <- 2 * pnorm(-abs(z))
p_bh <- p.adjust(p_raw, method = 'BH')
p_holm <- p.adjust(p_raw, method = 'holm')
p_bonf <- p.adjust(p_raw, method = 'bonferroni')
is_null <- c(rep(FALSE, n_true), rep(TRUE, m - n_true))
cat(sprintf('Raw<0.05: %d (FP=%d) | BH<0.05: %d (FP=%d) | Holm<0.05: %d (FP=%d) | Bonf<0.05: %d (FP=%d)\n',
            sum(p_raw < 0.05), sum(p_raw < 0.05 & is_null),
            sum(p_bh < 0.05), sum(p_bh < 0.05 & is_null),
            sum(p_holm < 0.05), sum(p_holm < 0.05 & is_null),
            sum(p_bonf < 0.05), sum(p_bonf < 0.05 & is_null)))
```

**Stata 代码骨架**
```stata
* Compute Benjamini-Hochberg FDR q-values and Holm/Bonferroni adjusted p-values
* ssc install qqvalue
qqvalue p_raw, method(simes) qvalue(q_bh)
qqvalue p_raw, method(holm) qvalue(p_holm)
qqvalue p_raw, method(bonferroni) qvalue(p_bonf)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 明确交代检验族系范围与总检验数 m，确认所有预设分析均纳入校正分母
- [ ] 说明选用 FDR (BH/BY) 还是 FWER (Holm/Bonferroni) 的研究阶段依据（探索 vs 确证）
- [ ] 结果表同时呈现原始 P 值、校正后 q/P 值以及临床效应量与置信区间

**顶刊范例 (Verified Exemplars)**
- **Nature communications (2023)** — UKB 425种疾病PheWAS同步汇报BH-FDR(q<0.05, 73种)与更严苛Bonferroni(26种)分级证据  
  *Diurnal rhythms of wrist temperature are associated with future disease risk in the UK Biobank.* (DOI: `10.1038/s41467-023-40977-5` | PMID: `37620332` | PMCID: `PMC10449859`)
- **Nature human behaviour (2024)** — UKB 56种疾病与26项MR联审经Benjamini-Hochberg多重校正剔除孤独感与多数慢病的假阳性因果  
  *Observational and genetic evidence disagree on the association between loneliness and risk of multiple diseases.* (DOI: `10.1038/s41562-024-01970-0` | PMID: `39284978` | PMCID: `PMC11576506`)
- **Ophthalmology (2024)** — 8国80中心RCT分层比较连续变量采用Bonferroni、分类变量采用Holm-Bonferroni校正  
  *Ophthalmic and Systemic Factors of Acute Nonarteritic Anterior Ischemic Optic Neuropathy in the Quark207 Treatment Trial.* (DOI: `10.1016/j.ophtha.2024.01.011` | PMID: `38211825`)

---
