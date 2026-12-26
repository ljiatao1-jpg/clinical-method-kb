# M2 · 生存分析与时间到事件 (Survival & Time-to-Event Analysis)

> **Track**: Main Track | **卡片数**: 7（已填充核心卡 7 / 待补范例 0）
> **定位说明**: 处理右删失、比例风险违背、竞争风险、时间零点对齐与复发事件。

---

## M2-01 · Cox PH/Schoenfeld — Cox 比例风险与 Schoenfeld 诊断

- **English Name**: Cox PH & Schoenfeld Diagnostics  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: Cox proportional hazards, Schoenfeld residuals, 比例风险检验

**一句话定位**: 右删失生存分析基准模型，须用 Schoenfeld 残差逐项核验比例风险假设。
**新手小情景 (Beginner Scenario)**: 【情景】你在 5 万人的高血压队列里随访 10 年看新发脑卒中，有人第 2 年发病、有人第 4 年搬家失联、有人第 10 年结束还没发病。【为什么用】普通 Logistic 只管“发没发病”，丢掉了“第 1 年发病和第 9 年才发病”的时间差别，也没法妥善利用中途失联者的前几年观察时间。【有啥用】Cox 回归同时利用发病与否和随访时长算出风险比 HR；再配合 Schoenfeld 残差检验，能确认“风险比在 10 年间大致恒定”，证明模型没用错。

**何时使用 (When to Use)**
- 单终点右删失时间到事件数据分析
- 存在多协变量调整及基线暴露对比
- 须诊断各变量与全局比例风险是否随时间变化

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| RMST 限制性平均生存 | PH 假定被违背或曲线交叉时改用 RMST 差异 |
| Fine-Gray 竞争风险 | 存在高比例竞争事件(如非研究死亡)时应换竞争风险 |
| 时依 Cox 模型 | 暴露状态随访期间变化或违背 PH 时需转时依/分层 Cox |

**失效红线 (Failure Red Lines)**
- 全篇未检验比例风险假定直接汇报单一 HR
- 生存曲线交叉仍强行汇报平均 HR 且不做时段分层
- 将竞争事件(非目标死亡)直接当作独立右删失处理

**顶刊创新组合**: Cox PH + Schoenfeld 全局/分变量检验 + RMST 补充 · Cox PH + RCS 非线性暴露 + E-value

**检索分面**: outcome=`time_to_event` | exposure=`binary_treatment, continuous_nonlinear, categorical_ordinal` | pain_point=`non_ph_time_varying, confounding_selection`
**适配数据库**: UKB, HRS, CHARLS, EHR, SEER, MIMIC

**数据前提**
- 时间零点 T0 定义明确且无永生时间偏倚
- 事件与删失满足独立删失假设，且无高比例竞争死亡干扰主终点

**核心工具包**: R: `survival` | Stata: `stset, stcox, estat phtest`

**R 最小可运行骨架**
```r
library(survival)
set.seed(42)
n <- 300
trt <- rbinom(n, 1, 0.5)
age <- rnorm(n, 65, 9)
rate <- exp(-3 + 0.5 * trt + 0.03 * (age - 65))
time <- pmin(rexp(n, rate), 10)
status <- as.integer(time < 10 & rbinom(n, 1, 0.8) == 1)
df <- data.frame(time = time, status = status, trt = trt, age = age)
fit <- coxph(Surv(time, status) ~ trt + age, data = df)
print(summary(fit))
zph <- cox.zph(fit)
print(zph)
```

