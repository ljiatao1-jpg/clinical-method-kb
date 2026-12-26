# S3 · 数据库特有偏倚防护 (Database-Specific Bias Prevention)

> **Track**: Side Track | **卡片数**: 4（已填充核心卡 4 / 待补范例 0）
> **定位说明**: 防范永生时间、就医频率检出偏倚、UKB 健康志愿者选择偏倚及联邦分析平台限制。

---

## S3-01 · 永生时间防护 — 永生时间偏倚防护 (Immortal Time Bias)

- **English Name**: Immortal Time Bias Prevention  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Immortal time bias, Time-zero misalignment, 永生时间偏倚
- **Pitfall Stage**: `数据库偏倚`

> **问题 (Problem)**: 在治疗暴露由T0之后才满足的条件决定时，将满足前的“必活等待期”错误划归暴露组人时，制造虚假的惊人保护效应。
> **解法 (Solution)**: 严格执行资格判定、治疗分配与随访起点 T0 三点同日对齐；若暴露发生在未来窗口则采用时依暴露、Landmark 或 CCW。

**一句话定位**: 在设计层面锁死三时点同日对齐，彻底封堵把“治疗前等待存活期”划归用药组的偏倚。
**新手小情景 (Beginner Scenario)**: 【情景】你用医院病历看“出院后坚持吃他汀满 1 年”能不能降低心梗后死亡率，于是把所有出院病人按“有没有吃满 1 年”分两组，从出院当天开始画生存曲线。【为啥踩坑】要被划进“吃满 1 年组”，病人必须先奇迹般地活着撑过第 1 年——这 1 年里他们死亡率被人为锁死为 0（永生时间），就算吃的是淀粉片也能算出 HR=0.4 的神效。【怎么破】严守“不用未来信息给过去分组”铁律：用时依暴露拆段、Landmark 地标日重起步、或目标试验模拟加克隆-删失-加权（CCW），把每一天人时归到真实暴露状态。

**何时使用 (When to Use)**
- 研究住院后择期启动药物、移植或手术对长期生存的影响
- 依据随访期间累计剂量/疗程天数反推基线分组
- 观察到临床上违背常理的极强保护性 HR (<0.50)

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 事后在讨论段口头承认局限 | 永生时间属于根本性设计方向错误，无法靠多变量调整或讨论段补救 |
| 简单排除延迟启药者 | 直接剔除延迟者破坏队列代表性，规范做法是时依模型或 CCW |

**失效红线 (Failure Red Lines)**
- 用“整个随访期内是否曾用药”作基线二分类暴露变量
- 要求暴露组必须存活至第2次取药才入组，对照组却从第1次入组起算
- 把多天住院后才出院带药的患者从入院第1天算作用药组

**顶刊创新组合**: 人时精确归属自查 + 时依 Cox / Landmark / CCW 三法交叉核验 · 反面演示“误划永生时间”与“正确对齐 T0”效应量对比

**检索分面**: outcome=`time_to_event` | exposure=`binary_treatment, time_varying` | pain_point=`time_zero_immortal`
**适配数据库**: EHR, Claims, Medicare, CPRD, TriNetX, Registry

**数据前提**
- 严格核对入组日 (T0)、暴露确认日、随访起算日与结局日的时间先后顺序
- 绝不允许用 T0 之后才发生的处方、复查或生存时长来反向定义基线分组

**核心工具包**: R: `survival` | Stata: `stsplit, stcox`

**R 最小可运行骨架**
```r
library(survival)
set.seed(1301); n <- 300
base <- data.frame(id = 1:n, fu = pmax(0.5, rexp(n, 0.15)), ev = rbinom(n, 1, 0.6))
rx_t <- ifelse(runif(n) < 0.5, runif(n, 0.2, 6), NA)
naive_exp <- as.integer(!is.na(rx_t) & rx_t < base$fu)
hr_naive <- exp(coef(coxph(Surv(fu, ev) ~ naive_exp, data = base)))
tv <- tmerge(base, base, id = id, death = event(fu, ev))
tv <- tmerge(tv, data.frame(id = 1:n, rx_t = rx_t), id = id, exp_tv = tdc(rx_t))
hr_tv <- exp(coef(coxph(Surv(tstart, tstop, death) ~ exp_tv, data = tv)))
cat(sprintf('Naive biased HR=%.2f vs Time-dependent HR=%.2f\n', hr_naive, hr_tv))
```

