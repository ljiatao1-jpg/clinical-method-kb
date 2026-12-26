# M3 · 混杂控制与因果估计 (Confounding Control & Causal Estimation)

> **Track**: Main Track | **卡片数**: 6（已填充核心卡 6 / 待补范例 0）
> **定位说明**: 通过匹配、加权与双重稳健估计在观察性队列中逼近随机试验因果效应。

---

## M3-01 · 倾向评分匹配 PSM — 倾向评分匹配 (PSM)

- **English Name**: Propensity Score Matching (PSM)  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: Propensity score matching, Nearest neighbor matching, Caliper matching

**一句话定位**: 按治疗倾向评分在组间配对均衡基线混杂，需报告匹配前后 SMD 与丢弃样本比例。
**新手小情景 (Beginner Scenario)**: 【情景】你在 TriNetX 医院数据库里对比两种降糖药 GLP-1RA 和 DPP-4i，但医生更爱给肥胖、年轻患者开 GLP-1RA，给高龄瘦弱者开 DPP-4i。【为什么用】两组人起跑线差太远，直接比较心梗率，你根本分不清是药更厉害，还是吃 GLP-1RA 的人本来就更年轻。【有啥用】倾向评分匹配（PSM）把年龄、BMI、合并症等几十个特征压缩成“开该药的概率”，像找双胞胎一样 1:1 配对，配出基线均衡（SMD<0.1）的可比队列再比疗效。

**何时使用 (When to Use)**
- 观察性研究估计处理组平均效应 ATT
- 暴露组样本显著少于对照池且重叠加权不必需
- 审稿或临床读者期望看到基线均衡的配对队列

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 逆概率加权 IPTW | PSM 会丢弃未匹配样本估计 ATT，IPTW 保留全样本估计 ATE |
| 重叠加权 ATO | PS 分布重叠较差时 PSM 大量丢样，ATO 保留全部个体且方差最小 |
| 多变量回归调整 | PSM 在结局建模前独立完成均衡诊断，避免模型外推 |

**失效红线 (Failure Red Lines)**
- 匹配后仅报p值检验均衡而非标准化均数差SMD(<0.1)
- 把治疗后变量或中介变量塞入倾向评分模型
- 大量暴露组因卡钳过窄被丢弃却仍外推总体效应

**顶刊创新组合**: PSM (logit-PS 0.2 SD 卡钳) + 匹配集聚类稳健 SE · PSM 主分析 + IPTW/ATO 敏感性交叉验证

**检索分面**: outcome=`binary, continuous, time_to_event` | exposure=`binary_treatment` | pain_point=`confounding_selection`
**适配数据库**: TriNetX, EHR, Claims, MIMIC, UKB, Medicare

**数据前提**
- 全部混杂因素须在 T0 / 治疗决策前测量，满足条件可交换性与正值性
- 匹配后结果模型需考虑配对相关性（聚类稳健方差或按匹配层分层）

**核心工具包**: R: `MatchIt, cobalt, survival` | Stata: `teffects psmatch, psmatch2`

**R 最小可运行骨架**
```r
library(MatchIt)
library(cobalt)
library(survival)
set.seed(42)
n <- 400
age <- rnorm(n, 62, 10); bmi <- rnorm(n, 26, 4)
trt <- rbinom(n, 1, plogis(-0.8 + 0.04 * (age - 62) + 0.1 * (bmi - 26)))
time <- pmin(rexp(n, exp(-3 - 0.3 * trt + 0.03 * (age - 62))), 8)
event <- as.integer(time < 8)
df <- data.frame(trt = trt, age = age, bmi = bmi, time = time, event = event)
m_out <- matchit(trt ~ age + bmi, data = df, method = "nearest", caliper = 0.2)
print(bal.tab(m_out, un = TRUE))
m_df <- match.data(m_out)
fit <- coxph(Surv(time, event) ~ trt, data = m_df, weights = weights, cluster = subclass)
summary(fit)
```

