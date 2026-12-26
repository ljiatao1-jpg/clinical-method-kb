# M6 · 复杂暴露与机制分析 (Complex Exposure & Mechanism Analysis)

> **Track**: Main Track | **卡片数**: 10（已填充核心卡 10 / 待补范例 0）
> **定位说明**: 解析非线性剂量反应、阈值拐点、成分替代、因果中介与高维混合暴露。

---

## M6-01 · 限制性立方样条 RCS — 限制性立方样条 (RCS)

- **English Name**: Restricted Cubic Splines (RCS)  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: Restricted cubic splines, Dose-response spline, 剂量反应样条

**一句话定位**: 在连续暴露与结局间拟合平滑分段三次曲线且两端强制线性，避免极端尾部过拟合。
**新手小情景 (Beginner Scenario)**: 【情景】你在 UKB 里看每天睡几小时与卒中风险的关系，临床直觉是睡太少（<6 小时）不好、睡太多（>9 小时）也可能出问题，呈 U 型而不是直线。【为什么用】如果直接把睡眠时长当线性变量丢进回归，一升一降互相抵消可能算出“睡眠与卒中无关”的假阴性；硬切成三四组又损失信息、切点显得很主观。【有啥用】限制性立方样条（RCS）能画出平滑且两端不乱翘的连续剂量-反应曲线，还能正式检验“非线性 P 值”，一眼看清风险最低点在哪，是顶刊 Figure 2 的常客。

**何时使用 (When to Use)**
- 探索连续暴露(BMI、睡眠、血压、化验值)非线性剂量反应
- 检验是否存在U形、J形或平台型非单调关联
- 代替人为二分或四分位数损失连续信息

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 两段阈值回归 | RCS 为平滑连续曲线，两段回归寻找明确折点斜率突变 |
| 分位数哑变量分组 | RCS 保留全部连续信息并可定量检验 P-nonlinear |
| 多项式回归 (x+x^2) | 高次多项式在边缘极值处剧烈摆动，RCS 尾部线性更稳健 |

**失效红线 (Failure Red Lines)**
- 节点数过多(如>7个)或未按分布分位放置导致曲线过拟合震荡
- 仅画平滑曲线却不报告总体关联P-overall与非线性检验P-nonlinear
- 忽视参考点(reference)选值直接影响HR/OR相对曲线纵轴

**顶刊创新组合**: RCS + Cox PH + 两段阈值回归精确定位拐点 · IPTW 加权 RCS 边际剂量-反应曲线

**检索分面**: outcome=`binary, continuous, time_to_event` | exposure=`continuous_nonlinear` | pain_point=`non_linearity_threshold`
**适配数据库**: UKB, NHANES, CHARLS, HRS, MIMIC

**数据前提**
- 连续暴露具有充分分布范围，建议截尾或标注极端 1%/99% 分位以防尾部误读
- 明确节点数目（常用 3-5 个 Harrell 分位点）及参考点设定

**核心工具包**: R: `rms, survival` | Stata: `mkspline`

**R 最小可运行骨架**
```r
library(rms)
library(survival)
set.seed(42)
n <- 350
x <- rnorm(n, 25, 4); age <- rnorm(n, 60, 8)
lp <- 0.08 * (x - 25)^2 - 0.02 * (age - 60)
time <- pmin(rexp(n, exp(-3.5 + 0.4 * lp)), 10)
status <- as.integer(time < 10)
df <- data.frame(x = x, age = age, time = time, status = status)
dd <- datadist(df); options(datadist = "dd")
fit <- cph(Surv(time, status) ~ rcs(x, 4) + age, data = df, x = TRUE, y = TRUE)
print(anova(fit))
pred <- Predict(fit, x, fun = exp, ref.zero = TRUE)
head(pred)
```

**Stata 代码骨架**
```stata
mkspline sp_x = x, cubic nknots(4)
stcox sp_x* age
testparm sp_x2 sp_x3
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 汇报节点数量 (如 3/4/5 knots)、节点分位位置 (Harrell 默认分位) 及参考点 (如中位数或最低风险点)
- [ ] 分别报告总体关联检验 P-overall 与非线性检验 P-nonlinear
- [ ] 附图明确叠加样本分布直方图/密度图及 95% 置信区间阴影

**顶刊范例 (Verified Exemplars)**
- **Statistics in medicine (2010)** — Desquilbet & Mariotti 经典教程规范了观察性研究中 RCS 节点选择、参考点与非线性检验。  
  *Dose-response analyses using restricted cubic spline functions in public health research* (DOI: `10.1002/sim.3841` | PMID: `20087875`)
- **European heart journal (2026)** — European Heart Journal 高危心血管队列使用 RCS 刻画血压变异性连续非线性风险。  
  *Blood pressure variability and cardiovascular events in high-risk individuals: individual patient data analysis of SPRINT and ACCORD trials* (DOI: `10.1093/eurheartj/ehag330` | PMID: `42129520` | PMCID: `PMC13893500`)
- **BMC medicine (2026)** — BMC Medicine 队列用 RCS 揭示发热至 IVIG 治疗时间窗与冠脉预后的非线性关系。  
  *Nonlinear association between fever-to-IVIG interval and clinical outcomes in Kawasaki disease: a retrospective cohort study of 6,921 children* (DOI: `10.1186/s12916-026-05222-y` | PMID: `43140139` | PMCID: `PMC13835825`)
- **Annals of internal medicine (2024)** — Annals of Internal Medicine 在抗抑郁药体重轨迹 TTE 中应用 4 节点 RCS 拟合时间效应。  
  *Medication-Induced Weight Change Across Common Antidepressant Treatments : A Target Trial Emulation Study* (DOI: `10.7326/m23-2742` | PMID: `38950403` | PMCID: `PMC11819980`)

---

## M6-02 · 两段阈值回归 — 两段阈值回归 (分段线性回归)

- **English Name**: Two-Piecewise Threshold Regression  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: Piecewise linear regression, Segmented regression, Threshold effect, 拐点回归

**一句话定位**: 通过极大似然递归搜索连续暴露的折点(拐点)，并比较折点两侧斜率与对数似然比检验。
**新手小情景 (Beginner Scenario)**: 【情景】画完样条曲线后，你发现每日步数在大概 7,000–8,000 步之前死亡风险一路陡降，过了这个点以后再多走收益几乎躺平，你想给公众一个具体的达标步数切点。【为什么用】RCS 曲线看着直观，但只能肉眼大概估摸拐点在哪，给不出“拐点前每多走 1,000 步降多少风险、拐点后还降不降”的精确数值对比。【有啥用】两段阈值回归用极大似然法自动搜索最优拐点，并用对数似然比检验确认两段折线是否真的显著优于一条直线，直接产出“拐点精确值 + 拐点前后双斜率”供临床定靶值。

**何时使用 (When to Use)**
- RCS 图形提示明确饱和效应、J 形或 V 形转折阈值
- 临床需要定量给出可操作的临界阈值及两侧各自效应值
- 用对数似然比检验验证两段模型是否优于单一直线模型

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 限制性立方样条 RCS | RCS 光滑连续变化无显式折点，两段回归给出精确折点数值与双侧斜率 |
| 断点回归 RDD | RDD 是基于外生政策/分配阈值做因果推断，两段回归拟合暴露-结局拐点 |
| ROC 约登指数切点 | ROC 切点面向诊断分类，两段阈值回归调整混杂后检验斜率结构突变 |

**失效红线 (Failure Red Lines)**
- 未报告两段模型相对单一直线模型的对数似然比检验P值
- 拐点两侧其中一侧样本过少(<5%)导致斜率极度不稳定
- 把探索性数据驱动拐点直接当作因果干预绝对阈值

**顶刊创新组合**: RCS 非线性初筛 + 两段阈值回归 + 对数似然比检验 · 两段分段斜率 + Bootstrap 拐点置信区间

**检索分面**: outcome=`binary, continuous, time_to_event` | exposure=`continuous_nonlinear` | pain_point=`non_linearity_threshold`
**适配数据库**: NHANES, UKB, CHARLS, HRS

**数据前提**
- 首先通过 RCS 或平滑拟合确认存在明确非线性证据
- 限制搜索区间（如剔除两端各 5% 极端值）并汇报拐点估计值及 95% CI

**核心工具包**: R: `segmented, stats` | Stata: `nl, mkspline`

**R 最小可运行骨架**
```r
library(segmented)
set.seed(42)
n <- 250
x <- runif(n, 10, 40)
age <- rnorm(n, 55, 8)
y <- 2 + 0.05 * x + 0.45 * pmax(x - 24, 0) + 0.02 * age + rnorm(n, 0, 1.2)
df <- data.frame(x = x, age = age, y = y)
fit0 <- lm(y ~ x + age, data = df)
fit_seg <- segmented(fit0, seg.Z = ~ x, psi = 22)
summary(fit_seg)
slope(fit_seg)
davies.test(fit0, ~ x)
```

**Stata 代码骨架**
```stata
nl (y = {b0} + {b1}*x + {b2}*max(0, x - {psi}) + {b3}*age), initial(psi 24)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 报告搜索阈值范围、最优拐点 (inflection point) 及基于 Bootstrap/Davies 检验的拐点 CI
- [ ] 必须给出分段线性模型 vs 常规线性模型的对数似然比检验 (log-likelihood ratio test) P 值
- [ ] 分别汇报拐点以下与拐点以上两段的调整后效应量 (Beta/OR/HR) 及 95% CI

