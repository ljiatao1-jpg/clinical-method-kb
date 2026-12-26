# M1 · 基础结局与效应建模 (Basic Outcome & Effect Modeling)

> **Track**: Main Track | **卡片数**: 6（已填充核心卡 6 / 待补范例 0）
> **定位说明**: 依据结局变量分布、事件率与分离特征选择正确的回归族与效应尺度。

---

## M1-01 · Logistic/Firth — Logistic 回归与 Firth 惩罚回归

- **English Name**: Logistic & Firth Penalized Regression  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: Firth logistic regression, penalized likelihood logistic, 完全分离回归

**一句话定位**: 建模二分类结局比值比，样本稀疏或完全分离时用 Firth 惩罚消偏。
**新手小情景 (Beginner Scenario)**: 【情景】你想研究某罕见基因突变会不会增加术后死亡（只有“死/活”两种结局），但突变组 40 人里恰好全活或仅死 1–2 人。【为什么用】遇到样本小、某组事件极少时，普通 Logistic 回归会出现“完全分离”，算出来的 OR 直接飙到几百万或报错不收敛。【有啥用】Firth 惩罚 Logistic 会在似然函数里加温和惩罚项，让罕见事件也能算出稳定、有限的 OR 和 95%CI，不再被零单元格卡死。

**何时使用 (When to Use)**
- 横断面或固定随访二分类结局估计OR
- 罕见事件或分层出现零单元格导致分离
- 低EPV条件下防止极大似然系数爆炸

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 标准 MLE Logistic | 遇完全分离时系数发散至无穷，Firth 惩罚可有限收敛 |
| Modified Poisson | 高发病率(>10%)需直接估 RR 时选 Modified Poisson |
| 精确 Logistic | 多连续协变量时计算开销大，Firth 扩展性更好 |

**失效红线 (Failure Red Lines)**
- 结局发生率>10%仍将OR误读为相对风险RR
- 出现准完全分离仍直接汇报极大似然无穷大OR
- 连续变量未经样条或线性检验直接粗暴二分

**顶刊创新组合**: Firth Logistic + Bootstrap 校准 · Firth 敏感性分析 + 标准 Cox/Logistic 主模型

**检索分面**: outcome=`binary` | exposure=`binary_treatment, continuous_nonlinear, categorical_ordinal` | pain_point=`effect_scale_interpretation, confounding_selection`
**适配数据库**: UKB, NHANES, EHR, Registry

**数据前提**
- 二分类结局定义明确且各观测相互独立（或已处理聚类）
- 使用 Firth 惩罚时仍需保证核心暴露组有一定事件支撑并报告剖面似然置信区间

**核心工具包**: R: `logistf, stats` | Stata: `logit, firthlogit`

**R 最小可运行骨架**
```r
library(logistf)
set.seed(42)
n <- 200
x <- rbinom(n, 1, 0.25)
age <- rnorm(n, 60, 8)
y <- ifelse(x == 1 & age > 62, 1L, rbinom(n, 1, 0.04))
df <- data.frame(y = y, x = x, age = age)
fit <- logistf(y ~ x + age, data = df)
summary(fit)
exp(cbind(OR = coef(fit), confint(fit)))
```