**Stata 代码骨架**
```stata
stset fu, id(id) failure(ev==1)
stsplit post_rx, after(time=rx_t) at(0)
gen exp_tv = (post_rx == 0 & !missing(rx_t))
stcox i.exp_tv
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 逐一核查研究设计图：入组资格、暴露分配与随访零点是否在同一天对齐
- [ ] 凡涉及“服药满 N 个月/达到某累积剂量/治疗有应答”分组，必须改时依模型、Landmark 或 CCW
- [ ] 如发现常规模型算出异常惊人的保护效应 (如 HR < 0.5)，首要排查是否漏入永生人时

**顶刊范例 (Verified Exemplars)**
- **Pharmacoepidemiology and drug safety (2026)** — PDS 剖析心梗后早晚启药目标试验模拟中消除永生时间偏倚的关键方法  
  *Methodological Challenges of Emulating a Target Trial to Assess Effectiveness of Timing of PCSK9 Inhibitor Treatment Initiation Post Myocardial Infarction.* (DOI: `10.1002/pds.70354` | PMID: `41902372` | PMCID: `PMC13031884`)
- **Journal of clinical epidemiology (2025)** — J Clin Epidemiol 用现患新用者设计纠偏乳腺癌二甲双胍队列的永生时间偏倚  
  *Metformin to treat breast cancer: an application of the prevalent new-user design for observational studies with no active comparator.* (DOI: `10.1016/j.jclinepi.2025.111880` | PMID: `40578405`)
- **Pharmacoepidemiology and drug safety (2025)** — PDS 案例研究展示时依暴露队列同步控制永生时间偏倚与残留混杂的实操  
  *Simultaneously Dealing With Immortal Time Bias and Residual Confounding: A Case Study of a High-Dimensional Propensity Score Approach With a Nested Case-Control Framework in Multiple Sclerosis Research.* (DOI: `10.1002/pds.70174` | PMID: `40552744` | PMCID: `PMC12186589`)

---

## S3-02 · 就医频率偏倚 — 就医频率与检测检出偏倚 (Informed Presence)

- **English Name**: Healthcare Utilization & Informed Presence Bias  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Detection bias, Surveillance bias, Informed presence bias, 就医检出偏倚
- **Pitfall Stage**: `数据库偏倚`

> **问题 (Problem)**: 服药组或重病患者因频繁复诊与化验，其隐匿性并发症（如早癌、轻度肾损、结节）被检出的概率远高于普通对照组。
> **解法 (Solution)**: 基线纳入既往一年门诊/住院次数作为代理混杂平衡，要求各组享有相似的常规筛查可及性或以阴性对照结局探测检出差。

**一句话定位**: 平衡基线就医频次并设置常规筛查替代指标，防“查得多所以诊断得多”假关联。
**新手小情景 (Beginner Scenario)**: 【情景】你在 EHR 里比较糖尿病患者与普通人的早期慢性肾病或甲状腺结节检出率，结果发现糖尿病患者查出结节的概率比常人高出好几倍。【为啥踩坑】糖尿病患者因为定期复诊、频繁抽血做超声，体内本来无症状的隐匿病变被顺手查出来的机会远高于三年不去一次医院的对照组（就医频率/检出偏倚）。【怎么破】把入组前 1 年门诊次数、住院次数和检验频次纳入混杂校正，或者挑选同样需要定期复诊的活性对照组，必要时用客观硬终点（如终末期肾病/住院死亡）验证。

**何时使用 (When to Use)**
- EHR 与理赔库中比较主动用药者与未用药者的慢病新发率
- 常规需要积极超声、CT、内镜或常规化验才发现的结局
- 发现用药后极早期(如前3个月)诊断数异常激增

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 仅调整基线年龄与慢性病史 | 同患慢病者就医积极度差异极大，必须显式加入既往就诊与检查频次 |
| 仅限急诊/住院显性事件 | 以严重急诊/急性发作作敏感性终点可剥离门诊筛查带来的检出差异 |

**失效红线 (Failure Red Lines)**
- 对照组连一次常规体检或门诊记录都没有却假定其未患早期肿瘤/高血脂
- 在主动开启某治疗后首月猛增大量偶发诊断却不剔除检测窗
- 漏调基线医疗利用度导致“高就医组处处风险高”

**顶刊创新组合**: 基线医疗利用度 (门诊/住院/检验频次) 纳入 PSM/IPTW 混杂集 · 活性对照 + 硬终点 (住院死亡) 双重核查检出/监测偏倚

**检索分面**: outcome=`binary, time_to_event` | exposure=`binary_treatment` | pain_point=`database_sampling_bias, coding_phenotype_bias`
**适配数据库**: EHR, Claims, TriNetX, CPRD, Medicare

**数据前提**
- 提取入组前 1 年门诊次数、住院天数、急诊次数与关键检验频次作利用度指标
- 核查暴露组与对照组在随访期内的检查/筛查频率是否存在系统性差异

**核心工具包**: R: `survival, dplyr` | Stata: `stcox`

**R 最小可运行骨架**
```r
library(survival); library(dplyr)
set.seed(1302); n <- 400
visits <- rpois(n, 4); trt <- rbinom(n, 1, plogis(-1 + 0.35 * visits))
fu <- rexp(n, 0.1 * exp(0.25 * visits))
dat <- data.frame(fu = fu, ev = rbinom(n, 1, 0.4), trt = trt, visits = visits)
hr_crude <- exp(coef(coxph(Surv(fu, ev) ~ trt, data = dat))['trt'])
hr_adj <- exp(coef(coxph(Surv(fu, ev) ~ trt + visits, data = dat))['trt'])
cat(sprintf('Crude HR=%.2f vs Visit-adjusted HR=%.2f\n', hr_crude, hr_adj))
```

**Stata 代码骨架**
```stata
stset fu, failure(ev==1)
stcox i.trt prior_outpat_visits prior_lab_cnt age
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 在基线 Table 1 报告两组既往门诊、住院及化验频次，并将其纳入混杂控制变量集
- [ ] 避免把随访期内的就诊频次当作普通基线协变量调整 (防中介/对撞偏倚)
- [ ] 对筛查敏感的无症状结局 (如结节/早癌/轻度肾损) 补充客观硬终点或阴性对照验证