**顶刊范例 (Verified Exemplars)**
- **Statistics in medicine (2003)** — Muggeo (2003) 奠定分段广义线性模型未知拐点迭代估计与 `segmented` 算法基础。  
  *Estimating regression models with unknown break-points* (DOI: `10.1002/sim.1545` | PMID: `12973787`)
- **BMC cardiovascular disorders (2026)** — CHARLS 回顾性队列联合 RCS 与两段分段线性回归定量测定腰高比高血压风险拐点。  
  *Waist-to-height ratio and hypertension risk: a retrospective cohort analysis of the CHARLS* (DOI: `10.1186/s12872-026-05691-2` | PMID: `41792634` | PMCID: `PMC13077953`)
- **Nutrition & metabolism (2026)** — UK Biobank 与 NHANES 双队列联用 RCS 与两段阈值效应模型确认 eGDR 与外周动脉疾病拐点。  
  *Associations between estimated glucose disposal rate and peripheral artery disease: evidence from the UK Biobank and NHANES* (DOI: `10.1186/s12986-026-01149-6` | PMID: `42237399` | PMCID: `PMC13463820`)

---

## M6-03 · 等时替代 ISM/CoDA — 等时替代与成分数据分析 (ISM / CoDA)

- **English Name**: Isotemporal Substitution & Compositional Data  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: Isotemporal substitution, Compositional data analysis, CoDA, 24小时活动等时替代

**一句话定位**: 在 24 小时总时间固定约束下，定量刻画将静坐等时替换为运动或睡眠的协同健康效应。
**新手小情景 (Beginner Scenario)**: 【情景】你在 UKB 拿到 10 万人的手环数据，想看“多运动能不能防痴呆”，但一天被锁死在 24 小时，多走 30 分钟必然要挤掉 30 分钟久坐或 30 分钟睡眠。【为什么用】把运动、久坐、睡眠直接一起塞进普通 Cox 模型，总时间恒定为 24 小时会引发完全共线性，而且结果说不清“增加的 30 分钟运动究竟是从哪挤出来的”。【有啥用】等时替代与成分分析（ISM/CoDA）在 24 小时总预算不变的前提下，分别算出“把 30 分钟久坐换成快走 vs 换成睡眠”各自降多少风险，结论极接地气、好落地。

**何时使用 (When to Use)**
- 加速度计或问卷测量的睡眠/静坐/低强度/中高强度运动组合
- 各成分相加恒等于 24 小时或 100% 饮食供能比
- 回答“用 30 分钟快走替代 30 分钟久坐能降多少风险”

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 传统等时替代 ISM | 直接删去被替代项并固定总时间，线性易解释但假定比例间线性相加 |
| 成分分析 CoDA (ilr) | 通过等距对数比变换处理封闭单纯形共线性与零对称性，理论更严密 |
| 传统独立单成分回归 | 固定总时长下遗漏或同时放入全部成分会引发完全共线性 |

**失效红线 (Failure Red Lines)**
- 同时将全部24小时成分与总时长塞入模型导致完全共线性
- 仅做单成分模型未交代被替代掉的是哪一类时间行为
- 成分含大量零值直接做对数比变换未做零值平滑处理

**顶刊创新组合**: CoDA (ilr 变换) + Cox 生存分析时间替代预测 · 传统 ISM + CoDA 双框架交叉验证

**检索分面**: outcome=`binary, continuous, time_to_event` | exposure=`mixture_compositional` | pain_point=`mixture_collinearity, effect_scale_interpretation`
**适配数据库**: UKB, NHANES, CHARLS, ELSA

**数据前提**
- 全部时间/饮食组分闭合和恒定（如 24 小时或 1440 分钟/天）
- 采用 CoDA 时需明确零值替代方案（如期望最大化乘性替代）并选定 ilr 基向量

**核心工具包**: R: `compositions, survival` | Stata: `regress, stcox`