**Stata 代码骨架**
```stata
firthlogit y i.x age, or
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 汇报事件数/总样本量及每个预测变量的事件数 (EPV)
- [ ] 发生分离或零单元格时说明采用 Firth 惩罚似然及 profile penalized likelihood CI
- [ ] 明确区分比值比 (OR) 与风险比 (RR)，避免将常见结局 OR 解读为风险倍数

**顶刊范例 (Verified Exemplars)**
- **Statistics in medicine (2002)** — 奠定 Firth 惩罚似然解决 Logistic 完全分离与小样本偏倚的标准方案。  
  *A solution to the problem of separation in logistic regression* (DOI: `10.1002/sim.1047` | PMID: `12210625`)
- **American journal of epidemiology (2007)** — 模拟证明 EPV 5-9 时常规 Logistic 与 Cox 在混杂控制下仍可维持可用覆盖率。  
  *Relaxing the rule of ten events per variable in logistic and Cox regression* (DOI: `10.1093/aje/kwk052` | PMID: `17182981`)
- **JAMA (2025)** — JAMA 队列在全外显子稀疏变异血栓分析中应用 Firth 惩罚 Logistic 回归。  
  *Population-Scale Studies of Protein S Abnormalities and Thrombosis* (DOI: `10.1001/jama.2025.0155` | PMID: `40029645` | PMCID: `PMC11877412`)
- **The Journal of dermatology (2026)** — 罕见自身免疫大疱病队列中用 Firth 惩罚似然敏感性分析验证稳健性。  
  *Dipeptidyl Peptidase-4 Inhibitor Use and Risk of Pemphigus Vulgaris and Foliaceus: A Retrospective Cohort Study Using Databases of the Korea National Health Insurance Claims and the National Health Screening Examination* (DOI: `10.1111/1346-8138.70419` | PMID: `42487263` | PMCID: `PMC13646859`)

---

## M1-02 · 效应尺度 OR/RR/RD — 效应尺度选择 (OR/RR/HR/RD)

- **English Name**: Effect Measure Scale (OR/RR/HR/RD)  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: Risk Difference, Non-collapsibility, 效应尺度选择, Odds ratio, Hazard ratio, Relative risk, Risk ratio, Incidence rate ratio, 比值比, 风险比, 相对风险

**一句话定位**: 常见结局用修正 Poisson 估 RR，并补报绝对风险差 RD 避免 OR 放大与非折叠性误判。
**新手小情景 (Beginner Scenario)**: 【情景】你在体检人群里看肥胖与脂肪肝的关系，脂肪肝患病率高达 35%，普通 Logistic 算出来 OR=3.0，新手很容易写成“胖人得脂肪肝风险是 3 倍”。【为什么用】当疾病很常见（>10%）时，比值比 OR 会严重夸大真实的风险倍数（真实 RR 可能只有 1.8），而且光报倍数看不出人群里实际多病了多少人。【有啥用】正确选效应尺度让你在高发结局时改报 RR，再补上绝对风险差 RD（如每百人多发病 15 例），审稿人和临床医生一眼就能判断实际收益多大。

**何时使用 (When to Use)**
- 二分类结局发生率>10%需直接报告相对风险RR
- 需要同时给出相对效应与绝对风险差RD/NNT
- 跨模型比较需规避OR/HR非折叠性混淆

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 标准 Logistic (OR) | 常见结局下 OR 显著偏离 RR 且具非折叠性，不可直接等同风险比 |
| Log-Binomial 回归 | 直接估计 RR 但极易不收敛，修正 Poisson 配稳健方差更稳定 |
| 边际 G-计算 / 标准化 | 可在同一模型同时输出边际 RR 与绝对风险差 RD |

**失效红线 (Failure Red Lines)**
- 发生率>10%的常见结局直接把OR写成风险增加倍数
- 不报绝对风险差RD只报相对指标误导临床重要性
- 用Zhang-Yu旧公式粗暴转换调整后OR导致CI失真

**顶刊创新组合**: Modified Poisson (RR) + 边际风险差 RD · IPTW 权重 + 稳健泊松模型输出边际 RR/RD

**检索分面**: outcome=`binary, time_to_event` | exposure=`binary_treatment, categorical_ordinal` | pain_point=`effect_scale_interpretation, confounding_selection`
**适配数据库**: UKB, NHANES, CHARLS, EHR, Registry

**数据前提**
- 固定随访窗口或横断面二分类结局完整记录
- 修正 Poisson 回归必须搭配稳健三明治方差 (HC0/HC3) 纠正方差过估

**核心工具包**: R: `sandwich, lmtest, stats` | Stata: `glm, margins`

**R 最小可运行骨架**
```r
library(sandwich)
library(lmtest)
set.seed(42)
n <- 300
age <- rnorm(n, 55, 10)
trt <- rbinom(n, 1, plogis(-0.5 + 0.03 * (age - 55)))
p <- plogis(-1.0 + 0.6 * trt + 0.04 * (age - 55))
y <- rbinom(n, 1, p)
df <- data.frame(y = y, trt = trt, age = age)
fit_pois <- glm(y ~ trt + age, family = poisson(link = "log"), data = df)
ct <- coeftest(fit_pois, vcov = vcovHC(fit_pois, type = "HC0"))
rr <- exp(ct["trt", "Estimate"])
ci <- exp(ct["trt", "Estimate"] + c(-1.96, 1.96) * ct["trt", "Std. Error"])
fit_logit <- glm(y ~ trt + age, family = binomial(), data = df)
df1 <- transform(df, trt = 1); df0 <- transform(df, trt = 0)
rd <- mean(predict(fit_logit, df1, type = "response") - predict(fit_logit, df0, type = "response"))
cat(sprintf("Modified Poisson RR=%.3f (95%% CI %.3f-%.3f), Marginal RD=%.3f\n", rr, ci[1], ci[2], rd))
```

**Stata 代码骨架**
```stata
glm y i.trt age, family(poisson) link(log) vce(robust) eform
logit y i.trt age
margins, dydx(trt)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 报告结局基线发生率，>10% 时避免直接以 OR 代表 RR
- [ ] 使用 Modified Poisson 时明确注明采用稳健三明治标准误 (sandwich/HC0)
- [ ] 同步提供绝对风险差 (RD) 或某时间点绝对风险以支撑临床获益判断