**顶刊范例 (Verified Exemplars)**
- **Epidemiology (Cambridge, Mass.) (2026)** — Epidemiology 系统演示 EHR 信息性就诊偏倚产生机制与主流降偏方法  
  *Informed Presence in Electronic Health Record Data: Illustrating Bias and Bias Reduction Approaches in Longitudinal Analyses.* (DOI: `10.1097/ede.0000000000001974` | PMID: `41849238`)
- **JAMA network open (2021)** — JAMA Netw Open 早发结直肠癌生存分析剔除 50 岁筛查切点控制检出偏倚  
  *Analysis of Survival Among Adults With Early-Onset Colorectal Cancer in the National Cancer Database.* (DOI: `10.1001/jamanetworkopen.2021.12539` | PMID: `34132794` | PMCID: `PMC8209612`)
- **Journal of neurology, neurosurgery, and psychiatry (2026)** — JNNP 人群队列系统评估监测偏倚如何制造痴呆与癌症间的假性负相关  
  *Inverse association between dementia and cancer: results of a population-based cohort study.* (DOI: `10.1136/jnnp-2026-338865` | PMID: `43098721`)

---

## S3-03 · 健康志愿者偏倚 — 健康志愿者选择偏倚 (UKB/自愿队列)

- **English Name**: Healthy Volunteer Selection Bias  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Healthy volunteer bias, UK Biobank selection bias, Collider bias, 健康志愿者偏倚
- **Pitfall Stage**: `数据库偏倚`