**Stata 代码骨架**
```stata
stset time, failure(status==1)
stcox i.trt age
estat phtest, detail
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 逐项与全局报告 Schoenfeld 残差比例风险检验 p 值（如 cox.zph）
- [ ] 明确说明随访时间尺度（研究时间 vs 年龄时间尺度）及删失定义
- [ ] 若某协变量违背 PH，说明采用分层 (strata) 或时间交互项/RMST 补救

**顶刊范例 (Verified Exemplars)**
- **Intensive care medicine (2025)** — Intensive Care Medicine 队列严格按缩放 Schoenfeld 残差与时间相关性检验 PH 假设。  
  *Sodium bicarbonate administration for metabolic acidosis in the intensive care unit: a target trial emulation* (DOI: `10.1007/s00134-025-07979-x` | PMID: `40493225` | PMCID: `PMC12208957`)
- **BMJ mental health (2025)** — BMJ Mental Health 他汀队列结合 Schoenfeld 残差与 KM 曲线全面检验 PH 假定。  
  *Do the pharmacokinetics of statins explain psychiatric symptom improvement from adjunctive statin prescribing in severe mental illness? Three target trial emulation studies* (DOI: `10.1136/bmjment-2025-302124` | PMID: `41330597` | PMCID: `PMC12673543`)
- **Medical sciences (Basel, Switzerland) (2026)** — 老龄行走能力队列对暴露及全部协变量逐项及全局开展 Schoenfeld 检验。  
  *Reported Slowing in Walking and Everyday Activities and Long-Term Mortality in Older Adults: The NEDICES Population-Based Cohort Study* (DOI: `10.3390/medsci14050524` | PMID: `42783397` | PMCID: `PMC13609760`)

---

## M2-02 · 竞争风险 CS/FG — 竞争风险模型 (Cause-Specific vs Fine-Gray)

- **English Name**: Cause-Specific vs Fine-Gray Competing Risks  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: Competing risks, Fine-Gray model, Subdistribution hazard, 竞争风险, 竞争风险回归

**一句话定位**: 存在阻断主结局发生的竞争事件时，病因研究用 CS-HR，临床风险预测用 Fine-Gray sHR。
**新手小情景 (Beginner Scenario)**: 【情景】你在 75 岁以上老年队列里研究血脂高会不会导致脑卒中，随访 8 年间，很多老人还没来得及中风，就先因为心梗或癌症去世了。【为什么用】普通 Cox 会把“因癌症去世”当成“普通搬家失联”处理，等于默认死掉的人未来还会中风，导致算出来的累计中风概率被严重高估。【有啥用】竞争风险模型能把“死亡拦路虎”单独拎出来：做病因机制研究看原因别 Cox（CS-HR），算患者未来真实得病概率和建预测模型则用 Fine-Gray（sHR）与 CIF。

**何时使用 (When to Use)**
- 研究非死亡事件(复发/卒中/肾衰)且全因死亡率较高
- 探索病因学机制优先报告 Cause-Specific HR (csHR)
- 评估绝对累积发生率(CIF)与预后预测用 Fine-Gray sHR

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| Cause-Specific Cox | 将竞争事件删失后估瞬时病因风险率，适合病因机制推断 |
| Fine-Gray Subdistribution | 保留竞争事件者于风险集，直接映射累积发生率 CIF |
| 标准 Kaplan-Meier | KM 将竞争死亡作独立删失，会系统高估累积发病率 |

**失效红线 (Failure Red Lines)**
- 竞争事件发生率高却只跑标准KM与Cox并把死亡当删失
- 将Fine-Gray的sHR直接当成病因瞬时风险比来解释
- 同一文章只报sHR不报csHR及各结局累积发生率CIF

**顶刊创新组合**: CS-HR + Fine-Gray sHR 双模型对照 + Aalen-Johansen CIF · IPTW 加权 Fine-Gray 竞争风险模型

**检索分面**: outcome=`competing_risk, time_to_event` | exposure=`binary_treatment, continuous_nonlinear, categorical_ordinal` | pain_point=`competing_events, effect_scale_interpretation`
**适配数据库**: UKB, HRS, CHARLS, SEER, Medicare, EHR

**数据前提**
- 明确编码结局状态：0=行政/失访删失，1=目标事件，2=竞争事件
- 确认竞争事件与目标事件在临床定义上互斥（先发生者阻断后者）

**核心工具包**: R: `survival, cmprsk` | Stata: `stcrreg, stcox`

**R 最小可运行骨架**
```r
library(survival)
library(cmprsk)
set.seed(42)
n <- 300
trt <- rbinom(n, 1, 0.5)
age <- rnorm(n, 68, 8)
t1 <- rexp(n, exp(-2.8 + 0.4 * trt + 0.02 * (age - 68)))
t2 <- rexp(n, exp(-3.2 + 0.03 * (age - 68)))
c_t <- runif(n, 2, 10)
time <- pmin(t1, t2, c_t)
fstatus <- ifelse(time == c_t, 0L, ifelse(time == t1, 1L, 2L))
cs_fit <- coxph(Surv(time, fstatus == 1) ~ trt + age)
fg_fit <- crr(ftime = time, fstatus = fstatus, cov1 = cbind(trt = trt, age = age), failcode = 1)
print(summary(cs_fit))
print(summary(fg_fit))
```

**Stata 代码骨架**
```stata
stset time, failure(fstatus==1)
stcox i.trt age
stcrreg i.trt age, compete(fstatus==2)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 清楚报告研究期间目标事件数、竞争事件数及删失比例
- [ ] 使用 Aalen-Johansen 估计量而非 1-KM 绘制累积发生率曲线 (CIF)
- [ ] 按 Austin & Fine 建议同时呈现 Cause-Specific HR 与 Fine-Gray sHR 以区分病因与预测