**顶刊范例 (Verified Exemplars)**
- **American journal of epidemiology (2004)** — 提出 Modified Poisson 配稳健三明治方差直接估计常见二分类结局 RR。  
  *A modified poisson regression approach to prospective studies with binary data* (DOI: `10.1093/aje/kwh090` | PMID: `15033648`)
- **JAMA (1998)** — 系统剖析常见结局中 OR 偏离 RR 的机制及误读陷阱（警示校正公式局限）。  
  *What's the relative risk? A method of correcting the odds ratio in cohort studies of common outcomes* (DOI: `10.1001/jama.280.19.1690` | PMID: `9832001`)
- **American journal of epidemiology (2026)** — 2026 AJE 孕产结局队列采用修正 Poisson 回归并同步估计交互与风险比。  
  *Migraine, comorbidity, and risks of severe maternal and neonatal morbidity or mortality: a population-based cohort study* (DOI: `10.1093/aje/kwag008` | PMID: `41536223` | PMCID: `PMC13343373`)
- **BMC nephrology (2026)** — 肾移植后糖尿病队列明确阐明高发病率下选用修正 Poisson + 稳健方差估 PR/RR 的理由。  
  *Post-transplant diabetes mellitus in Sudanese kidney transplant recipients: determinants and clinical outcomes from a retrospective cohort study* (DOI: `10.1186/s12882-026-05184-6` | PMID: `42399787` | PMCID: `PMC13621729`)

---

## M1-03 · Poisson/Log-Bin — 修正 Poisson 与对数二项回归

- **English Name**: Modified Poisson & Log-Binomial  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Modified Poisson, Modified Poisson regression, Log-binomial regression, 修正 Poisson 回归, 对数二项模型, 患病率比 PR 回归

**一句话定位**: 常见二分类横断面或定长队列直接估计患病率比 PR 或风险比 RR。
**新手小情景 (Beginner Scenario)**: 【情景】你用 NHANES 横断面调查分析高盐饮食与高血压（患病率 38%）的关系，想直接汇报“高血压患病风险高出多少倍”（PR/RR），而不是容易被误解的 OR。【为什么用】如果强行用对数二项回归估 RR，多变量时软件经常报错不收敛；用 Logistic 又只会给被夸大的 OR。【有啥用】修正 Poisson（Poisson 回归配稳健三明治方差）几乎总能稳定收敛，直接给你无偏的患病率比 PR 或风险比 RR 以及靠谱的 95%CI。

**何时使用 (When to Use)**
- 结局发生率高于10%的横断面或固定随访研究
- Log-binomial 不收敛时改用修正 Poisson
- 需直接向临床汇报 RR/PR 而非 OR

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| Logistic 回归 | Logistic 估 OR，常见结局下会高估 RR |
| Cox 等时回归 | 赋常数随访时间 Cox 也可估 PR，修正 Poisson 更简洁 |

**失效红线 (Failure Red Lines)**
- Log-binomial未收敛强行取截断迭代结果
- 使用Poisson回归却漏掉稳健方差导致CI过宽
- 存在不等随访删失仍强行用二分类RR模型

**顶刊创新组合**: 修正 Poisson + 聚类稳健方差估常见结局 PR/RR · 修正 Poisson 与对数二项互验收敛与置信区间