**Stata 代码骨架**
```stata
psmatch2 trt age bmi, outcome(event) logit caliper(0.05) noreplacement
pstest age bmi, both
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 明确写出匹配算法（如 1:1 无放回最近邻）、卡钳尺度（如 0.2×SD of logit PS）及未匹配剔除比例
- [ ] 使用 Love plot 或表格展示匹配前后所有协变量的标准化均数差 (SMD < 0.10)
- [ ] 说明结果模型对配对聚集性的方差校正方式（cluster SE 或分层 Cox）

**顶刊范例 (Verified Exemplars)**
- **Multivariate behavioral research (2011)** — 权威综述比较 PSM、IPTW 与分层适用场景，确立 0.2 SD 卡钳与 SMD 诊断标准。  
  *An Introduction to Propensity Score Methods for Reducing the Effects of Confounding in Observational Studies* (DOI: `10.1080/00273171.2011.568786` | PMID: `21818162` | PMCID: `PMC3144483`)
- **Statistical science : a review journal of the Institute of Mathematical Statistics (2010)** — 系统梳理倾向评分匹配流程、平衡检验及与参数回归结合的最佳实践。  
  *Matching methods for causal inference: A review and a look forward* (DOI: `10.1214/09-sts313` | PMID: `20871802` | PMCID: `PMC2943670`)
- **Cancer immunology, immunotherapy : CII (2026)** — 免疫治疗真实世界队列执行 1:1 logit-PS 卡钳匹配并报告 T0 与 SMD 均衡。  
  *GLP-1 receptor agonists at immune checkpoint inhibitor initiation with immune-related and supportive-care outcomes in patients with cancer and overweight or obesity without diabetes: a target trial emulation* (DOI: `10.1007/s00262-026-04488-8` | PMID: `42400648` | PMCID: `PMC13612769`)

---

## M3-02 · 逆概率加权 IPTW — 逆概率治疗加权 (IPTW)

- **English Name**: Inverse Probability of Treatment Weighting  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: IPTW, Stabilized IPTW, ATE weighting, 逆概率加权

**一句话定位**: 用处理倾向倒数构造伪总体均衡全部协变量，需用稳定权重及截尾防范极端权重。
**新手小情景 (Beginner Scenario)**: 【情景】你对比两种口服抗凝药预防房颤卒中，样本量不算特别大，如果做 1:1 倾向评分匹配会因为配不上而丢掉近四成患者，导致检验效能大跌。【为什么用】PSM 会扔掉未匹配样本，不仅浪费辛苦收集的病例，还可能让剩下的样本不再代表原始总体人群。【有啥用】逆概率加权（IPTW）一个病人都不丢，而是给“罕见选择”的患者赋更高权重、构造一个两组基线分布拉平的伪总体，用稳定权重和截尾控住极端值后估计总体因果效应。

**何时使用 (When to Use)**
- 保留全队列样本以估计整体平均处理效应 ATE
- 两组基线特征有差异但倾向评分总体重叠良好
- 需要结合边际 Cox 模型估算边际生存曲线与 HR

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 倾向评分匹配 PSM | IPTW 保留全部个体估计 ATE，PSM 丢弃未配对样本估 ATT |
| 重叠加权 ATO | 存在极端 PS (<0.05 或 >0.95) 时 IPTW 方差爆炸，ATO 自动降权极端值 |
| AIPW / TMLE | IPTW 仅依赖 PS 模型正确，AIPW/TMLE 具有双重稳健性 |

**失效红线 (Failure Red Lines)**
- 未检查极端权重与最大权重值导致少数个体主导估计
- 直接使用伪样本原始SE而未用稳健三明治或Bootstrap方差
- 违反Positivity强行加权却不截尾或不做ATO对比

**顶刊创新组合**: Stabilized IPTW (1%/99% 截尾) + Doubly Robust 结果调整 · IPTW + 阴性对照结局 + E-value 敏感性组合

**检索分面**: outcome=`binary, continuous, time_to_event, competing_risk` | exposure=`binary_treatment, categorical_ordinal` | pain_point=`confounding_selection`
**适配数据库**: UKB, EHR, Claims, TriNetX, Medicare, CPRD

**数据前提**
- 满足正值性假设 (0 < P(A=1|L) < 1)，无明确治疗禁忌导致零概率
- 采用稳定权重 (stabilized weights) 并使用稳健方差估计置信区间

**核心工具包**: R: `WeightIt, cobalt, survival` | Stata: `teffects ipw`

**R 最小可运行骨架**
```r
library(WeightIt)
library(cobalt)
library(survival)
set.seed(42)
n <- 400
age <- rnorm(n, 60, 9); sbp <- rnorm(n, 130, 15)
trt <- rbinom(n, 1, plogis(-0.5 + 0.03 * (age - 60) + 0.02 * (sbp - 130)))
time <- pmin(rexp(n, exp(-3.2 - 0.35 * trt + 0.02 * (age - 60))), 8)
event <- as.integer(time < 8)
df <- data.frame(id = seq_len(n), trt = trt, age = age, sbp = sbp, time = time, event = event)
w_out <- weightit(trt ~ age + sbp, data = df, method = "ps", estimand = "ATE", stabilize = TRUE)
print(bal.tab(w_out, un = TRUE))
fit <- coxph(Surv(time, event) ~ trt, data = df, weights = w_out$weights, robust = TRUE)
summary(fit)
```

**Stata 代码骨架**
```stata
teffects ipw (y) (trt age sbp), ate
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 报告是否采用稳定权重 (stabilized weights)、截尾阈值及最大/最小权重与有效样本量 (ESS)
- [ ] 展示加权前后所有基线协变量的 SMD (<0.10)
- [ ] 在权重回归中采用稳健三明治标准误 (robust=TRUE) 或 Bootstrap