**R 最小可运行骨架**
```r
library(compositions)
set.seed(42)
n <- 200
raw <- cbind(sleep = runif(n, 360, 540), sb = runif(n, 400, 700),
             lpa = runif(n, 150, 320), mvpa = runif(n, 15, 90))
comp <- acomp(raw, total = 1440)
ilr_mat <- ilr(comp)
y <- 5 - 0.6 * ilr_mat[, 1] + 0.3 * ilr_mat[, 2] + rnorm(n, 0, 0.8)
fit <- lm(y ~ ilr_mat)
summary(fit)
```

**Stata 代码骨架**
```stata
gen total = sleep + sb + lpa + mvpa
regress y lpa mvpa sleep total covariates
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 明确说明研究成分闭合总数（如 24h）及处理零值的具体策略
- [ ] 若是传统 ISM，说明剔除参考成分后系数的等时替代解释单位（如每 30 min/天）
- [ ] 若是 CoDA，报告 ilr 变换整体检验与一对一时间重分配预测曲线

**顶刊范例 (Verified Exemplars)**
- **American journal of epidemiology (2009)** — Mekary 等在 AJE 首次系统提出体力活动流行病学等时替代范式 (ISM)。  
  *Isotemporal substitution paradigm for physical activity epidemiology and weight change* (DOI: `10.1093/aje/kwp163` | PMID: `19584129` | PMCID: `PMC2733862`)
- **PloS one (2015)** — Chastin 等首次将成分数据分析 (CoDA) 引入 24 小时睡眠-久坐-运动健康研究。  
  *Combined Effects of Time Spent in Physical Activity, Sedentary Behaviors and Sleep on Obesity and Cardio-Metabolic Health Markers: A Novel Compositional Data Analysis Approach* (DOI: `10.1371/journal.pone.0139984` | PMID: `26461112` | PMCID: `PMC4604082`)
- **Statistical methods in medical research (2018)** — Dumuid 等在 SMMR 系统给出 24 小时活动成分 ilr 变换与一对一重分配数学方法。  
  *Compositional data analysis for physical activity, sedentary time and sleep research* (DOI: `10.1177/0962280217710835` | PMID: `28555522`)
- **BMC medicine (2026)** — BMC Medicine UKB 队列开展体位与强度双 24 小时成分分析揭示癌症风险替代获益。  
  *Device-measured movement behaviours and cancer incidence in a population sample of UK adults: Dual 24-hour analyses of postural and intensity compositions* (DOI: `10.1186/s12916-026-05069-3` | PMID: `42471677` | PMCID: `PMC13455226`)

---

## M6-04 · 因果中介四路分解 — 因果中介与四路分解 (4-Way Decomposition)

- **English Name**: Causal Mediation & 4-Way Decomposition  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: 4-way decomposition, Causal mediation analysis, VanderWeele mediation, 四路分解法

**一句话定位**: 在存在暴露-中介交互时把总效应拆分为纯直接、纯中介、交互与双重作用四部分。
**新手小情景 (Beginner Scenario)**: 【情景】你发现长期暴露在高浓度 PM2.5 会增加脑卒中风险，想进一步拆解机理：这其中有多大比例是 PM2.5 先把血压推高、再由高血压引发卒中的？【为什么用】传统的“加减中介变量看系数降了多少”在存在非线性或“污染和高血压互相放大（暴露-中介交互）”时全是错的，分不清单独作用还是协同作恶。【有啥用】因果中介四路分解在反事实框架下，把总效应严谨拆成四块：纯直接效应、仅由交互产生的效应、既有中介又有交互的效应、纯中介效应，还能算清晰的中介比例和置信区间。

**何时使用 (When to Use)**
- 探究生物学指标/社会行为是否介导暴露到结局的因果通路
- 怀疑暴露与中介存在交互(传统Baron-Kenny失效)
- 需要定量报告中介比例 (PM) 与可控直接效应 (CDE)

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 传统 Baron-Kenny | 仅适用于线性无交互场景，非线性或有交互时分解有偏 |
| 二路自然效应分解 (NDE/NIE) | 四路分解进一步将“仅交互”与“中介+交互”从自然效应中分离 |
| 常规回归调整中介 | 直接调整中介只估近似直接效应，易遭中介-结局混杂对撞偏倚 |

**失效红线 (Failure Red Lines)**
- 横断面同步测量暴露、中介与结局却宣称因果时序中介
- 未检验暴露-中介交互项直接按无交互模型报告中介百分比
- 忽视“中介-结局”之间的额外混杂因素及受暴露影响的混杂

**顶刊创新组合**: 4-Way Decomposition + 中介灵敏度 (rho) 检验 · Cox/AFT 生存框架下中介四路分解

**检索分面**: outcome=`binary, continuous, time_to_event` | exposure=`binary_treatment, continuous_nonlinear` | pain_point=`mediation_mechanism, confounding_selection`
**适配数据库**: UKB, CHARLS, HRS, NHANES

**数据前提**
- 满足严格时间先后顺序：基线混杂 C → 暴露 A → 中介 M → 结局 Y
- 满足反事实中介四大无未测混杂假定，且尽量不包含受 A 影响的 M-Y 混杂 L

**核心工具包**: R: `mediation` | Stata: `med4way, paramed`

**R 最小可运行骨架**
```r
library(mediation)
set.seed(42)
n <- 300
c1 <- rnorm(n)
a <- rbinom(n, 1, plogis(0.3 * c1))
m <- 0.6 * a + 0.4 * c1 + rnorm(n, 0, 0.8)
y <- 0.5 * a + 0.7 * m + 0.25 * a * m + 0.3 * c1 + rnorm(n, 0, 1)
df <- data.frame(c1 = c1, a = a, m = m, y = y)
fit_m <- lm(m ~ a + c1, data = df)
fit_y <- lm(y ~ a * m + c1, data = df)
med <- mediate(fit_m, fit_y, treat = "a", mediator = "m", sims = 100)
summary(med)
```

**Stata 代码骨架**
```stata
med4way y a m c1, a0(0) a1(1) m(0) yreg(linear) mreg(linear)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 画出并说明 C → A → M → Y 因果有向无环图 (DAG) 与纵向时间窗隔离
- [ ] 明确检验暴露-中介交互项，并报告四路成分 (CDE, INTref, INTmed, PIE) 或 ACME/ADE
- [ ] 针对“中介-结局未测混杂”执行灵敏度检验（如 mediation::medsens 或 E-value）

**顶刊范例 (Verified Exemplars)**
- **Epidemiology (Cambridge, Mass.) (2014)** — VanderWeele (2014) 统一因果中介与交互作用，提出四路分解的数学定义。  
  *A unification of mediation and interaction: a 4-way decomposition* (DOI: `10.1097/ede.0000000000000121` | PMID: `25000145` | PMCID: `PMC4220271`)