**检索分面**: outcome=`binary` | exposure=`binary_treatment, categorical_ordinal` | pain_point=`effect_scale_interpretation`
**适配数据库**: NHANES, UKB, CHARLS, HRS, Claims, EHR

**数据前提**
- 二分类结局 (0/1) 且横断面或定长随访无显著删失
- 结局患病率或发生率 >10% 时优先直接估 PR/RR

**核心工具包**: R: `sandwich, lmtest` | Stata: `glm, poisson`

**R 最小可运行骨架**
```r
library(sandwich); library(lmtest)
set.seed(103); n <- 400
x <- rbinom(n, 1, 0.4); age <- rnorm(n, 60, 8)
p <- plogis(-0.8 + 0.6 * x + 0.02 * (age - 60))
dat <- data.frame(y = rbinom(n, 1, p), x = x, age = age)
fit <- glm(y ~ x + age, family = poisson(link = 'log'), data = dat)
res <- coeftest(fit, vcov. = vcovHC(fit, type = 'HC0'))
rr <- exp(res['x', 1]); ci <- exp(res['x', 1] + c(-1.96, 1.96) * res['x', 2])
cat(sprintf('Modified Poisson RR=%.2f (95%%CI %.2f-%.2f)\n', rr, ci[1], ci[2]))
```

**Stata 代码骨架**
```stata
glm y i.x age, family(poisson) link(log) vce(robust) eform
* 敏感性对照对数二项: glm y i.x age, family(binomial) link(log) eform
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 明确声明采用 Huber-White 稳健三明治方差校正 Poisson 过估标准误
- [ ] 结局患病率 >10% 时避免直接用 Logistic OR 替代 RR/PR 解读
- [ ] 核查预测概率是否越界 (>1)，并在敏感性分析与对数二项互验

**顶刊范例 (Verified Exemplars)**
- **The Lancet. Global health (2022)** — 多国新生儿队列用修正 Poisson 直接估常见败血症风险比 RR  
  *Neonatal sepsis and mortality in low-income and middle-income countries from a facility-based birth cohort: an international multisite prospective observational study.* (DOI: `10.1016/s2214-109x(22)00043-2` | PMID: `35427523` | PMCID: `PMC9023753`)
- **JAMA internal medicine (2024)** — 孕期降糖药多国队列用对数二项回归估先天畸形相对风险 RR  
  *Safety of GLP-1 Receptor Agonists and Other Second-Line Antidiabetics in Early Pregnancy.* (DOI: `10.1001/jamainternmed.2023.6663` | PMID: `38079178` | PMCID: `PMC10714281`)
- **American journal of epidemiology (2025)** — AJE 方法学研究对比修正 Poisson 与对数二项在常见结局的优劣  
  *Choosing between modified Poisson and log-binomial regression: evidence for the superiority of modified Poisson regression under heterogeneous risk ratios.* (DOI: `10.1093/aje/kwaf232` | PMID: `41111260`)

---

## M1-04 · 线性回归与 GLM — OLS 线性回归与广义线性模型

- **English Name**: OLS Linear & GLM Link Families  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Linear regression, OLS, Generalized linear model, Gamma GLM, 线性回归, 对数正态回归

**一句话定位**: 依据连续结局偏态、异方差及非负约束选择 OLS 或 Gamma-Log 等 GLM 族。
**新手小情景 (Beginner Scenario)**: 【情景】你要比较微创和开腹手术的住院总费用或住院天数，数据全是正数，大多数人花 2 万、极少数并发重症花 40 万，分布拖着一条很长的右尾。【为什么用】直接套普通线性回归（OLS），极端高值会把回归线拽偏，甚至预测出“负费用”，而且残差不服从正态和方差齐性假设。【有啥用】广义线性模型（如 Gamma 分布加对数连接）能按数据真实偏态分布拟合，直接算出两组费用的真实均数比（如微创便宜 18%），预测值永远合理为正。

**何时使用 (When to Use)**
- 连续结局近似正态且残差齐方差时用 OLS
- 医疗费用/住院天数等右偏正值选 Gamma-log GLM
- 对数变换后需还原原始尺度差值时改用 GLM

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 分位数回归 | OLS/GLM 建模条件均值，分位数回归建模中位数/分位点 |
| LMM 混合效应 | 单次基线结局选 GLM，多波重复测量选 LMM |

**失效红线 (Failure Red Lines)**
- 右偏费用数据直接对Y取log再反变换未做smearing校正
- 忽略异方差直接汇报常规OLS标准误
- 把有序评分当连续线性且未做非线性检验

**顶刊创新组合**: Gamma-Log GLM + 边际平均费用差 (Margins) · 两部模型 (Logistic + Gamma GLM) 处理含零医疗费用

**检索分面**: outcome=`continuous` | exposure=`binary_treatment, continuous_nonlinear, categorical_ordinal` | pain_point=`effect_scale_interpretation, non_linearity_threshold`
**适配数据库**: Medicare, Claims, EHR, HRS, CHARLS

**数据前提**
- 连续型结局并核查分布偏态、非负约束及异方差结构
- 医疗费用含大量零值时需拆分为两部模型 (Two-Part Model)

**核心工具包**: R: `sandwich, lmtest` | Stata: `glm, margins`

**R 最小可运行骨架**
```r
library(sandwich); library(lmtest)
set.seed(104); n <- 300
trt <- rbinom(n, 1, 0.5); age <- rnorm(n, 65, 9)
mu <- exp(9.2 - 0.22 * trt + 0.015 * (age - 65))
cost <- rgamma(n, shape = 3, scale = mu / 3)
dat <- data.frame(cost = cost, trt = trt, age = age)
fit <- glm(cost ~ trt + age, family = Gamma(link = 'log'), data = dat)
res <- coeftest(fit, vcov. = vcovHC(fit, type = 'HC3'))
cat(sprintf('Cost ratio=%.3f, p=%.4f\n', exp(res['trt', 1]), res['trt', 4]))
```

**Stata 代码骨架**
```stata
glm cost i.trt age, family(gamma) link(log) vce(robust) eform
margins trt, post
lincom _b[1.trt] - _b[0.trt]
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 通过 Modified Park 检验与 Pregibon Link 检验论证分布族与连接函数选择
- [ ] 对数连接下同时报告费用比值 (exp(beta)) 与原尺度边际绝对差额
- [ ] 存在大量零费用时明确区分两部模型与单阶段正费用模型