**顶刊范例 (Verified Exemplars)**
- **American journal of epidemiology (2009)** — 阐明 Cause-Specific 与 Fine-Gray 模型在病因学 vs 预后预测中的本质差异。  
  *Competing risk regression models for epidemiologic data* (DOI: `10.1093/aje/kwp107` | PMID: `19494242` | PMCID: `PMC2732996`)
- **Statistics in medicine (2017)** — 给出 Fine-Gray 竞争风险分析汇报与双模型对照的权威实践指南。  
  *Practical recommendations for reporting Fine-Gray model analyses for competing risk data* (DOI: `10.1002/sim.7501` | PMID: `28913837` | PMCID: `PMC5698744`)
- **The lancet. Healthy longevity (2025)** — The Lancet Healthy Longevity 研究联用重叠加权与 Fine-Gray 评估老年谵妄用药安全。  
  *Safety outcomes of trazodone versus antipsychotics for delirium after hospital admission in adults aged 65 years and older: a nationwide cohort study using a target trial emulation framework* (DOI: `10.1016/j.lanhl.2025.100804` | PMID: `41448219` | PMCID: `PMC12776590`)
- **Nature communications (2025)** — Nature Communications 目标试验模拟应用 Fine-Gray 竞争风险处理院内死亡干扰。  
  *Effectiveness of nirmatrelvir/ritonavir and molnupiravir in reducing the risk of short-term and long-term cardiovascular complications of COVID-19: a target trial emulation study* (DOI: `10.1038/s41467-025-67776-4` | PMID: `41423550` | PMCID: `PMC12847700`)

---

## M2-03 · 限制性平均生存 RMST — 限制性平均生存时间 (RMST)

- **English Name**: Restricted Mean Survival Time (RMST)  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: RMST difference, RMST-D, 限制性平均生存时间差

**一句话定位**: 在截断时间 τ 内以平均无事件生存时间差度量疗效，不依赖比例风险假定。
**新手小情景 (Beginner Scenario)**: 【情景】你比较肿瘤免疫治疗和传统化疗的 5 年生存率，前 6 个月免疫治疗起效慢、两条生存曲线打架交叉，6 个月后免疫组明显占优。【为什么用】曲线交叉说明比例风险假设（PH）已经破产，这时 Cox 算出来的单一 HR 只是把前坏后好硬平均，临床上既不准也没法解释。【有啥用】RMST 不依赖任何比例风险假设，直接算 5 年内两条生存曲线下的面积差，给你一句医生和患者都秒懂的结论：“5 年内免疫组平均多活 4.2 个月”。

**何时使用 (When to Use)**
- 生存曲线延迟分离或交叉导致比例风险违背
- 需要向患者/审稿人提供直观的绝对生存时间获益(月/年)
- 替代或补充随访期内可能漂移的风险比 HR

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| Cox 比例风险 (HR) | HR 为无量纲相对比值且要求 PH，RMST 给出时间尺度绝对差 |
| 中位生存时间差 | 事件率未达50%时无法计算中位生存，RMST 仍可稳定估计 |
| Landmark 分段 Cox | Landmark 人为丢弃切点前事件，RMST 保留全程曲线面积 |

**失效红线 (Failure Red Lines)**
- 截断时间τ未预设而是按最大显著性事后挑选
- τ超出某组最大可观测随访期强行外推面积
- 与传统HR结论矛盾时不说明PH违背而删去某项指标

**顶刊创新组合**: IPTW 加权 RMST-D + 非比例风险敏感性分析 · RMST-D + Cox HR 双指标联合呈现

**检索分面**: outcome=`time_to_event` | exposure=`binary_treatment` | pain_point=`non_ph_time_varying, effect_scale_interpretation`
**适配数据库**: UKB, EHR, SEER, MIMIC, Registry

**数据前提**
- 预设临床有意义的截断窗口 τ（如 3 年、5 年），且各组在 τ 处仍有足够风险集
- 若含多协变量调整可结合 IPTW 加权或伪观测值 (pseudo-observations) 回归

**核心工具包**: R: `survRM2, survival` | Stata: `strmst2`

**R 最小可运行骨架**
```r
library(survRM2)
set.seed(42)
n <- 240
arm <- rbinom(n, 1, 0.5)
time <- pmin(rexp(n, ifelse(arm == 1, 0.15, 0.25)), 6)
status <- as.integer(time < 6)
res <- rmst2(time = time, status = status, arm = arm, tau = 5)
print(res)
```