**顶刊范例 (Verified Exemplars)**
- **American journal of epidemiology (2008)** — Cole & Hernán 经典教程系统阐述稳定权重构造与正值性截尾权衡。  
  *Constructing inverse probability weights for marginal structural models* (DOI: `10.1093/aje/kwn164` | PMID: `18682488` | PMCID: `PMC2732954`)
- **Statistics in medicine (2015)** — Austin & Stuart 提出 IPTW 在平衡诊断、方差估计与极端权重截尾的规范标准。  
  *Moving towards best practice when using inverse probability of treatment weighting (IPTW) using the propensity score to estimate causal treatment effects in observational studies* (DOI: `10.1002/sim.6607` | PMID: `26238958` | PMCID: `PMC4626409`)
- **JAMA neurology (2025)** — JAMA Neurology 在 OneFlorida+ EHR 目标试验模拟中应用 IPTW Cox 评估降糖药痴呆风险。  
  *GLP-1RA and SGLT2i Medications for Type 2 Diabetes and Alzheimer Disease and Related Dementias* (DOI: `10.1001/jamaneurol.2025.0353` | PMID: `40193118` | PMCID: `PMC11976648`)
- **PLoS medicine (2026)** — PLOS Medicine 全国卒中登记研究联用稳定 IPTW、E-value 与 PSM/Fine-Gray 敏感性分析。  
  *Comparative effectiveness of amlodipine versus nifedipine prescribed at discharge in patients with ischemic stroke or transient ischemic attack: A nationwide 5-year follow-up registry study* (DOI: `10.1371/journal.pmed.1005277` | PMID: `42862855` | PMCID: `PMC13671639`)

---

## M3-03 · 重叠加权 ATO — 倾向评分重叠加权 (ATO)

- **English Name**: Overlap Weighting (ATO)  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: Overlap weighting, PSOW, 临床均势人群加权

**一句话定位**: 赋予每个个体另一组倾向概率作权重，聚焦临床均势重叠人群且达到协变量精确均衡。
**新手小情景 (Beginner Scenario)**: 【情景】你比较两类降糖药，发现极端肥胖者 98% 用 A 药、极瘦高龄者 98% 用 B 药，导致普通 IPTW 算出几十倍的超级大权重，结果方差爆炸、极不稳定。【为什么用】当两类患者在极端特征上几乎没有重叠时，强行外推到全体人群在临床上没意义，而且少数极端权重个体会左右整篇论文结论。【有啥用】重叠加权（ATO）自动把焦点收拢到“临床上医生确实两药都有可能开”的均势重叠人群，天然没有极端权重，且在数学上能把纳入协变量的均值压到完全相等。