**顶刊范例 (Verified Exemplars)**
- **Clinical infectious diseases : an official publication of the Infectious Diseases Society of America (2019)** — 全国住院队列联合 GLM 评估菌血症住院时长与校正医疗费用  
  *Methicillin-susceptible and Methicillin-resistant Staphylococcus aureus Bacteremia: Nationwide Estimates of 30-Day Readmission, In-hospital Mortality, Length of Stay, and Cost in the United States.* (DOI: `10.1093/cid/ciz123` | PMID: `30753447`)
- **BMC medicine (2018)** — 高危阿片处方队列用 GLM 建模严重右偏的医疗资源消耗与费用  
  *Healthcare costs and utilization associated with high-risk prescription opioid use: a retrospective cohort study.* (DOI: `10.1186/s12916-018-1058-y` | PMID: `29764482` | PMCID: `PMC5954462`)
- **Journal of the American Heart Association (2016)** — 全国代表性队列估中高强度体力活动对心血管医疗费用的边际节约  
  *Economic Impact of Moderate-Vigorous Physical Activity Among Those With and Without Established Cardiovascular Disease: 2012 Medical Expenditure Panel Survey.* (DOI: `10.1161/jaha.116.003614` | PMID: `27604455` | PMCID: `PMC5079024`)

---

## M1-05 · 负二项/过散计数 — 负二项与零膨胀计数回归

- **English Name**: Negative Binomial & Zero-Inflated Counts  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Negative binomial regression, Zero-inflated regression, Zero-inflated Poisson, 负二项回归, 零膨胀回归, 过离散计数模型, 人时率比 IRR

**一句话定位**: 处理住院次数、急性加重等方差远超均值的过离散及过多零值计数结局。
**新手小情景 (Beginner Scenario)**: 【情景】你想看吸入激素能不能减少慢阻肺患者 1 年内的急性加重住院次数，数据里一半人全年 0 次住院，少数重病人反复住了 6–8 次。【为什么用】普通 Poisson 计数回归硬性要求“均值等于方差”，但真实临床计数往往方差远大于均值（过离散）且 0 特别多，硬跑会让 P 值虚小、出现假阳性。【有啥用】负二项或零膨胀回归允许个体间发病率有差异并单独刻画“压根不发病的人”，准确算出每年的发作率比 IRR，防止把偶然波动当真疗效。