**Stata 代码骨架**
```stata
strmst2 time status, by(arm) tau(5)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 在方法学中预先规定截断时间 τ 的临床依据而非数据驱动挑选
- [ ] 确认各对比组在时间 τ 前均有充足随访覆盖与风险集人数
- [ ] 同时报告两组各自的 RMST 及其差值 (RMST-D) 与 95% CI

**顶刊范例 (Verified Exemplars)**
- **BMC medical research methodology (2013)** — 系统确立 RMST 作为违背比例风险时替代 HR 的设计和分析框架。  
  *Restricted mean survival time: an alternative to the hazard ratio for the design and analysis of randomized trials with a time-to-event outcome* (DOI: `10.1186/1471-2288-13-152` | PMID: `24314264` | PMCID: `PMC3922847`)
- **JAMA oncology (2017)** — JAMA Oncology 实证比较 RMST 差值与 HR 在免疫/肿瘤临床试验中的可解释性优势。  
  *Interpretability of Cancer Clinical Trial Results Using Restricted Mean Survival Time as an Alternative to the Hazard Ratio* (DOI: `10.1001/jamaoncol.2017.2797` | PMID: `28975263` | PMCID: `PMC5824272`)
- **Circulation (2019)** — Circulation 方法学述评阐明心血管研究中 RMST 差值克服 PH 违背的实战价值。  
  *Using the Restricted Mean Survival Time Difference as an Alternative to the Hazard Ratio for Analyzing Clinical Cardiovascular Studies* (DOI: `10.1161/circulationaha.119.040680` | PMID: `31634007`)
- **JAMA (2026)** — JAMA ISCHEMIA-EXTEND 长期随访报告采用 RMST 差值定量比较侵入与保守策略生存获益。  
  *Long-Term Survival After Initial Invasive or Conservative Management of Stable Coronary Disease in ISCHEMIA-EXTEND* (DOI: `10.1001/jama.2026.20375` | PMID: `42998244` | PMCID: `PMC13744639`)

---

## M2-04 · Landmark/时间零点 — Landmark 分析与时间零点对齐

- **English Name**: Landmark Analysis & Time-Zero Alignment  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Immortal time bias control, Landmark method, 时间零点对齐

**一句话定位**: 将随访起点对齐治疗判定时刻或设定统一 Landmark 切点，消除永生时间偏倚。
**新手小情景 (Beginner Scenario)**: 【情景】你想看肿瘤患者化疗后“肿瘤缩小（有应答）”的人是不是比“无应答”的人活得更久，于是一开始就把所有病人按最终是否应答分成两组从确诊日起算生存。【为什么用】病人必须先活着撑到第 3 个月复查 CT 才能被评为“有应答”，前 3 个月里他们不可能死（永生时间），直接对比会人为制造出夸张的生存优势。【有啥用】Landmark 分析把所有人统一卡在“确诊后第 3 个月”这个地标日，剔除此前已死或失访者，再按当天的应答状态重新起步对比，彻底切掉永生时间水分。

**何时使用 (When to Use)**
- 暴露定义为诊断后某段时间窗内才启动的治疗
- 比较确诊后响应者与未响应者的生存差异
- 须验证是否存在治疗等待期的永生时间偏倚

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| Clone-Censor-Weighting | Landmark 丢弃切点前事件且仅估条件效应，CCW 保留所有基线入组者 |
| 时依 Cox 模型 | 固定时间窗对比用 Landmark，暴露状态多次切换用时依 Cox |

**失效红线 (Failure Red Lines)**
- 把诊断后才开始用药者的随访起点回溯到诊断日
- Landmark切点设在数据查看之后人为制造差异
- 仅以单一Landmark切点代替全程敏感性分析

**顶刊创新组合**: 多切点 Landmark 敏感性分析 (如 3/6/12 月) + 时依 Cox 互验 · Landmark 起点对齐 + IPTW 平衡基线混杂

**检索分面**: outcome=`time_to_event` | exposure=`binary_treatment, time_varying` | pain_point=`time_zero_immortal`
**适配数据库**: Registry, EHR, SEER, Claims, TriNetX

**数据前提**
- 暴露或临床应答状态在初始入组后某时间窗内才可观测
- 每个体具备精确入组日、状态确认日与事件/删失日期

**核心工具包**: R: `survival, dplyr` | Stata: `stset, stcox`

**R 最小可运行骨架**
```r
library(survival); library(dplyr)
set.seed(204); n <- 400
dat <- data.frame(id = 1:n, time = rexp(n, 0.08), status = rbinom(n, 1, 0.7),
                  resp_t = rexp(n, 0.25), age = rnorm(n, 62, 8))