- **Psychological methods (2013)** — Valeri & VanderWeele (2013) 给出允许暴露-中介交互的因果中介参数估计公式。  
  *Mediation analysis allowing for exposure-mediator interactions and causal interpretation: theoretical assumptions and implementation with SAS and SPSS macros* (DOI: `10.1037/a0031034` | PMID: `23379553` | PMCID: `PMC3659198`)
- **International journal of epidemiology (2018)** — Discacciati 等发表 Stata `med4way` 工具，实现线性/Logistic/生存四路分解。  
  *Med4way: a Stata command to investigate mediating and interactive mechanisms using the four-way effect decomposition* (DOI: `10.1093/ije/dyy236` | PMID: `30452641`)
- **American journal of epidemiology (2026)** — 2026 AJE 乳腺癌队列应用四路分解定量拆解当代邻里社会经济状况的中介与交互贡献。  
  *Historical redlining, breast cancer survival, and the mediating and modifying role of contemporary neighborhood socioeconomic conditions* (DOI: `10.1093/aje/kwaf282` | PMID: `41414959` | PMCID: `PMC13066325`)

---

## M6-05 · 加权分位数和 WQS — 加权分位数和回归 (WQS)

- **English Name**: Weighted Quantile Sum Regression (WQS)  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: WQS regression, Weighted quantile sum, 多金属混合权重

**一句话定位**: 将高度共线混合暴露按分位加权合成单一指数，识别整体联合效应与主导风险组分。
**新手小情景 (Beginner Scenario)**: 【情景】你在 NHANES 里测了 8 种尿液重金属（铅、镉、汞等），人们平时是同时接触这一整包污染物的，而且这 8 种金属数值彼此高度相关。【为什么用】把 8 种金属全放进一个普通回归，严重共线性会让系数正负乱跳、全不显著；拆成 8 个单变量模型又反映不了“现实里一起暴露”的混合总伤害。【有啥用】加权分位数和回归（WQS）把 8 种暴露按分位加权合成一个“混合总指数”，既告诉你整包重金属对肾损伤的总体效应，又按 0–1 权重排榜揪出贡献最大的头号罪魁。

**何时使用 (When to Use)**
- 十余种高度相关环境污染物/金属/饮食成分同时暴露
- 假设各混合组分对结局的效应方向总体一致（全正或全负）
- 需筛选出混合指数中权重占比最高的关键驱动暴露

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 分位数 g-计算 qgcomp | WQS 强制单向权重；qgcomp 允许混合组分同时存在正向与负向权重 |
| 核机器回归 BKMR | WQS 计算快适合主筛选与线性和指数；BKMR 可捕捉非线性交互曲面 |
| 常规多变量共线回归 | 多相关金属同入常规回归会出现符号反转与方差膨胀 |

**失效红线 (Failure Red Lines)**
- 未切分训练集(估权重)与验证集(验指数)直接全样本过拟合
- 组内明显存在双向正负抵消效应仍强行跑单向WQS并误判权重
- 漏报正向约束与负向约束双向各自试跑结果

**顶刊创新组合**: WQS + qgcomp + BKMR 环境混合三联相互印证 · Repeated Holdout WQS 降低单次样本切分随机性

**检索分面**: outcome=`binary, continuous, time_to_event` | exposure=`mixture_compositional` | pain_point=`mixture_collinearity`
**适配数据库**: NHANES, UKB, Multi-Cohort

**数据前提**
- 混合组分经对数转换或分位数离散化 (q=4 或 q=10) 以消除极端偏态
- 明确训练集/验证集切分比例（或使用 repeated holdout validation）及 Bootstrap 次数

**核心工具包**: R: `gWQS` | Stata: `无`

**R 最小可运行骨架**
```r
library(gWQS)
set.seed(42)
n <- 300
df <- data.frame(x1 = rlnorm(n), x2 = rlnorm(n), x3 = rlnorm(n), age = rnorm(n, 50, 10))
df$y <- rbinom(n, 1, plogis(-1 + 0.4 * log(df$x1) + 0.2 * log(df$x2) + 0.02 * df$age))
fit <- gwqs(y ~ wqs + age, mix_name = c("x1", "x2", "x3"), data = df,
            q = 4, validation = 0.6, b = 100, b1_pos = TRUE, family = "binomial", seed = 42)
summary(fit)
fit$final_weights
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 说明训练/验证比例（或 repeated holdout 次数）与分位数划分数量 (q)
- [ ] 分别检验正向 (b1_pos=TRUE) 与负向 (b1_pos=FALSE) 假设以避免遗漏反向保护成分
- [ ] 以排序棒图或权重表呈现实证权重及 1/p 经验参考线，并用 qgcomp 验证方向稳健性

**顶刊范例 (Verified Exemplars)**
- **Journal of agricultural, biological, and environmental statistics (2015)** — Carrico 等提出 WQS 回归处理高共线混合化学物暴露与变量选择特性。  
  *Characterization of Weighted Quantile Sum Regression for Highly Correlated Data in a Risk Analysis Setting* (DOI: `10.1007/s13253-014-0180-3` | PMID: `30505142` | PMCID: `PMC6261506`)
- **Environmental health perspectives (2026)** — EHP 2026 权威方法学指南将 WQS 纳入环境混合暴露标准分析工作流并给出决策树。  
  *Workflow for Statistical Analysis of Environmental Mixtures* (DOI: `10.1021/ehp.6c00155` | PMID: `42148041` | PMCID: `PMC13151037`)
- **Environmental health perspectives (2026)** — EHP 2026 队列应用 WQS 分析全氟化合物混合物与性别特异性 2 型糖尿病风险。  
  *Sex-Specific Associations Between Per- and Polyfluoroalkyl Substances and the Risk of Type 2 Diabetes: The Role of Genetic Susceptibility and Lipid Metabolism* (DOI: `10.1021/ehp.6c00071` | PMID: `42852016` | PMCID: `PMC13648093`)
- **BMC public health (2026)** — BMC Public Health 大气颗粒物与极端天气联合研究用 WQS 评估混合权重效应。  
  *Synergistic effects of ambient particulate matter and extreme weather events on arthritis risk: a prospective cohort study* (DOI: `10.1186/s12889-026-27983-0` | PMID: `42215904` | PMCID: `PMC13418992`)

---

## M6-06 · 分位数g计算 qgcomp — 分位数 g-计算 (qgcomp)

- **English Name**: Quantile G-Computation (qgcomp)  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: Quantile g-computation, qgcomp, 双向分位数混合效应

**一句话定位**: 在 g-计算框架下估算全部混合组分同步上升一个分位的联合边际效应，允许正负方向共存。
**新手小情景 (Beginner Scenario)**: 【情景】你同时评估 6 种血清微量元素对心血管病的联合作用，其中硒和锌可能是保护性的（负向），而铜和铅可能是有害的（正向），方向并不一致。【为什么用】传统 WQS 强制假设所有组分对结局的作用方向必须全正或全负（方向同质假设），遇到“有好有坏”的混合暴露就会把保护和有害强行扭到一边。【有啥用】分位数 g-计算（qgcomp）打破同向限制，允许正向和负向权重共存，直接算出“所有组分同时升高一个分位数时的净联合效应”，且计算速度比贝叶斯方法快得多。

**何时使用 (When to Use)**
- 混合暴露中可能同时存在有害物(正向)与保护物(负向)
- 评估全部暴露同时升高 1 个分位数对结局的总体边际影响 ψ
- 需要直接扩展至二分类结局与 Cox 生存结局且运算极快

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 加权分位数和 WQS | qgcomp 无单向假设且无需样本切分，WQS 受限单向且损失 40% 验证样本 |
| 核机器回归 BKMR | qgcomp 给出直观总体边际 ψ 参数与正负权重，BKMR 擅长非参数交互曲面 |
| LASSO 变量选择 | LASSO 在共线组内随机舍弃变量，qgcomp 给出整组联合干预效应 |

**失效红线 (Failure Red Lines)**
- 只报正负权重绝对占比却忽略正负权重总和分别为1的归一化规则
- 非线性或存在高阶交互时未检验 qgcomp.boot 非线性扩展
- 对有调查复杂抽样权重数据(NHANES)漏加 survey weight 参数

**顶刊创新组合**: qgcomp (主总体效应) + BKMR (交互曲面) 联用 · Survey-weighted qgcomp 适配 NHANES 复杂抽样

**检索分面**: outcome=`binary, continuous, time_to_event` | exposure=`mixture_compositional` | pain_point=`mixture_collinearity, effect_scale_interpretation`
**适配数据库**: NHANES, UKB, Multi-Cohort

**数据前提**
- 所有混合成分同为数值型可离散分位（常用四分位 q=4），如含检出限以下数值需统一填补
- 若使用 NHANES 等复杂抽样数据库，应传入抽样权重 `weights`

**核心工具包**: R: `qgcomp` | Stata: `无`

**R 最小可运行骨架**
```r
library(qgcomp)
set.seed(42)
n <- 300
df <- data.frame(m1 = rlnorm(n), m2 = rlnorm(n), m3 = rlnorm(n), age = rnorm(n, 55, 10))
df$y <- rbinom(n, 1, plogis(-1 + 0.5 * log(df$m1) - 0.3 * log(df$m2) + 0.02 * df$age))
fit <- qgcomp.glm.noboot(y ~ m1 + m2 + m3 + age, expnms = c("m1", "m2", "m3"),
                         data = df, family = binomial(), q = 4)