**何时使用 (When to Use)**
- 计数结局方差显著大于均值（过离散检验显著）
- 存在结构性零值与随机零值混合时考虑 ZIP/ZINB
- 需引入 log(person-time) offset 估计发病率比 IRR

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 标准 Poisson 回归 | Poisson 假定均值等于方差，过离散时严重低估 SE |
| Andersen-Gill 复发模型 | 仅看总次数选负二项，关注复发时间间隔选 AG |

**失效红线 (Failure Red Lines)**
- 漏加 log(随访人时) offset 导致暴露组与对照组时间不可比
- 未做 Vuong/过离散检验盲目套用零膨胀模型
- 将高度右偏住院次数强行线性回归

**顶刊创新组合**: 负二项回归 + offset(log(人时)) 估年化加重率比 · 负二项障碍/零膨胀模型处理大量零住院计数

**检索分面**: outcome=`count_rate` | exposure=`binary_treatment, continuous_nonlinear` | pain_point=`effect_scale_interpretation, confounding_selection`
**适配数据库**: Claims, EHR, Registry, Medicare, CPRD

**数据前提**
- 非负整数计数结局及每个体对应的观察暴露人时 (offset)
- 预先检验过离散参数 (方差显著大于均值) 与零值过量比例

**核心工具包**: R: `MASS, pscl` | Stata: `nbreg, zinb`

**R 最小可运行骨架**
```r
library(MASS)
set.seed(105); n <- 350
trt <- rbinom(n, 1, 0.5); fu <- runif(n, 0.5, 3)
mu <- fu * exp(0.2 - 0.35 * trt)
events <- rnegbin(n, mu = mu, theta = 1.2)
dat <- data.frame(events = events, trt = trt, fu = fu)
fit <- glm.nb(events ~ trt + offset(log(fu)), data = dat)
ci <- exp(confint.default(fit)['trt', ])
cat(sprintf('NB IRR=%.2f (95%%CI %.2f-%.2f)\n', exp(coef(fit)['trt']), ci[1], ci[2]))
```