L <- 6  # 6-month landmark
lm_dat <- dat %>% filter(time > L) %>%
  mutate(resp_at_L = as.integer(resp_t <= L), fu_post = time - L)
fit <- coxph(Surv(fu_post, status) ~ resp_at_L + age, data = lm_dat)
cat(sprintf('Landmark(6m) n=%d, HR=%.2f\n', nrow(lm_dat), exp(coef(fit)['resp_at_L'])))
```

**Stata 代码骨架**
```stata
keep if time > 6
gen resp_at_L = (resp_t <= 6)
gen fu_post = time - 6
stset fu_post, failure(status==1)
stcox i.resp_at_L age
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 明确说明 Landmark 切点选择的临床依据并报告切点前被剔除的事件数与人数
- [ ] 至少做 2-3 个相邻切点 (如 3/6/12 月) 敏感性分析检验结论对切点稳健性
- [ ] 在结论中限定外推范围：仅适用于存活至地标时刻的患者人群

**顶刊范例 (Verified Exemplars)**
- **JAMA oncology (2018)** — JAMA Oncol 肺癌免疫治疗队列用多切点 Landmark 消除应答永生偏倚  
  *Association of Immune-Related Adverse Events With Nivolumab Efficacy in Non-Small-Cell Lung Cancer.* (DOI: `10.1001/jamaoncol.2017.2925` | PMID: `28975219` | PMCID: `PMC6583041`)
- **JAMA dermatology (2016)** — JAMA Dermatol 黑色素瘤队列设 12/16/20 周地标防保证时间偏倚  
  *Association of Vitiligo With Tumor Response in Patients With Metastatic Melanoma Treated With Pembrolizumab.* (DOI: `10.1001/jamadermatol.2015.2707` | PMID: `26501224`)
- **Gut and liver (2026)** — 肝癌降期队列设 12 个月 Landmark 切点控制潜在永生时间偏倚  
  *Prognostic Stratification after Successful Downstaging of Hepatocellular Carcinoma beyond the Milan Criteria: Potential Implications for Liver Transplant Candidate Selection.* (DOI: `10.5009/gnl260262` | PMID: `42935301`)

---

## M2-05 · 时依 Cox 模型 — 时依协变量与扩展 Cox 模型

- **English Name**: Time-Varying Covariate & Extended Cox  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Extended Cox model, Counting process Cox, 时依暴露 Cox

**一句话定位**: 用计数过程 (start, stop, event) 更新随访期变化暴露或引入时间交互项修复非 PH。
**新手小情景 (Beginner Scenario)**: 【情景】你随访 10 年看吃他汀能不能防心梗，但现实里患者不是第 1 天就全在吃药，很多人是在第 3 年血脂高了才开始吃他汀。【为什么用】如果把第 3 年才吃药的人从第 0 年就标成“服药组”，会把前 3 年没吃药却没发病的时间错算给药物当功劳，制造巨大偏倚。【有啥用】时依 Cox 把每个人的随访按服药节点切成两段：第 0–3 年算“未服药人时”，第 3–10 年算“服药人时”，真实还原暴露切换，也能顺带处理随时间变化的效应。

**何时使用 (When to Use)**
- 患者随访中发生用药切换、剂量调整或停药
- 关键协变量(如化验指标)随随访时间反复更新
- Cox 检验发现某变量显著违背比例风险假定

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 边际结构模型 MSM | 存在既往治疗影响后续混杂因子时，时依 Cox 有对撞偏倚，需改用 MSM |
| 联合纵向生存模型 | 内生连续生物标志物含测量误差时需用联合模型而非直接 LOCF 计数过程 |

**失效红线 (Failure Red Lines)**
- 将受治疗影响的中间混杂纳入时依Cox导致阻断中介或对撞偏倚
- 用未来状态回填历史区间引入时间错位
- 将内生指标简单LOCF推进忽视测量误差

**顶刊创新组合**: tmerge 计数过程拆段 + 延迟期敏感性分析 · 时依暴露 Cox + 阴性对照结局双重排偏

**检索分面**: outcome=`time_to_event` | exposure=`time_varying` | pain_point=`non_ph_time_varying, time_zero_immortal`
**适配数据库**: EHR, Claims, CPRD, MIMIC, Registry, Medicare