summary(fit)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 报告总体混合效应 ψ（全部暴露同步上升 1 分位的边际变化）及 95% CI
- [ ] 明确解释正、负向各自独立的权重（分别之和为 1，不可直接跨方向比绝对值）
- [ ] 通过 qgcomp.boot 或交互项检验线性相加假定是否成立

**顶刊范例 (Verified Exemplars)**
- **Environmental health perspectives (2020)** — Keil 等在 EHP 原创提出分位数 g-计算，克服 WQS 单向约束并建立因果边缘解释。  
  *A Quantile-Based g-Computation Approach to Addressing the Effects of Exposure Mixtures* (DOI: `10.1289/ehp5838` | PMID: `32255670` | PMCID: `PMC7228100`)
- **BMC medicine (2026)** — BMC Medicine 法国 E3N 队列联用 qgcomp 与 BKMR 评估 7 种空气污染物与乳腺癌联合效应。  
  *Statistical approaches to analyse the combined effect of seven air pollutants and breast cancer risk: a case-control study nested in the French E3N-Generations cohort* (DOI: `10.1186/s12916-026-04653-x` | PMID: `41593633` | PMCID: `PMC12924484`)
- **American journal of epidemiology (2026)** — 2026 AJE 大型前瞻队列使用 qgcomp 定量估计空气污染混合物与生物衰老对肝病的联合风险。  
  *Combined effects of ambient air pollution exposure and biological aging on incident liver diseases: a large prospective cohort study* (DOI: `10.1093/aje/kwaf196` | PMID: `40908923`)
- **Scientific reports (2024)** — Scientific Reports 联用 WQS 与分位数 g-计算 (qgcomp) 评估多微量元素混合心血管风险。  
  *Mixture effects of trace element levels on cardiovascular diseases and type 2 diabetes risk in adults using G-computation analysis* (DOI: `10.1038/s41598-024-56468-6` | PMID: `38459117` | PMCID: `PMC10924083`)

---

## M6-07 · 贝叶斯核机器 BKMR — 贝叶斯核机器回归 (BKMR)

- **English Name**: Bayesian Kernel Machine Regression (BKMR)  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: BKMR, Bayesian kernel machine, 核机器混合暴露

**一句话定位**: 通过高斯核非参数建模高维混合暴露的非线性剂量-反应、高阶交互与后验纳入概率。
**新手小情景 (Beginner Scenario)**: 【情景】你研究 10 种环境内分泌干扰物联合暴露对认知的影响，不仅怀疑个别物质呈非线性 U 型关系，还怀疑两种污染物凑在一起会产生“1+1>2”的协同毒性。【为什么用】WQS 和 qgcomp 默认各组分呈线性叠加，如果真实世界里存在复杂弯曲曲面或两两交互放大，线性指数模型就会看走眼。【有啥用】贝叶斯核机器回归（BKMR）不预设线性形状，用灵活核函数自动捕捉非线性曲线和高阶两两交互，输出每个物质的重要性（PIP）以及直观的双暴露三维/切片反应面。

**何时使用 (When to Use)**
- 混合暴露内部存在未知非单调曲线及成分间交互作用
- 需要计算各成分的后验纳入概率 PIP (变量重要性)
- 需要直观绘制固定其他组分在分位点时单组分暴露曲面

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 分位数 g-计算 qgcomp | BKMR 强于非线性与交互探查但运算极慢；qgcomp 快速估总体效应 ψ |
| 加权分位数和 WQS | WQS 为线性单向加权，BKMR 允许非单调与任意协同/拮抗交互 |
| 常规 GAM 样条 | 高维相关成分下 GAM 维数灾难，BKMR 核函数联合正则化更稳健 |