**何时使用 (When to Use)**
- 两组倾向评分分布尾部极端(IPTW 权重极大)
- 临床聚焦于均可接受两种治疗的临床均势人群
- 需在逻辑回归PS下自动实现精确协变量均值平衡

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| IPTW (ATE) | IPTW 极端 PS 权重可趋无穷，ATO 权重天然有界 [0,1] 且方差最小 |
| PSM 卡钳匹配 | PSM 会直接丢弃样本，ATO 保留全部个体并平滑降权极端者 |
| 截尾 IPTW | 截尾选阈值主观性强且改变目标人群，ATO 定义明确的均势目标总体 |

**失效红线 (Failure Red Lines)**
- 把ATO结果不加说明地外推为全人群ATE效应
- 对两组极端分界点人群完全无重叠却仍误用加权
- 忽略使用稳健方差或Bootstrap估计加权SE

**顶刊创新组合**: Overlap Weighting (ATO) + Fine-Gray 竞争风险模型 · ATO 主分析 + IPTW/PSM 跨目标总体敏感性比较

**检索分面**: outcome=`binary, continuous, time_to_event, competing_risk` | exposure=`binary_treatment` | pain_point=`confounding_selection`
**适配数据库**: EHR, TriNetX, Medicare, Claims, Registry

**数据前提**
- 存在明确的临床均势重叠区域（临床上均可能接受任一干预）
- 论文需明确阐明目标估计量为 ATO（临床均势人群平均效应）而非全人群 ATE

**核心工具包**: R: `WeightIt, cobalt, survival` | Stata: `logit, stcox`

**R 最小可运行骨架**
```r
library(WeightIt)
library(cobalt)
library(survival)
set.seed(42)
n <- 400
age <- rnorm(n, 70, 10); severity <- rnorm(n, 0, 1)
trt <- rbinom(n, 1, plogis(-0.4 + 0.08 * (age - 70) + 1.1 * severity))
time <- pmin(rexp(n, exp(-3 - 0.3 * trt + 0.4 * severity)), 6)
event <- as.integer(time < 6)
df <- data.frame(trt = trt, age = age, severity = severity, time = time, event = event)
w_ato <- weightit(trt ~ age + severity, data = df, method = "ps", estimand = "ATO")
print(bal.tab(w_ato, un = TRUE))
fit <- coxph(Surv(time, event) ~ trt, data = df, weights = w_ato$weights, robust = TRUE)
summary(fit)
```