> **问题 (Problem)**: 如 UK Biobank 应答率仅约 5.5%，受试者整体更健康、高学历且低吸烟率，直接做患病率外推或对撞子采样易致方向扭曲。
> **解法 (Solution)**: 禁止直接用自愿样本估计人群患病率；探索因果暴露关联时使用逆概率参与加权 (IPPW) 或跨全人口登记库 (如 HSE) 校准验证。

**一句话定位**: 识别并校正 UKB 等自愿招募队列的参与选择偏倚及可产生的对撞偏倚。
**新手小情景 (Beginner Scenario)**: 【情景】你在 UK Biobank 50 万人里算完某病患病率，准备写成“英国中老年人该病流行率为 X%”，或者只在“因病住院的 UKB 子集”里分析基因与预后。【为啥踩坑】UKB 应答率只有约 5.5%，愿意参加的人整体学历更高、更少抽烟、更健康（健康志愿者偏倚）；既不能直接外推全国患病率，按住院状态筛选还容易撞上对撞偏倚。【怎么破】避免拿自愿者队列直接报人群绝对患病率；必要时用人口普查权重（IPSW）重加权校正代表性，并在讨论段主动区分“绝对发病率外推受限”与“相对风险关联较稳健”。

**何时使用 (When to Use)**
- 使用UK Biobank及可选二次子集(脑MRI/加速度计)
- 发现已知危险因素(如饮酒/肥胖)出现违背常识的反转
- 需将风险模型从高社会经济志愿者迁移至常规临床人群

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 无校正直接当作全英国代表样本 | UKB 患病率显著低于一般人群，绝不可直接用于估计全国疾病负担 |
| IPPW 逆概率参与加权 | 借助英国全国健康调查(HSE)外推权重校正参与率差异恢复人群代表性 |

**失效红线 (Failure Red Lines)**
- 用UKB基线疾病占比直接宣称“英国成年人患病率为X%”
- 仅在参与可选心理问卷或MRI子集的人群跑MR而不校正参与对撞偏倚
- 预测模型未经校准斜率调整直接下沉至高危基层医院

**顶刊创新组合**: 逆概率选择加权 (IPSW，对标人口普查) 校正 UKB 健康志愿者代表性 · 外部人群代表性队列 (如 NHANES/全国登记) 双库互验外推稳健性

**检索分面**: outcome=`binary, time_to_event, diagnostic_prediction` | exposure=`binary_treatment, continuous_nonlinear, genetic_instrument` | pain_point=`database_sampling_bias, prediction_validation`
**适配数据库**: UKB, Multi-Cohort, NHANES

**数据前提**
- 获取目标总体人口普查边际分布 (年龄、性别、学历、吸烟、地区剥夺指数)
- 识别是否存在二次子集抽样 (如 UKB 可选心理问卷 MHQ 或住院子群) 引发对撞偏倚

**核心工具包**: R: `survey, dplyr` | Stata: `logit, svy`

**R 最小可运行骨架**
```r
library(survey); library(dplyr)
set.seed(1303); n <- 400
dat <- data.frame(edu_high = rbinom(n, 1, 0.65), x = rbinom(n, 1, 0.4),
                  y = rbinom(n, 1, 0.2))
# 假设目标普查人群高学历占比 0.35，按分层事后加权校正选择代表性
dat$ipsw <- ifelse(dat$edu_high == 1, 0.35 / mean(dat$edu_high == 1),
                   0.65 / mean(dat$edu_high == 0))
des <- svydesign(ids = ~1, weights = ~ipsw, data = dat)
fit <- svyglm(y ~ x + edu_high, design = des, family = quasibinomial())
cat(sprintf('IPSW-weighted OR=%.2f\n', exp(coef(fit)['x'])))
```