**失效红线 (Failure Red Lines)**
- MCMC 迭代次数过少(<5000)未检验收敛轨迹直接解读 PIP
- 大样本(>5000)直接硬跑全核矩阵导致内存溢出未用近似节点(knots)
- 忽略变量强相关组群直接看单变量PIP而不用层级选择(hierarchical)

**顶刊创新组合**: BKMR (曲线/交互探索) + qgcomp/WQS (总体指数参数验证) · BKMR-CMA 混合暴露因果中介分析

**检索分面**: outcome=`binary, continuous, time_to_event` | exposure=`mixture_compositional` | pain_point=`mixture_collinearity, non_linearity_threshold`
**适配数据库**: NHANES, UKB, Multi-Cohort

**数据前提**
- 暴露矩阵须先标准化 (scale)，并对高度偏态组分行对数变换
- 大样本需设置 `knots` 近似（Gaussian predictive process）并检查 MCMC 迹图收敛

**核心工具包**: R: `bkmr` | Stata: `无`

**R 最小可运行骨架**
```r
library(bkmr)
set.seed(42)
n <- 120
Z <- matrix(rnorm(n * 3), ncol = 3)
X <- cbind(age = rnorm(n, 50, 8))
y <- 0.5 * Z[, 1] + 0.3 * Z[, 2]^2 + 0.2 * Z[, 1] * Z[, 2] + 0.02 * X[, 1] + rnorm(n, 0, 0.5)
fit <- kmbayes(y = y, Z = Z, X = X, iter = 200, varsel = TRUE, verbose = FALSE)
ExtractPIPs(fit)
OverallRiskSummaries(fit = fit, qs = seq(0.25, 0.75, by = 0.25), q.fixed = 0.5)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 报告 MCMC 总迭代数、burn-in 丢弃步数、抽样间隔及收敛诊断（TracePlot / Rhat）
- [ ] 分别汇报组间或组内后验纳入概率 (groupPIP / condPIP) 及总体混合效应分位对比图
- [ ] 展示双变量交互切片图（固定某暴露于 P25/P50/P75 时另一暴露的响应变化）

**顶刊范例 (Verified Exemplars)**
- **Biostatistics (Oxford, England) (2015)** — Bobb 等在 Biostatistics 原创提出 BKMR，解决高相关多污染物非线性与交互估计。  
  *Bayesian kernel machine regression for estimating the health effects of multi-pollutant mixtures* (DOI: `10.1093/biostatistics/kxu058` | PMID: `25532525` | PMCID: `PMC5963470`)
- **Environmental health : a global access science source (2018)** — Bobb 等发表 `bkmr` R 包指南，规范 PIP、整体风险汇总与分层变量选择操作。  
  *Statistical software for analyzing the health effects of multiple concurrent exposures via Bayesian kernel machine regression* (DOI: `10.1186/s12940-018-0413-y` | PMID: `30126431` | PMCID: `PMC6102907`)
- **BMC medicine (2026)** — BMC Medicine 2026 研究系统联合 BKMR 与 qgcomp 分析七种空气污染物对乳腺癌非线性交互效应。  
  *Statistical approaches to analyse the combined effect of seven air pollutants and breast cancer risk: a case-control study nested in the French E3N-Generations cohort* (DOI: `10.1186/s12916-026-04653-x` | PMID: `41593633` | PMCID: `PMC12924484`)
- **International journal of epidemiology (2026)** — 2026 IJE 发布 BKMR-CMA 扩展工具，将核机器混合建模延伸至高维混合暴露因果中介。  
  *Software Application Profile: BKMR-CMA: a novel R command for Bayesian mediation analysis in environmental mixture studies* (DOI: `10.1093/ije/dyag235` | PMID: `42966014` | PMCID: `PMC13723334`)

---

## M6-08 · 分布滞后非线性 DLNM — 分布滞后非线性模型 (DLNM)

- **English Name**: Distributed Lag Non-Linear Models (DLNM)  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: DLNM, Cross-basis, 滞后暴露反应曲面

**一句话定位**: 用交叉基同时建模环境暴露强度非线性与跨多天/多周时间滞后维度的累积效应。
**新手小情景 (Beginner Scenario)**: 【情景】你用城市每日急诊数据研究寒潮和高温会不会诱发脑卒中：高温可能当天就发作，而寒潮的伤害往往延迟 3–10 天才陆续冒出来。【为什么用】普通回归只能看“当天温度对当天卒中”的线性关系，既漏掉了冷热两端都危险的非线性，又漏掉了跨好多天叠加的延迟滞后效应。【有啥用】分布滞后非线性模型（DLNM）用交叉基同时把“温度高低非线性”和“滞后第 0 到第 14 天”织成一张曲面，一次性算出单日滞后风险和 14 天总累积风险。

**何时使用 (When to Use)**
- 分析气温、寒潮/热浪或空气污染对急性事件的滞后效应
- 暴露效应不仅非线性，还跨越滞后 0-14 天或数月累积显现
- 需识别关键易感滞后窗口与极端暴露阈值

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 时间分层病例交叉 | 病例交叉常作为研究设计，内部暴露函数常配合 DLNM 交叉基拟合 |
| 单滞后日模型 (Lag0/Lag1) | 单独逐日回归产生共线性且忽略收获效应(harvesting)，DLNM 联合估计平滑滞后曲面 |

**失效红线 (Failure Red Lines)**
- 忽略滞后维度间高度自相关强行同入多个Lag变量
- 交叉基自由度与最大滞后天数(maxlag)缺乏敏感性检验
- 混淆短期收获效应与真实长期超额死亡率

**顶刊创新组合**: 两阶段 DLNM + 多变量 Meta 回归跨城市合并温度-死亡曲线 · 病例交叉设计 + DLNM 交叉基估个体级极端气温延迟风险

**检索分面**: outcome=`count_rate, time_to_event, binary` | exposure=`continuous_nonlinear, time_varying` | pain_point=`non_linearity_threshold, non_ph_time_varying`
**适配数据库**: Registry, EHR, Claims, Multi-Cohort

**数据前提**
- 连续逐日 (或逐周) 暴露时间序列与对应日度发病/死亡计数数据
- 同步准备日历时间长期趋势、季节性、星期效应及湿度等气象混杂

**核心工具包**: R: `dlnm, splines, mixmeta` | Stata: `mkspline, glm`

**R 最小可运行骨架**
```r
library(dlnm); library(splines)
set.seed(608); n <- 730; day <- 1:n
temp <- 18 + 12 * sin(2 * pi * day / 365) + rnorm(n, 0, 3)
deaths <- rpois(n, lambda = exp(2.5 + 0.015 * (temp - 20)^2 / 10))
dat <- data.frame(day = day, temp = temp, deaths = deaths, dow = factor(day %% 7))
cb <- crossbasis(dat$temp, lag = 14,
                 argvar = list(fun = 'ns', df = 4),
                 arglag = list(fun = 'ns', df = 3))