**Stata 代码骨架**
```stata
logit trt age severity
predict ps, pr
gen ow = cond(trt==1, 1-ps, ps)
stset time, failure(event==1)
stcox i.trt [pw=ow], vce(robust)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 明确解释目标总体为临床均势重叠人群 (ATO) 而非 ATE
- [ ] 展示使用逻辑回归 PS 时 ATO 加权后全部协变量精确均衡 (SMD ≈ 0)
- [ ] 报告重叠权重与传统 IPTW/PSM 的对比以展示对极端倾向评分的稳健性

**顶刊范例 (Verified Exemplars)**
- **JAMA (2020)** — JAMA 临床统计学指南权威阐释重叠加权如何模拟临床均势随机试验属性。  
  *Overlap Weighting: A Propensity Score Method That Mimics Attributes of a Randomized Clinical Trial* (DOI: `10.1001/jama.2020.7819` | PMID: `32369102`)
- **International journal of epidemiology (2026)** — 2026 IJE 方法学综述系统梳理重叠加权的理论演进、适用条件与报告规范。  
  *What is overlap weighting, how has it evolved, and when to use it for causal inference?* (DOI: `10.1093/ije/dyag249` | PMID: `42981494`)
- **Diabetes care (2026)** — Diabetes Care 血透患者目标试验模拟应用倾向评分重叠加权比较 GLP-1RA 疗效。  
  *Target Trial of Semaglutide Versus Dulaglutide or Liraglutide in Patients Receiving Hemodialysis* (DOI: `10.2337/dc26-2069` | PMID: `42937520`)
- **The lancet. Healthy longevity (2025)** — Lancet Healthy Longevity 老年数据库研究应用重叠加权控制极端用药适应证偏倚。  
  *Safety outcomes of trazodone versus antipsychotics for delirium after hospital admission in adults aged 65 years and older: a nationwide cohort study using a target trial emulation framework* (DOI: `10.1016/j.lanhl.2025.100804` | PMID: `41448219` | PMCID: `PMC12776590`)

---

## M3-04 · 目标最大似然 TMLE — 目标最大似然估计 (TMLE)

- **English Name**: Targeted Maximum Likelihood Estimation (TMLE)  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: TMLE, 目标最大似然估计, Cross-fit TMLE, SuperLearner TMLE

**一句话定位**: 结合机器学习 SuperLearner 与定向更新步骤的双重稳健半参数因果估计量。
**新手小情景 (Beginner Scenario)**: 【情景】你在大型电子病历库评估强化降压对心梗的因果效应，混杂变量有上百个且存在复杂非线性关系，你很担心自己手写的传统回归公式漏掉了交互项。【为什么用】普通 IPTW 或普通回归一旦模型公式设错（比如漏了非线性），因果估计就会有偏；纯机器学习直接预测又没法给出靠谱的 P 值和置信区间。【有啥用】目标最大似然估计（TMLE）先用多种机器学习算法分别拟合用药倾向和结局，再做一步定向校正，只要倾向或结局模型有一边设对就能无偏估计，还自带有效置信区间。

**何时使用 (When to Use)**
- 高维非线性混杂关系难用单一参数回归正确设定
- 需要同时具备倾向与结局模型双重稳健性的因果效应
- 同时估算边际风险差 RD、RR 或 OR 及其渐近有效 CI

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 传统 IPTW | IPTW 仅依赖单一 PS 模型；TMLE 兼具双重稳健性与更低渐近方差 |
| 参数 AIPW | TMLE 通过替代更新步保证概率预测落在 [0,1] 边界内，有限样本更稳 |
| 标准多变量回归 | TMLE 解耦预测机器学习与目标因果参数推断，支持交叉拟合 |

**失效红线 (Failure Red Lines)**
- 只用单一简单线性模型跑TMLE失去抗模型误设优势
- 用复杂机器学习却未做交叉拟合(cross-fitting)导致过拟合偏倚
- 严重违背Positivity出现极端概率却不截断g-bound

**顶刊创新组合**: Cross-fit TMLE + SuperLearner 集成学习 · TMLE + 目标试验模拟 (TTE) 控制适应证混杂

**检索分面**: outcome=`binary, continuous, time_to_event` | exposure=`binary_treatment` | pain_point=`confounding_selection, effect_scale_interpretation`
**适配数据库**: MIMIC, EHR, UKB, Claims, Multi-Cohort

**数据前提**
- 样本量足以支撑 SuperLearner 多折交叉验证及可选样本分割交叉拟合
- 明确设置倾向评分截断边界 (gbound) 并汇报受影响个体比例

**核心工具包**: R: `tmle, SuperLearner` | Stata: `eltmle`

**R 最小可运行骨架**
```r
library(tmle)
library(SuperLearner)
set.seed(42)
n <- 300
W <- data.frame(age = rnorm(n, 60, 10), sbp = rnorm(n, 130, 15))
A <- rbinom(n, 1, plogis(-0.4 + 0.03 * (W$age - 60) + 0.01 * (W$sbp - 130)))
Y <- rbinom(n, 1, plogis(-1.2 - 0.5 * A + 0.03 * (W$age - 60) + 0.001 * (W$sbp - 130)^2))
fit <- tmle(Y = Y, A = A, W = W,
            Q.SL.library = c("SL.glm", "SL.step"),
            g.SL.library = c("SL.glm", "SL.mean"),
            gbound = 0.025)