**数据前提**
- 随访期内暴露启停或协变量更新的精确时间戳
- 将宽表转换为 (id, tstart, tstop, event, exposed) 计数过程长表

**核心工具包**: R: `survival` | Stata: `stsplit, stcox`

**R 最小可运行骨架**
```r
library(survival)
set.seed(205); n <- 300
base <- data.frame(id = 1:n, futime = pmax(0.2, rexp(n, 0.15)),
                   event = rbinom(n, 1, 0.6), age = rnorm(n, 65, 9))
rx_t <- ifelse(runif(n) < 0.5, runif(n, 0.1, base$futime), NA)
tv <- tmerge(base, base, id = id, death = event(futime, event))
tv <- tmerge(tv, data.frame(id = 1:n, rx_t = rx_t), id = id, statin = tdc(rx_t))
fit <- coxph(Surv(tstart, tstop, death) ~ statin + age, data = tv)
cat(sprintf('Time-varying Cox HR=%.2f\n', exp(coef(fit)['statin'])))
```

**Stata 代码骨架**
```stata
stset futime, id(id) failure(event==1)
stsplit post_rx, after(time=rx_t) at(0)
gen statin = (post_rx == 0 & !missing(rx_t))
stcox i.statin age
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 核对拆段前后总人时与总事件数严格一致，无重叠或断裂区间
- [ ] 明确是否存在“既往暴露影响后续混杂”反馈，若有须改用 MSM/G-formula
- [ ] 交代停药/换药窗口 (如延迟期或持药率定义) 及单调方向敏感性分析

**顶刊范例 (Verified Exemplars)**
- **Heart & lung : the journal of critical care (2026)** — 脓毒症新发房颤队列将他汀设为时依协变量缓解永生时间偏倚  
  *Statin therapy and mortality in septic patients with new-onset atrial fibrillation: a retrospective database study.* (DOI: `10.1016/j.hrtlng.2026.102868` | PMID: `42247832`)
- **Frontiers in aging neuroscience (2026)** — MIMIC-IV 与外部队列联用时依 Cox、IPTW 与 PSM 评估他汀生存获益  
  *Statin use and all-cause mortality in critically ill ischemic stroke patients: a time-dependent Cox analysis with external validation highlighting enhanced survival benefits in dementia subgroups.* (DOI: `10.3389/fnagi.2026.1866416` | PMID: `42812463` | PMCID: `PMC13619808`)
- **Frontiers in neurology (2026)** — 缺血性卒中队列用时依 LDL-C 达标 Cox 模型评估复发风险  
  *Sustained LDL-C target attainment and recurrent ischemic cerebrovascular events after ischemic stroke: effect modification by large-artery disease.* (DOI: `10.3389/fneur.2026.1902614` | PMID: `42723896` | PMCID: `PMC13558011`)

---

## M2-06 · 复发事件/Frailty — 复发事件模型 (Andersen-Gill 与 Frailty)

- **English Name**: Recurrent Events (Andersen-Gill & Frailty)  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Andersen-Gill model, PWP gap-time model, 共享脆弱模型

**一句话定位**: 建模反复住院或疾病多次发作的时间到事件数据，并校正个体内事件相关性。
**新手小情景 (Beginner Scenario)**: 【情景】你研究一种新药能不能减少心衰患者的住院负担，3 年随访里很多重度心衰患者会因为反复心衰发作再住院 3–5 次。【为什么用】传统 Cox 在患者“第 1 次住院”那天就把他踢出分析了，后面 2–5 次反复住院全被扔掉，看不出药物对整体反复发作负担的真实控制力。【有啥用】复发事件模型（Andersen-Gill 或 Frailty）把同一个人全部住院次数都纳入计算，同时校正“同一个人更容易反复住院”的相关性，完整量化再住院风险降幅。

**何时使用 (When to Use)**
- 同一患者随访期间可反复发生多次非致命临床事件
- 研究反复急性加重、再住院或多次跌倒风险
- 需区分总强度(AG)与阶次间隔时间(PWP-GT)

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 首次事件 Cox 模型 | 首事件模型丢弃后续复发信息，AG/Frailty 利用全部复发事件 |
| 负二项计数模型 | 负二项仅看总次数，AG/PWP 保留每次发作的时间动态 |

**失效红线 (Failure Red Lines)**
- 复发事件直接跑普通Cox未加robust聚类方差或frailty项
- 死亡作为终止事件阻断后续复发却未联合建模
- 混淆AG总时间尺度与PWP间隙时间尺度

**顶刊创新组合**: Andersen-Gill 模型 + 聚类稳健方差 + 终末死亡竞争核查 · 共享脆弱模型 (Frailty) 对比 PWP 间隙时间模型

**检索分面**: outcome=`time_to_event, count_rate` | exposure=`binary_treatment, time_varying` | pain_point=`competing_events, non_ph_time_varying`
**适配数据库**: EHR, Claims, Registry, Medicare, CPRD

**数据前提**
- 记录同一受试者历次复发事件的精确起止时间与事件序号
- 剔除同一次住院拆分账单，明确相邻两次发作的最小间隔窗

**核心工具包**: R: `survival` | Stata: `stcox`

**R 最小可运行骨架**
```r
library(survival)
set.seed(206); n <- 150
rows <- lapply(1:n, function(i) {
  trt <- rbinom(1, 1, 0.5); u <- rgamma(1, 2, 2)
  gaps <- rexp(3, rate = 0.4 * u * exp(-0.3 * trt))
  tstop <- cumsum(gaps); tstart <- c(0, tstop[-3])
  data.frame(id = i, tstart = tstart, tstop = tstop, ev = c(1, 1, 0), trt = trt)
})
rec <- do.call(rbind, rows)
fit_ag <- coxph(Surv(tstart, tstop, ev) ~ trt, cluster = id, data = rec)
fit_fr <- coxph(Surv(tstart, tstop, ev) ~ trt + frailty(id), data = rec)
cat(sprintf('AG HR=%.2f | Frailty HR=%.2f\n', exp(coef(fit_ag)['trt']), exp(coef(fit_fr)['trt'])))
```

**Stata 代码骨架**
```stata
stset tstop, id(id) origin(time 0) enter(time tstart) failure(ev==1) exit(time .)
stcox i.trt, vce(cluster id)
stcox i.trt, shared(id)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 使用 Andersen-Gill 模型时必须开启 cluster(id) 稳健方差校正个体内相关
- [ ] 明确事件间是否存在“越发作越易再发”依赖，必要时用 PWP 分层或 Frailty 模型
- [ ] 高死亡率队列须说明终末死亡对复发事件的阻断影响 (如联合脆弱/Lin-Wei 率模型)