fit <- glm(deaths ~ cb + ns(day, df = 14) + dow, family = quasipoisson(), data = dat)
pred <- crosspred(cb, fit, cen = 20, by = 1)
print(head(pred$allRRfit))
```

**Stata 代码骨架**
```stata
* Stata 常用 mkspline 结合滞后项或调用外部 R dlnm 包完成两维交叉基
tsset day
mkspline t_sp = temp, cubic nknots(4)
glm deaths t_sp* L(1/7).t_sp* i.dow, family(poisson) vce(robust) eform
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 明确暴露维度与滞后维度的基函数形式、节点位置与最大滞后天数设定依据
- [ ] 时间序列使用 quasi-Poisson 控制过离散并校正长期趋势、季节与星期效应
- [ ] 同时展示单日滞后曲线、总累积暴露-反应曲线及归因分数/归因死亡数

**顶刊范例 (Verified Exemplars)**
- **The Lancet regional health. Western Pacific (2026)** — Lancet Reg Health West Pac 多国时间序列用 DLNM+多层 Meta 估非适温负担  
  *Mortality and economic burden of non-optimal temperatures in the Western Pacific region: a multi-country time-series study.* (DOI: `10.1016/j.lanwpc.2026.102040` | PMID: `43168802` | PMCID: `PMC13851967`)
- **Environmental health : a global access science source (2026)** — Environ Health 全国两阶段时间序列用 DLNM 量化极端气温呼吸死亡归因负担  
  *Climate vulnerability factors for temperature-related respiratory mortality: a nationwide two-stage time-series study from 2008 to 2021.* (DOI: `10.1186/s12940-026-01309-4` | PMID: `42177497` | PMCID: `PMC13390211`)
- **Frontiers in public health (2026)** — 亚热带城市时间序列用准 Poisson DLNM 评估气温与大气污染对卒中死亡交互  
  *Temperature exposure and its interaction with air pollutants in relation to ischemic heart disease and stroke mortality: a time-series study in a subtropical Chinese city.* (DOI: `10.3389/fpubh.2026.1958416` | PMID: `43201431` | PMCID: `PMC13874323`)

---

## M6-09 · 广义可加模型 GAM — 广义可加模型 (GAM / 平滑项)

- **English Name**: Generalized Additive Models (GAM)  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Generalized additive model, GAM, Penalized spline smoothing, mgcv, 广义可加模型

**一句话定位**: 用自动惩罚平滑函数拟合多个连续暴露的复杂非线性关系及二维交互曲面，防过拟合。
**新手小情景 (Beginner Scenario)**: 【情景】你想查术前血糖、术中血压和年龄如何共同影响术后 30 天死亡率，但血糖可能是“U 形”风险、血压在某个低值骤增，根本猜不出曲线长啥样。【为什么用】普通线性模型强行画直线会掩盖 U 形拐点，而常规样条得手工选节点个数，多变量同时非线性甚至交互曲面时很难调参。【有啥用】GAM 把每个连续变量放进带惩罚的平滑项 s(x) 里，用 REML 自动决定曲线该弯多狠，还能用 te(x1,x2) 画出双暴露联合风险地形图。

**何时使用 (When to Use)**
- 多个连续暴露与结局存在未知形态的非线性(U形/J形/多峰)
- 需自动通过REML/GCV惩罚平滑度而非手工硬指定节点位置
- 需拟合双连续变量交互曲面te(x,z)或空间/时间随机平滑

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 限制性立方样条 (RCS) | RCS 手工设定少量节点适合单暴露 Cox/Logistic；GAM 自动惩罚自由度且天然支持多维曲面与广义族 |
| 两段阈值回归 | 两段回归强假设存在单一折线拐点；GAM 无需预设拐点即可探索真实曲线形态 |

**失效红线 (Failure Red Lines)**
- 默认基维度k过小(gam.check提示k-index过低)强行拉平真实拐点
- 在极端稀疏尾部过度解读宽置信区间形成的假翘尾
- 样本量过小却堆砌多个高维张量交互平滑项导致共曲线性失稳

**顶刊创新组合**: GAM 平滑探索拐点 + 两段阈值模型给出临床可落地截断值 · 广义可加混合模型 (GAMM) 同步处理纵向重复测量与非线性趋势

**检索分面**: outcome=`continuous, binary, count_rate, time_to_event` | exposure=`continuous_nonlinear, area_contextual` | pain_point=`non_linearity_threshold, effect_scale_interpretation`
**适配数据库**: EHR, NHANES, UKB, Registry, Claims, Multi-Cohort

**数据前提**
- 连续暴露变量具有充分取值分布，核查极端异常值以防边缘平滑扭曲
- 根据结局分布正确指定指数族链接函数（gaussian/binomial/poisson/cox.ph）

**核心工具包**: R: `mgcv` | Stata: `mkspline, npregress`

**R 最小可运行骨架**
```r
library(mgcv)
set.seed(609); n <- 400
glu <- rnorm(n, mean = 140, sd = 35)
age <- rnorm(n, mean = 65, sd = 10)
lp <- -3.0 + 0.00055 * (glu - 135)^2 + 0.03 * (age - 65)
death <- rbinom(n, 1, plogis(lp))
fit <- gam(death ~ s(glu, bs = 'tp', k = 8) + s(age, k = 6), family = binomial(), method = 'REML')
st <- summary(fit)$s.table
cat(sprintf('GAM s(glu) edf=%.2f, p=%.4g | AIC=%.1f\n', st['s(glu)', 'edf'], st['s(glu)', 'p-value'], AIC(fit)))
```