summary(fit)
```

**Stata 代码骨架**
```stata
eltmle y a age sbp, tmle
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 准确使用中文术语“目标最大似然估计”并列出目标因果估计量 (ATE RD/RR/OR)
- [ ] 明确汇报 SuperLearner 候选算法库、交叉验证折数及是否采用交叉拟合 (cross-fitting)
- [ ] 报告倾向评分截断边界 (如 [0.025, 0.975]) 与有效影响函数 (EIF) 置信区间

**顶刊范例 (Verified Exemplars)**
- **American journal of epidemiology (2017)** — AJE 经典综述全面比较 TMLE 与传统回归及 IPTW 的双重稳健性与临床适用边界。  
  *Targeted Maximum Likelihood Estimation for Causal Inference in Observational Studies* (DOI: `10.1093/aje/kww165` | PMID: `27941068`)
- **Statistics in medicine (2018)** — Statistics in Medicine 手把手教程详解二分类治疗目标最大似然估计实现与 SuperLearner 配置。  
  *Targeted maximum likelihood estimation for a binary treatment: A tutorial* (DOI: `10.1002/sim.7628` | PMID: `29687470` | PMCID: `PMC6032875`)
- **American journal of epidemiology (2025)** — 2025 AJE 实证阐明交叉拟合 TMLE (double cross-fit TMLE) 消除机器学习过拟合低覆盖问题。  
  *Towards robust causal inference in epidemiologic research: employing double cross-fit TMLE in right heart catheterization data* (DOI: `10.1093/aje/kwae447` | PMID: `39673761` | PMCID: `PMC12527275`)
- **Intensive care medicine (2025)** — Intensive Care Medicine 急性肺栓塞目标试验模拟将机器学习 TMLE 作为核心敏感性验证。  
  *Management of high-risk acute pulmonary embolism: an emulated target trial analysis* (DOI: `10.1007/s00134-025-07805-4` | PMID: `39998658` | PMCID: `PMC12018524`)

---

## M3-05 · 增广逆概率 AIPW — 增广逆概率加权 (AIPW)

- **English Name**: Augmented Inverse Probability Weighting  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: AIPW, Doubly robust estimator, 增广逆概率加权

**一句话定位**: 将倾向评分加权与结局回归模型结合的参数化双重稳健因果估计器。
**新手小情景 (Beginner Scenario)**: 【情景】你在 ICU 数据库评估早期使用某抗凝方案对 28 天死亡率的影响，既想用倾向评分加权消除基线不平，又想做结局回归提高估计精度。【为什么用】单靠 IPTW 对倾向模型误设敏感、方差大；单靠结局回归一旦结局公式写错就会偏，两者单打独斗都有短板。【有啥用】增广逆概率加权（AIPW）把倾向加权和结局回归合并成一把“双保险”估计器，只要两个模型里至少有一个设定正确就能得到一致无偏的因果效应，且精度高于纯 IPTW。

**何时使用 (When to Use)**
- 希望在倾向或结局模型任一正确时保持无偏
- 中大样本常规参数模型双重稳健估计
- 比完整 SuperLearner TMLE 计算更轻量

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 目标最大似然 TMLE | TMLE 为替代估计量保证预测落于可行域，AIPW 为直接估计方程可能越界 |
| 常规 IPTW | IPTW 仅用暴露模型，AIPW 利用结局残差增广降低方差 |

**失效红线 (Failure Red Lines)**
- 极端PS权重仍可造成AIPW估计剧烈波动
- 两个模型同时漏掉关键混杂仍会产生偏倚
- 未用稳健或Bootstrap方差估计CI

**顶刊创新组合**: AIPW + 交叉拟合 (Cross-Fitting) 降机器学习过拟合偏倚 · AIPW 联合伪观测值 (Pseudo-Observations) 估生存风险差 RD

**检索分面**: outcome=`binary, continuous, time_to_event` | exposure=`binary_treatment` | pain_point=`confounding_selection`
**适配数据库**: EHR, MIMIC, Claims, TriNetX, Registry, UKB