**顶刊范例 (Verified Exemplars)**
- **European heart journal. Cardiovascular Imaging (2026)** — EHJ-CI 冠心病队列用多变量 Andersen-Gill 模型纳入反复心血管事件  
  *Stress and rest myocardial blood flow to complement myocardial flow reserve in risk prediction for patients being evaluated for known or suspected coronary artery disease.* (DOI: `10.1093/ehjci/jeaf371` | PMID: `41460750`)
- **Journal of nuclear cardiology : official publication of the American Society of Nuclear Cardiology (2025)** — 核医学心脏队列用 Andersen-Gill 扩展 Cox 建模反复心衰住院与死亡  
  *Differential association of heart rate response to regadenoson with death and heart failure hospitalizations according to ejection fraction in patients undergoing positron emission tomography myocardial perfusion imaging.* (DOI: `10.1016/j.nuclcard.2025.102508` | PMID: `41072605`)
- **BMC medical research methodology (2026)** — 方法学综述系统梳理含终末死亡的复发事件分析框架与实操选择  
  *Methods for analyzing recurrent and terminal events considering composite and competing endpoints in clinical trials: a practical overview.* (DOI: `10.1186/s12874-026-03008-7` | PMID: `42732052` | PMCID: `PMC13571326`)

---

## M2-07 · 竞争风险损失 RMTL — 限制性平均生存损失时间 (RMTL)

- **English Name**: Restricted Mean Time Lost (RMTL)  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Restricted mean time lost, RMTL, RMTL difference, 限制性平均生存损失时间

**一句话定位**: 用竞争风险累计发生率曲线下面积，直观量化特定时间窗内因某死因损失的平均生存时长。
**新手小情景 (Beginner Scenario)**: 【情景】你比较老年肿瘤患者两种方案的 5 年心血管死亡风险，但很多患者没到心血管死亡就先因肿瘤去世，且两条曲线前期贴合、后期交叉。【为什么用】常规 Fine-Gray 给出的次分布风险比（sHR）在曲线交叉时违背比例风险假设，而且医生和患者很难直观听懂“次分布风险降低 18%”到底换来多少天寿命。【有啥用】RMTL 直接算 5 年内因心血管死亡“平均白白损失了几个月”，不依赖比例风险假设，还能把多类死因损失的时间拆开加总。