**Stata 代码骨架**
```stata
* Stata approximates smooth GAM effects via penalized/cubic splines or npregress
mkspline glu_sp = glu, cubic nknots(5)
logit death glu_sp* age, vce(robust)
npregress kernel death glu age, reps(50)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 报告平滑估计方法（推荐 REML 而非易过平滑/欠平滑的 GCV）及各平滑项有效自由度 edf
- [ ] 执行 gam.check() 核验基维度 k 是否充足以及平滑项间共曲线性 (concurvity)
- [ ] 绘图展示 95% 置信带并在 X 轴叠加数据分布地毯图 (rug plot) 标明尾部稀疏区

**顶刊范例 (Verified Exemplars)**
- **JAMA otolaryngology-- head & neck surgery (2020)** — 合并HCHS与NHANES 6451人，用多变量GAM揭示亚临床听力损失与认知下降的连续曲线  
  *Association of Subclinical Hearing Loss With Cognitive Performance.* (DOI: `10.1001/jamaoto.2019.3375` | PMID: `31725853` | PMCID: `PMC6865840`)
- **JAMA surgery (2017)** — 3844例重型颅脑损伤院前库用GAM无需预设截断点检验收缩压低血压阈值与院内死亡  
  *Mortality and Prehospital Blood Pressure in Patients With Major Traumatic Brain Injury: Implications for the Hypotension Threshold.* (DOI: `10.1001/jamasurg.2016.4686` | PMID: `27926759` | PMCID: `PMC5637731`)
- **Diabetes care (2018)** — 杜克EHR 43万手术队列用GAM刻画心脏术后血糖与30天死亡的显著U形非线性关系  
  *Effect of A1C and Glucose on Postoperative Mortality in Noncardiac and Cardiac Surgeries.* (DOI: `10.2337/dc17-2232` | PMID: `29440113`)

---

## M6-10 · 降维与表型分型 — 降维与无监督表型分型 (PCA / 因子 / LPA)

- **English Name**: Dimensionality Reduction & Phenotyping (PCA / Factor / LPA)  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Principal component analysis, PCA, Factor analysis, Latent profile analysis, LPA, 主成分分析, 潜在剖面分析

**一句话定位**: 将高度共线的多维生化/症状/组学指标压缩为综合维度，或按剖面特征识别临床异质亚型。
**新手小情景 (Beginner Scenario)**: 【情景】你手头有心衰或长新冠患者的 40 项炎症蛋白、肺功能和症状评分，两两强相关，直接全塞进回归会共线性爆炸，而且同一病名下其实藏着不同临床亚群。【为什么用】单看某一个指标容易只见树木不见森林，硬拍脑袋按经验分组又缺客观依据。【有啥用】PCA/因子分析把 40 个强相关指标提炼成 3–5 个互不相关的综合维度；潜在剖面分析（LPA）则像“临床分诊仪”，依据连续特征自动识别出几种稳定亚型，再看各亚型的预后与治疗反应差异。

**何时使用 (When to Use)**
- 几十项连续生物标志物或症状高度共线需提炼综合得分
- 探索异质性综合征(如HFpEF/长新冠/MS)的潜在临床亚型
- 先无监督压缩维度或分型再关联下游生存结局与治疗反应

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 潜类别增长轨迹 (GBTM/LCMM) | GBTM/LCMM 聚的是跨时间纵向演变轨迹；PCA/LPA 聚焦基线或横截面多变量共变与剖面亚型 |
| LASSO 惩罚回归 | LASSO 是以结局为导向的有监督筛选；PCA/LPA 为无监督结构发现，不偷看结局标签 |

**失效红线 (Failure Red Lines)**
- 量纲悬殊的连续变量未先标准化(Z-score)跑PCA被大方差项主导
- LPA仅凭BIC盲目选出占比<3%的碎片亚类且未做外部队列或临床效度验证
- 含强结局泄漏的半监督特征塞入无监督分型后再检验亚型预后差异

**顶刊创新组合**: PCA/因子降维炎症蛋白组 + 因果中介分析拆解合并症致病通路 · LPA 识别基线表型亚群 + 独立外部队列验证 + 治疗交互效应检验

**检索分面**: outcome=`continuous, binary, time_to_event` | exposure=`trajectory_latent, mixture_compositional` | pain_point=`mixture_collinearity, prediction_validation`
**适配数据库**: UKB, EHR, NHANES, Registry, MIMIC, Multi-Cohort

**数据前提**
- 连续变量先处理偏态变换、极端离群值与缺失值，并统一做 Z-score 标准化
- 明确区分特征维降维（PCA/EFA）与个体维聚类分型（LPA/高斯混合模型）目标

**核心工具包**: R: `stats, mclust` | Stata: `pca, factor, gsem`

**R 最小可运行骨架**
```r
library(stats)
library(mclust)
set.seed(610); n <- 300
grp <- sample(1:3, n, replace = TRUE, prob = c(0.4, 0.35, 0.25))
X <- cbind(
  f1 = rnorm(n, mean = c(-1, 0.2, 1.5)[grp], sd = 0.7),
  f2 = rnorm(n, mean = c(-0.8, 1.0, -0.5)[grp], sd = 0.7),
  f3 = rnorm(n, mean = c(0.5, -0.7, 1.2)[grp], sd = 0.8),
  f4 = rnorm(n, mean = c(-0.4, 0.4, 0.9)[grp], sd = 0.8)
)
X_sc <- scale(X)
pca_fit <- prcomp(X_sc, center = FALSE, scale. = FALSE)
lpa_fit <- Mclust(X_sc, G = 2:5)
cat(sprintf('PC1-2 Var=%.1f%% | Best LPA G=%d (BIC=%.1f)\n',
            100 * sum(summary(pca_fit)$importance[2, 1:2]), lpa_fit$G, max(lpa_fit$BIC, na.rm = TRUE)))
```

**Stata 代码骨架**
```stata
pca f1 f2 f3 f4, components(2)
predict pc1 pc2, score
* Latent profile analysis via finite-mixture Gaussian gsem
gsem (f1 f2 f3 f4 <- _cons), lclass(C 3)
estat lcprob
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] PCA/因子分析报告标准化方式、方差解释比例、载荷矩阵及旋转法（如 Varimax/Promax）
- [ ] LPA 报告 K=1..6 备选模型的 BIC、Entropy（建议 >0.80）、BLRT 检验及最小类占比
- [ ] 说明无监督表型在独立外部队列或临床预后/影像特征上的生物学可复现性

**顶刊范例 (Verified Exemplars)**
- **Circulation (2020)** — PROMIS-HFpEF队列用PCA降维47种炎症蛋白并外部验证，联合中介阐明炎症通路  
  *Proteomic Evaluation of the Comorbidity-Inflammation Paradigm in Heart Failure With Preserved Ejection Fraction: Results From the PROMIS-HFpEF Study.* (DOI: `10.1161/circulationaha.120.045810` | PMID: `33034202` | PMCID: `PMC7686082`)
- **JAMA neurology (2021)** — 8中心1212例多发性硬化患者用LPA基于认知Z分识别5类认知表型并关联脑MRI特征  
  *Identifying the Distinct Cognitive Phenotypes in Multiple Sclerosis.* (DOI: `10.1001/jamaneurol.2020.4920` | PMID: `33393981` | PMCID: `PMC7783596`)
- **EClinicalMedicine (2023)** — 5国前瞻性ORCHESTRA队列1796例患者用PCA无监督分型界定4类长新冠临床表型  
  *Clinical phenotypes and quality of life to define post-COVID-19 syndrome: a cluster analysis of the multinational, prospective ORCHESTRA cohort.* (DOI: `10.1016/j.eclinm.2023.102107` | PMID: `37654668` | PMCID: `PMC10466236`)

---