**数据前提**
- 同时构建合理暴露倾向模型与结局回归模型并检查正性假设重叠
- 需报告倾向得分分布截尾策略及双重稳健渐近或 Bootstrap 置信区间

**核心工具包**: R: `AIPW, SuperLearner` | Stata: `teffects aipw`

**R 最小可运行骨架**
```r
library(AIPW); library(SuperLearner)
set.seed(305); n <- 400
W <- data.frame(age = rnorm(n, 60, 10), sbp = rnorm(n, 135, 15))
A <- rbinom(n, 1, plogis(-0.5 + 0.03 * (W$age - 60)))
Y <- rbinom(n, 1, plogis(-1.2 - 0.5 * A + 0.02 * (W$sbp - 135)))
fit <- AIPW$new(Y = Y, A = A, W = W, Q.SL.library = c('SL.glm', 'SL.mean'),
                g.SL.library = c('SL.glm', 'SL.mean'), k_split = 5, verbose = FALSE)
fit$fit()$summary()
```

**Stata 代码骨架**
```stata
teffects aipw (y age sbp, logit) (trt age sbp, logit), ate
tebalance summarize
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 分别说明倾向模型 (g) 与结局模型 (Q) 的变量集、算法与交叉拟合折数
- [ ] 检查倾向得分极端值 (如截断至 [0.025, 0.975]) 以防 AIPW 权重方差爆炸
- [ ] 明确目标估计量 (ATE / ATT) 并同步报告绝对风险差 RD 与相对风险 RR

**顶刊范例 (Verified Exemplars)**
- **American journal of epidemiology (2026)** — AJE 糖尿病真实世界迁移分析用 AIPW+伪观测值估心血管风险差  
  *Real-world cardiovascular effects of liraglutide: transportability analysis of the LEADER trial.* (DOI: `10.1093/aje/kwag236` | PMID: `42768735`)
- **American journal of epidemiology (2026)** — AJE 方法学专论系统阐释基于加权/回归/校准的总体 AIPW 双重稳健配方  
  *A recipe for population-based doubly robust estimation via weighting, regression, calibration, and standardization.* (DOI: `10.1093/aje/kwag284` | PMID: `42986185`)
- **Intensive care medicine experimental (2026)** — 脓毒性休克 TTE 队列用 AIPW 双重稳健估计量评估激素对 ICU 死亡效应  
  *Lymphopenia and elevated NLR identify patients with septic shock who may benefit from corticosteroids: a target trial emulation study.* (DOI: `10.1186/s40635-026-00972-8` | PMID: `42809156` | PMCID: `PMC13624219`)

---

## M3-06 · 高维倾向评分 hdPS — 高维倾向评分 (hdPS)

- **English Name**: High-Dimensional Propensity Score  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: hdPS, Empirical covariate selection, 代理混杂筛选

**一句话定位**: 从理赔与 EHR 诊断/处方维度的上千个代码自动筛选代理混杂以控制残留适应证偏倚。
**新手小情景 (Beginner Scenario)**: 【情景】你在百万级医保理赔库做新药安全性研究，已经手工调整了 30 个常规混杂因素，但依然担心病历里隐藏的衰弱程度、就诊习惯等未测因素在捣乱。【为什么用】医保库里没有直接记录“患者虚不虚弱”，但患者过去一年开过助行器、查过十几次血、挂过十几个杂项诊断码，其实都在暗中暴露他的真实衰弱状态。【有啥用】高维倾向评分（hdPS）能自动从几千个诊断、手术和处方码里挑出与用药和结局最相关的上百个“代理混杂”放进倾向评分，把手工想不到的残留混杂再压低一层。

**何时使用 (When to Use)**
- 医保理赔或结构化 EHR 缺乏直接临床严重度指标
- 需从海量 ICD/ATC 编码中挖掘潜在代理混杂
- 补充人工预设混杂因素进行药物流行病学对比

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 人工预设 PSM/IPTW | 手工仅纳入有限预设变量，hdPS 从多维度自动排序选出数百个代理混杂 |
| LASSO 倾向评分 | hdPS 按 Bross 偏倚公式优先排序强混杂-结局相关代码，避开纯工具变量 |

**失效红线 (Failure Red Lines)**
- 误把纯预测暴露的工具变量(Z-bias)或对撞因子选入hdPS
- 未过滤治疗启动日期之后才产生的编码造成时间污染
- 在跨中心异质编码体系下未重新训练代理维度

**顶刊创新组合**: hdPS 自动筛代理混杂 + LASSO/PCA 降维防过拟合 · hdPS 纳入实验室检验频次与数值扩展控制 EHR 残留偏倚

**检索分面**: outcome=`binary, time_to_event` | exposure=`binary_treatment` | pain_point=`confounding_selection, unmeasured_confounding`
**适配数据库**: Claims, Medicare, CPRD, EHR

**数据前提**
- 具备基线回溯窗内多维度原始编码数据 (住院/门诊 ICD、处方、手术)
- 预先设定经验协变量筛选上限 (如 Bross 偏倚排序 Top 200-500) 并剔除工具变量

**核心工具包**: R: `glmnet, WeightIt, cobalt` | Stata: `psmatch2`

**R 最小可运行骨架**
```r
library(glmnet); library(WeightIt); library(cobalt)
set.seed(306); n <- 400; p <- 60
codes <- matrix(rbinom(n * p, 1, 0.15), n, p)
colnames(codes) <- paste0('icd_', seq_len(p))
age <- rnorm(n, 65, 9)
trt <- rbinom(n, 1, plogis(-0.4 + 0.8 * codes[, 1] - 0.6 * codes[, 2] + 0.02 * (age - 65)))
cv_ps <- cv.glmnet(cbind(age, codes), trt, family = 'binomial', alpha = 1, nfolds = 5)
ps <- as.numeric(predict(cv_ps, newx = cbind(age, codes), s = 'lambda.min', type = 'response'))
w <- ifelse(trt == 1, 1 / pmax(ps, 0.05), 1 / pmax(1 - ps, 0.05))
cat(sprintf('hdPS-LASSO PS range: [%.3f, %.3f], max_w=%.2f\n', min(ps), max(ps), max(w)))
```

**Stata 代码骨架**
```stata
* 先导出多维编码经 hdPS/LASSO 筛选 top 代理混杂并估计 ps_hd
logit trt age c_proxy_1-c_proxy_200
predict ps_hd, pr
psmatch2 trt, pscore(ps_hd) neighbor(1) caliper(0.05) noreplacement
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 说明参与筛选的数据维度 (住院/门诊/处方/检验)、回溯窗长度及保留变量数 k
- [ ] 明确如何筛除仅预测暴露的强工具变量 (防止 Z-bias 放大残留偏倚)
- [ ] 对比传统人工协变量 PS 与 hdPS 的平衡性 (SMD) 及效应量变动幅度

**顶刊范例 (Verified Exemplars)**
- **European heart journal. Quality of care & clinical outcomes (2026)** — 全国心脏移植队列用高维倾向评分匹配控制物质使用史残留混杂  
  *Heart transplant outcomes in patients with substance use disorder history: a nationwide cohort study using high-dimensional propensity score matching.* (DOI: `10.1093/ehjqcco/qcaf117` | PMID: `41026891` | PMCID: `PMC12770902`)
- **Pharmacoepidemiology and drug safety (2025)** — 吸入激素与 COVID-19 队列应用 hdPS 控制高维医疗编码代理混杂  
  *Applying High-Dimensional Propensity Scores in a Study of Inhaled Corticosteroids and COVID-19 Outcomes.* (DOI: `10.1002/pds.70248` | PMID: `41287049` | PMCID: `PMC12644305`)
- **BMC medical research methodology (2026)** — UK EHR 方法学研究将检验医嘱与连续化验值整合进 hdPS 框架  
  *Methods for incorporating test result information within the high-dimensional propensity score framework: application in UK electronic health record data.* (DOI: `10.1186/s12874-026-02926-w` | PMID: `42381111` | PMCID: `PMC13584297`)

---