**Stata 代码骨架**
```stata
* 基于目标总体普查分布估计参与概率 p_sel 后赋 IPSW 权重
gen ipsw = 1 / p_sel
svyset _n [pweight=ipsw]
svy: logit y i.x edu_high, or
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 严禁直接拿 UK Biobank 等低应答自愿者队列汇报“全国人群患病率/发病率”
- [ ] 分析可选子模块 (如 MHQ、影像、加速度计) 时核查参与选择偏倚并尝试 IPSW 加权
- [ ] 警惕按住院状态、确诊病例或二次问卷参与条件分层引发的对撞偏倚 (Collider Bias)

**顶刊范例 (Verified Exemplars)**
- **International journal of epidemiology (2020)** — IJE 量化 UK Biobank 心理健康问卷参与率差异引入的选择偏倚特征  
  *Factors associated with sharing e-mail information and mental health survey participation in large population cohorts.* (DOI: `10.1093/ije/dyz134` | PMID: `31263887` | PMCID: `PMC7266553`)
- **Epidemiology (Cambridge, Mass.) (2019)** — Epidemiology 以 UK Biobank 为例剖析高度选择样本对因果平均效应的扭曲  
  *Selection Bias When Estimating Average Treatment Effects Using One-sample Instrumental Variable Analysis.* (DOI: `10.1097/ede.0000000000000972` | PMID: `30896457` | PMCID: `PMC6525095`)
- **American journal of epidemiology (2026)** — AJE 评估并校正 UK Biobank 心理问卷不完整参与导致的抑郁选择偏倚  
  *Assessing and adjusting for selection bias in Mendelian randomization: the effects of body mass index, education, and C-reactive protein on depression in UK Biobank.* (DOI: `10.1093/aje/kwag211` | PMID: `42670184` | PMCID: `PMC13827152`)

---

## S3-04 · 联邦库分析限制 — 联邦数据平台统计方法局限 (TriNetX等)

- **English Name**: Federated Database Platform Limitations  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Federated EHR constraints, TriNetX platform bias, 联邦平台统计局限
- **Pitfall Stage**: `数据库偏倚`

> **问题 (Problem)**: 联邦聚合平台仅支持内置的 1:1 PSM 与常规 Cox/KM，缺乏 Fine-Gray 竞争风险、RCS 样条与完整原始患者权重输出。
> **解法 (Solution)**: 事前核查平台统计边界：高竞争死亡时改报复合终点或分时段 KM，明确披露无法行曲线非参数检验及多中心聚集性调整等局限。

**一句话定位**: 事前评估 TriNetX 等联邦平台统计约束，防止遗漏竞争风险、非线性与时间对齐。
**新手小情景 (Beginner Scenario)**: 【情景】你在 TriNetX 这类联邦聚合平台上直接点鼠标做完 1:1 PSM 和 Cox 回归，想顺手补一个 Fine-Gray 竞争风险或限制性立方样条，发现平台压根没提供这些功能。【为啥踩坑】联邦平台为了保护隐私不让你导出个体行数据，只开放内置的基础算法，没法检比例风险假设、做连续非线性样条或自定义时变权重，硬凑容易留下审稿硬伤。【怎么破】在设计阶段就先核对平台能力边界：选适合平台内置算法的清晰二分类对比问题，若需高阶生存/非线性模型须申请脱敏个体级数据或找独立外部队列补做验证并在局限段坦诚说明。

**何时使用 (When to Use)**
- 使用 TriNetX、OHDSI 联邦网络或本地受限图形界面统计平台
- 平台不支持 Fine-Gray 模型或仅允许有限协变量 1:1 PSM
- 需要与独立可下载个体级数据(IPD)研究区分报告口径

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 单院原始个体级 EHR 分析 | 个体级数据可自由运行 TMLE、RCS、Fine-Gray 与自定义 Bootstrap |
| 强行忽略平台不支持的偏倚 | 当平台缺失竞争风险模块时应增设“终点+全因死亡”复合结局对照 |

**失效红线 (Failure Red Lines)**
- 在TriNetX等无竞争风险模块的平台把高死亡疾病单跑KM不设复合终点
- 在多医院联邦汇总中默认全部医院Coding同质而不报告异质性
- 平台PSM超额协变量截断或卡钳不可控时未如实报告SMD

**顶刊创新组合**: 联邦平台 (TriNetX) 初探大样本 + 独立个体级队列补做 Fine-Gray/RCS 复核 · 联邦平台内置 1:1 PSM + 阴性对照结局 + E-value 补强稳健性

**检索分面**: outcome=`time_to_event, binary` | exposure=`binary_treatment` | pain_point=`database_sampling_bias, competing_events`
**适配数据库**: TriNetX, EHR, Multi-Cohort

**数据前提**
- 开题前核对联邦平台内置统计模块清单 (是否支持竞争风险、非线性或时变权重)
- 记录平台小单元格隐私掩码规则 (如 n<10 向上取整为 10) 与跨机构编码异质性

**核心工具包**: R: `dplyr` | Stata: `display`

**R 最小可运行骨架**
```r
library(dplyr)
# 联邦聚合平台 (如 TriNetX) 输出的汇总 HR 与 CI 进行 E-value 离线敏感性复核
hr <- 0.78; ci_upper <- 0.89
e_val <- function(r) { rr <- ifelse(r < 1, 1 / r, r); rr + sqrt(rr * (rr - 1)) }
cat(sprintf('Federated HR=%.2f (upper=%.2f) -> E-value=%.2f (CI bound=%.2f)\n',
            hr, ci_upper, e_val(hr), e_val(ci_upper)))