**Stata 代码骨架**
```stata
nbreg events i.trt, exposure(fu) irr vce(robust)
* 零值过多时对照零膨胀: zinb events i.trt, inflate(i.trt) exposure(fu) irr
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 汇报过离散检验 (dispersion alpha / 似然比检验) 证明优于标准 Poisson
- [ ] 随访时长不等时必须纳入 offset(log(随访时间)) 报率比 IRR
- [ ] 零值比例过高时对比负二项、零膨胀 (ZINB) 与障碍模型 (Hurdle) 的 AIC/BIC

**顶刊范例 (Verified Exemplars)**
- **American journal of respiratory and critical care medicine (2026)** — EMBARC 登记队列用负二项回归评估 5 年支气管扩张反复加重率  
  *The frequent exacerbator phenotype in bronchiectasis revisited: data from EMBARC registry.* (DOI: `10.1093/ajrccm/aamag297` | PMID: `42348458` | PMCID: `PMC13519352`)
- **Hepatology communications (2026)** — 肝硬化失代偿队列用负二项障碍模型建模院外存活天数计数分布  
  *Clinical and patient-reported predictors of days alive and out of hospital in decompensated cirrhosis.* (DOI: `10.1097/hc9.0000000000001057` | PMID: `42878583` | PMCID: `PMC13668299`)
- **Heart & lung : the journal of critical care (2026)** — COPD 急性加重队列联用负二项与多分类回归评估早期再入院计数  
  *Holter-detected arrhythmias and early readmission risk in acute exacerbations of COPD.* (DOI: `10.1016/j.hrtlng.2026.102888` | PMID: `42442256`)

---

## M1-06 · 有序/多分类回归 — 有序 Logistic 与多分类回归

- **English Name**: Ordinal & Multinomial Logistic  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Proportional odds model, 多项 Logistic 回归, 累积比值比

**一句话定位**: 分别处理具等级顺序的临床结局 (mRS/分期) 与无序多分类临床分型。
**新手小情景 (Beginner Scenario)**: 【情景】你评估急性卒中溶栓 90 天后的神经功能恢复，结局是改良 Rankin 量表 0–6 分（0 分完全正常，6 分死亡），是有明确轻重顺序的多分类。【为什么用】如果粗暴切成“好/坏”两类跑 Logistic，会白白扔掉从重残变轻残的大量临床信息；当连续数字跑线性回归又假设每差 1 分临床意义一样。【有啥用】有序 Logistic 回归能保留全部等级梯度，用更少样本检出真实功能改善（算出向更佳结局移动的共同 OR），多分类结局无顺序时则用无序多分类回归。

**何时使用 (When to Use)**
- 有序等级结局(如mRS 0-6)优先评估比例优势有序回归
- 平行线假定不成立时改用部分比例优势或广义有序模型
- 无序多类别结局(如死亡/复发/缓解亚型)用多项Logistic

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 二分切点 Logistic | 强行二分有序量表损失统计效能，有序回归保留全序信息 |
| 竞争风险模型 | 含时间随访与删失的多结局应选竞争风险而非静态多项回归 |

**失效红线 (Failure Red Lines)**
- 未检验平行线/比例优势假定直接套用有序 Logistic
- 样本稀疏类别合并不足导致多项模型系数发散
- 忽视纵向聚类直接做静态多分类回归

**顶刊创新组合**: 有序 Logistic 移位分析 (Shift Analysis) + 比例优势检验 · 倾向评分加权有序 Logistic 回归控制真实世界混杂

**检索分面**: outcome=`binary` | exposure=`binary_treatment, categorical_ordinal` | pain_point=`effect_scale_interpretation`
**适配数据库**: Registry, EHR, Claims, Multi-Cohort

**数据前提**
- 具备明确单调等级顺序的临床评分 (如 mRS 0-6、WHO 重症分级)
- 需检验比例优势假定 (Brant 检验) 确认各切点 OR 方向一致

**核心工具包**: R: `MASS, nnet` | Stata: `ologit, mlogit`

**R 最小可运行骨架**
```r
library(MASS); library(nnet)
set.seed(106); n <- 360
trt <- rbinom(n, 1, 0.5); age <- rnorm(n, 68, 10)
lat <- -0.6 * trt + 0.04 * (age - 68) + rlogis(n)
mrs <- ordered(cut(lat, breaks = c(-Inf, -1.2, -0.2, 0.8, 1.8, Inf), labels = 0:4))
dat <- data.frame(mrs = mrs, trt = trt, age = age)
fit_ord <- polr(mrs ~ trt + age, data = dat, Hess = TRUE)
cat(sprintf('Common OR=%.2f\n', exp(coef(fit_ord)['trt'])))
```

**Stata 代码骨架**
```stata
ologit mrs i.trt age, or
brant, detail
* 比例优势违背或无序结局时改用: mlogit outcome i.trt age, rrr
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 报告比例优势假定检验结果 (如 Brant 检验)，违背时改部分比例优势模型
- [ ] 明确注明共同比值比 (cOR) 指向“更好功能”还是“更差结局”避免方向误读
- [ ] 同步提供关键二分切点 (如 mRS 0-2) 的敏感性分析便于临床对照

**顶刊范例 (Verified Exemplars)**
- **BMJ (Clinical research ed.) (2022)** — BMJ 住院队列用比例优势有序模型对比不同新冠毒株 WHO 重症分级  
  *Clinical severity of, and effectiveness of mRNA vaccines against, covid-19 from omicron, delta, and alpha SARS-CoV-2 variants in the United States: prospective observational study.* (DOI: `10.1136/bmj-2021-069761` | PMID: `35264324` | PMCID: `PMC8905308`)
- **Lancet (London, England) (2022)** — Lancet 卒中取栓汇总分析以 90 天 mRS 等级位移有序回归作主分析  
  *Thrombectomy for anterior circulation stroke beyond 6 h from time last known well (AURORA): a systematic review and individual patient data meta-analysis.* (DOI: `10.1016/s0140-6736(21)01341-6` | PMID: `34774198`)
- **Annals of neurology (2021)** — 多发性硬化队列用倾向评分加权有序 Logistic 评估重症分级风险  
  *Disease-Modifying Therapies and Coronavirus Disease 2019 Severity in Multiple Sclerosis.* (DOI: `10.1002/ana.26028` | PMID: `33480077` | PMCID: `PMC8013440`)

---