**何时使用 (When to Use)**
- 存在竞争风险且违背比例次分布风险假设(曲线交叉)
- 需向临床汇报直观的绝对时间损失差值(月/年)
- 需将总损失时间拆解为不同死因各自贡献的时长

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 限制性平均生存时间 (RMST) | RMST 针对单一结局生存曲线下面积；RMTL 面向竞争风险 CIF 下面积且可按死因拆解 |
| Fine-Gray 次分布风险回归 | Fine-Gray 输出相对风险比且依赖比例次分布风险假设；RMTL 输出绝对时间尺度无须该假设 |

**失效红线 (Failure Red Lines)**
- 截断时间tau超出至少一组的最大可观测随访期导致外推
- 用1-KM面积代替Aalen-Johansen CIF面积高估特定死因损失
- 仅报单一随访点RMTL未做不同tau敏感性分析或混杂调整

**顶刊创新组合**: RMTL 差值 + 伪观测值回归 (Pseudo-observations) 校正基线混杂 · 竞争风险主结果并行报告 Cause-Specific HR、sHR 与 RMTL 差值

**检索分面**: outcome=`competing_risk, time_to_event` | exposure=`binary_treatment, categorical_ordinal` | pain_point=`competing_events, non_ph_time_varying, effect_scale_interpretation`
**适配数据库**: SEER, Registry, EHR, Medicare, UKB, Claims

**数据前提**
- 精确记录事件时间、多状态竞争结局编码（0=删失、1=目标事件、2=竞争事件）
- 预先依据临床意义与随访覆盖度设定公共截断时间 tau（如 3 年或 5 年）

**核心工具包**: R: `cmprsk, survival` | Stata: `stcompet, stcrreg`

**R 最小可运行骨架**
```r
library(cmprsk)
set.seed(207); n <- 300; tau <- 5
trt <- rbinom(n, 1, 0.5)
t1 <- rexp(n, rate = ifelse(trt == 1, 0.10, 0.18))
t2 <- rexp(n, rate = 0.12)
tc <- runif(n, 2, 7)
ftime <- pmin(t1, t2, tc)
fstatus <- ifelse(ftime == tc, 0L, ifelse(ftime == t1, 1L, 2L))
ci <- cuminc(ftime, fstatus, group = trt)
calc_rmtl <- function(curve, tau) {
  keep <- curve$time <= tau
  tt <- c(0, curve$time[keep], tau); ee <- c(0, curve$est[keep], tail(curve$est[keep], 1))
  sum(diff(tt) * ee[-length(ee)])
}
r0 <- calc_rmtl(ci[['0 1']], tau); r1 <- calc_rmtl(ci[['1 1']], tau)
cat(sprintf('5y RMTL: Ctrl=%.3f | Trt=%.3f | Diff(Trt-Ctrl)=%.3f yrs\n', r0, r1, r1 - r0))
```

**Stata 代码骨架**
```stata
* Compute cause-specific CIF via stcompet and integrate up to tau=5
stset ftime, failure(fstatus==1)
stcompet cif = ci, compet1(2) by(trt)
* Or use community-contributed strmst2 / pseudo-observations for adjusted RMTL
stcrreg i.trt, compete(fstatus==2)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 明确预先设定截断时间 tau 的临床理由，并核查两组在 tau 时仍有充足在险人数
- [ ] 确认基于 Aalen-Johansen 累计发生率函数 (CIF) 积分而非删失竞争事件的 1-KM
- [ ] 观察性队列需采用逆概率加权 CIF 或伪观测值回归校正基线混杂，并报告 95% CI

**顶刊范例 (Verified Exemplars)**
- **JACC. Heart failure (2020)** — 16项心衰试验4.8万人对比ΔRMST与RMTL比值，展示无PH假设的绝对疗效解释力  
  *Utility of Restricted Mean Survival Time Analysis for Heart Failure Clinical Trial Evaluation and Interpretation.* (DOI: `10.1016/j.jchf.2020.07.005` | PMID: `33039446`)
- **American journal of epidemiology (2022)** — AJE系统提出竞争风险下RMTL差值估计量、假设检验与样本量公式并以3例实证验证  
  *Implementation of an Alternative Method for Assessing Competing Risks: Restricted Mean Time Lost.* (DOI: `10.1093/aje/kwab235` | PMID: `34550319` | PMCID: `PMC9180943`)
- **BMC medical research methodology (2020)** — 提出竞争风险下RMTL差值检验与上确界检验(sDiff)，解决违背比例次分布风险难题  
  *The use of restricted mean time lost under competing risks data.* (DOI: `10.1186/s12874-020-01040-9` | PMID: `32711456` | PMCID: `PMC7382086`)

---