```

**Stata 代码骨架**
```stata
* 联邦平台导出汇总效应量后，离线核验 E-value 与局限清单
display "Check platform constraints: 1:1 PSM only, no Fine-Gray/RCS, cell masking <=10"
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 在方法与局限段明确披露联邦平台无法获取个体行数据及不支持竞争风险/PH 检验等限制
- [ ] 警惕平台对 <10 例小单元格的匿名掩码规则，罕见结局或细分亚组切勿直接拿掩码数算比值
- [ ] 尽量利用平台内置能力补做阴性对照结局与活性对照，关键结论用个体级库外部复现

**顶刊范例 (Verified Exemplars)**
- **The lancet. Psychiatry (2021)** — Lancet Psychiatry 基于联邦 EHR 网络 TriNetX 评估 23.6 万例新冠神经精神结局  
  *6-month neurological and psychiatric outcomes in 236 379 survivors of COVID-19: a retrospective cohort study using electronic health records.* (DOI: `10.1016/s2215-0366(21)00084-5` | PMID: `33836148` | PMCID: `PMC8023694`)
- **The lancet. Psychiatry (2021)** — Lancet Psychiatry 用 54 家机构联邦网络 TriNetX 分析新冠与精神障碍双向关联  
  *Bidirectional associations between COVID-19 and psychiatric disorder: retrospective cohort studies of 62 354 COVID-19 cases in the USA.* (DOI: `10.1016/s2215-0366(20)30462-4` | PMID: `33181098` | PMCID: `PMC7820108`)
- **The lancet. Psychiatry (2022)** — Lancet Psychiatry 2 年随访展示 TriNetX 联邦匹配队列在多机构时间轨迹中的应用  
  *Neurological and psychiatric risk trajectories after SARS-CoV-2 infection: an analysis of 2-year retrospective cohort studies including 1 284 437 patients.* (DOI: `10.1016/s2215-0366(22)00260-7` | PMID: `35987197` | PMCID: `PMC9385200`)

---
