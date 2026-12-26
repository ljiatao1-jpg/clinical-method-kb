# M8 · 准实验与遗传因果推断 (Quasi-Experiments & Genetic Causal Inference)

> **Track**: Main Track | **卡片数**: 7（已填充核心卡 7 / 待补范例 0）
> **定位说明**: 借助自然实验、工具变量、遗传变异与自身对照控制未测量混杂。

---

## M8-01 · 孟德尔随机化 MR — 孟德尔随机化 (2-Sample / MVMR)

- **English Name**: Mendelian Randomization (2-Sample/MVMR)  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: Mendelian randomization, Two-sample MR, MVMR, MR-Egger

**一句话定位**: 以遗传变异作工具变量模拟自然随机分配，规避传统观察性研究的反向因果与混杂。
**新手小情景 (Beginner Scenario)**: 【情景】观察性队列老发现“血维生素 D 低的人更容易得痴呆”，但你分不清到底是缺维生素 D 害人得痴呆，还是痴呆早期老人不出门晒太阳导致维生素 D 变低。【为什么用】即使把年龄、饮食、收入全放进回归调整，反向因果和测不到的生活方式混杂依然洗不干净，传统观察性关联很难拍板因果。【有啥用】孟德尔随机化（MR）借用“受精卵形成时基因随机分配”的自然法则，拿决定维生素 D 水平的遗传 SNP 当工具变量，天然避开反向因果和后天环境混杂来检验因果方向。

**何时使用 (When to Use)**
- 利用 GWAS 汇总数据评估终生遗传预测暴露对疾病的因果效应
- 存在严重混杂或早期亚临床疾病引起的反向因果疑虑
- 用多变量 MR (MVMR) 或共定位 (Colocalization) 剥离多效性

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 传统工具变量 2SLS | 个体数据 2SLS 适用于单队列工具，2-Sample MR 直接桥接独立双样本 GWAS |
| 目标试验模拟 TTE | MR 反映终生遗传差异效应，TTE 模拟特定年龄点启动临床药物的干预效应 |
| 观察性队列调整 | 常规队列受残留生活方式混杂影响，MR 受等位基因随机分配保护 |

**失效红线 (Failure Red Lines)**
- 只跑IVW不检验弱工具F值(<10)、异质性Q检验及Egger多效性截距
- 暴露与结局GWAS样本高度重叠或人种不匹配导致偏倚
- 将多效性或连锁不平衡导致的假阳性直接下结论为因果

**顶刊创新组合**: IVW + Weighted Median + MR-Egger + MR-PRESSO 四重敏感性 · 药物靶点 Cis-MR + 共定位 (Coloc) + 队列 TTE 三角验证

**检索分面**: outcome=`binary, continuous, time_to_event` | exposure=`genetic_instrument` | pain_point=`unmeasured_confounding, confounding_selection`
**适配数据库**: UKB, Multi-Cohort

**数据前提**
- 严格满足三大核心假定：相关性 (F>10)、独立性、排他性（无水平多效性）
- 双样本须统一等位基因方向 (harmonise)，去除回文 SNP 歧义及连锁不平衡 (clumping)

**核心工具包**: R: `TwoSampleMR, MendelianRandomization` | Stata: `mrrobust`

**R 最小可运行骨架**
```r
library(TwoSampleMR)
# Example offline harmonized data skeleton
set.seed(42)
k <- 15
dat <- data.frame(
  SNP = paste0("rs", 1:k),
  beta.exposure = rnorm(k, 0.08, 0.02),
  se.exposure = rep(0.015, k),
  beta.outcome = rnorm(k, 0.04, 0.02),
  se.outcome = rep(0.02, k),
  mr_keep = TRUE,
  id.exposure = "exp", id.outcome = "out",
  exposure = "Exposure", outcome = "Outcome"
)
res <- mr(dat, method_list = c("mr_ivw", "mr_weighted_median", "mr_egger_regression"))
het <- mr_heterogeneity(dat)
pleio <- mr_pleiotropy_test(dat)
print(res); print(pleio)
```

**Stata 代码骨架**
```stata
mregger beta_out beta_exp [aw=1/se_out^2], ivw
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 遵循 STROBE-MR 报告工具变量筛选阈值、LD clumping 参数、F 统计量及样本重叠评估
- [ ] 主方法 (IVW) 必须辅以加权中位数、MR-Egger 截距、Cochran's Q 及 MR-PRESSO 异常值检验
- [ ] 避免仅批处理公开 GWAS 凑阳性结果，须结合生物学通路、反向 MR 与共定位验证

**顶刊范例 (Verified Exemplars)**
- **Genetic epidemiology (2013)** — Burgess 等确立多遗传变异汇总数据 IVW 孟德尔随机化估计理论基石。  
  *Mendelian randomization analysis with multiple genetic variants using summarized data* (DOI: `10.1002/gepi.21758` | PMID: `24114802` | PMCID: `PMC4377079`)
- **International journal of epidemiology (2015)** — Bowden 等在 IJE 提出 MR-Egger 回归以检测并校正未平衡水平多效性偏倚。  
  *Mendelian randomization with invalid instruments: effect estimation and bias detection through Egger regression* (DOI: `10.1093/ije/dyv080` | PMID: `26050253` | PMCID: `PMC4469799`)
- **JAMA (2021)** — Skrivankova 等在 JAMA 制定 STROBE-MR 孟德尔随机化规范报告声明。  
  *Strengthening the Reporting of Observational Studies in Epidemiology Using Mendelian Randomization: The STROBE-MR Statement* (DOI: `10.1001/jama.2021.18236` | PMID: `34698778`)
- **PLoS medicine (2026)** — PLOS Medicine 2026 研究结合两样本 MR 与蛋白质组共定位锁定糖尿病肾病因果蛋白靶点。  
  *Protein mediators of chronic kidney disease in Type 2 diabetes: A mendelian randomization study* (DOI: `10.1371/journal.pmed.1004802` | PMID: `42726788` | PMCID: `PMC13568495`)

---

## M8-02 · 双重差分法 DID — 双重差分法与事件研究 (DID)

- **English Name**: Difference-in-Differences & Event Study  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Difference-in-differences, Event study DID, Callaway-Sant'Anna, 交错双重差分

**一句话定位**: 利用政策或医疗变革前后实验组与对照组的差值之差剥离固定差异与时间趋势。
**新手小情景 (Beginner Scenario)**: 【情景】A 省 2022 年把某高价靶向药纳入医保报销，邻近的 B 省没纳入，你想用两省 2019–2024 年的肿瘤登记数据评估这项医保政策到底救了多少人。【为什么用】只比 A 省 2022 年前后，分不清是医保起效还是全国医疗水平都在逐年进步；只比 2022 年后的 A 省和 B 省，又混进了两省原本的经济和医疗基础差距。【有啥用】双重差分（DID）先算两省各自政策前后的变化量，再把两个变化量相减，干净扣掉两省固有差距和共同时间趋势，并用政策前平行趋势检验自证这笔账算得准。

**何时使用 (When to Use)**
- 医保报销调整、医院新规上线或区域环保政策自然实验
- 具备干预前后多期重复截面或平衡面板观测
- 交错推行政策需用异质性稳健 DID (如 Callaway-Sant'Anna)

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 间断时间序列 ITS | ITS 侧重单组长期多时点趋势突变，DID 借助同期未干预对照组剥离共同世俗趋势 |
| 断点回归 RDD | DID 利用时间×组别外生变化，RDD 利用连续评分分配临界阈值 |

**失效红线 (Failure Red Lines)**
- 未做事件研究(Event Study)检验干预前平行趋势假定
- 政策分批交错推行仍跑传统双向固定效应(TWFE)引发负权重偏倚
- 存在受干预后污染的协变量控制或溢出效应

**顶刊创新组合**: 交错实施 DID (Callaway-Sant'Anna / Stacked DID) 防异质处理偏倚 · 动态事件研究图 (Event Study) 逐年核验政策前平行趋势

**检索分面**: outcome=`continuous, binary, count_rate` | exposure=`area_contextual, binary_treatment` | pain_point=`unmeasured_confounding, confounding_selection`
**适配数据库**: Medicare, Claims, HRS, Registry, EHR

**数据前提**
- 政策干预前至少 3-4 个时间点与干预后多期面板数据 (干预组+对照组)
- 明确政策实施时点是否各地区同步，交错实施时禁用传统双向固定效应 TWFE

**核心工具包**: R: `did, fixest` | Stata: `xtdidregress, csdid`

**R 最小可运行骨架**
```r
library(did)
set.seed(802); n_id <- 80; years <- 2018:2023
df <- expand.grid(id = 1:n_id, year = years)
g <- ifelse(1:n_id <= 40, 2021, 0)
df$G <- g[df$id]; df$post <- as.integer(df$G > 0 & df$year >= df$G)
df$y <- 10 + 0.5 * (df$year - 2018) - 1.2 * df$post + rnorm(nrow(df), 0, 1)
out <- att_gt(yname = 'y', tname = 'year', idname = 'id', gname = 'G', data = df)
print(aggte(out, type = 'dynamic'))
```

**Stata 代码骨架**
```stata
xtset id year
xtdidregress (y age) (post), group(state) time(year)
estat ptrends
* 交错政策推荐: csdid y age, ivar(id) time(year) gvar(first_treat)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 必须画出政策前多期事件研究图检验平行趋势假定，并做安慰剂时间点检验
- [ ] 多地区交错实施政策时必须使用 Callaway-Sant'Anna、Sun-Abraham 或堆叠 DID
- [ ] 标准误须在政策干预层级 (如州/省/医院) 聚类以防序列自相关低估方差

**顶刊范例 (Verified Exemplars)**
- **JAMA network open (2026)** — JAMA Netw Open 用 DID 对比 ACA 医保扩面州与非扩面州结直肠癌死亡率  
  *Medicaid Expansion and Mortality Among Patients With Colorectal Cancer.* (DOI: `10.1001/jamanetworkopen.2026.34827` | PMID: `42758506` | PMCID: `PMC13589272`)
- **JAMA health forum (2026)** — JAMA Health Forum 用交错 DID 评估各州 Medicaid 留床政策对住院与急诊影响  
  *State Medicaid Bed-Hold Policies and Hospitalizations and ED Visits Among Long-Stay Nursing Home Residents.* (DOI: `10.1001/jamahealthforum.2026.2226` | PMID: `42467449` | PMCID: `PMC13379738`)
- **Circulation. Population health and outcomes (2026)** — Circ Popul Health Outcomes 用 HRS 面板事件研究 DID 对比医保类型就医可及性  
  *Healthcare Access, Use, Affordability, and Satisfaction Among Adults With Cardiovascular Conditions After Enrollment in Medicare Advantage Versus Traditional Medicare.* (DOI: `10.1161/circoutcomes.126.013919` | PMID: `42990097` | PMCID: `PMC13747662`)

---

## M8-03 · 断点回归 RDD — 断点回归设计 (RDD)

- **English Name**: Regression Discontinuity Design (RDD)  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Regression discontinuity, Sharp fuzzy RDD, 局部随机化断点

**一句话定位**: 利用年龄、化验值或出生日期等临床准入硬切点附近的局部随机性识别局部因果效应。
**新手小情景 (Beginner Scenario)**: 【情景】英国规定 1933 年 9 月 2 日及之后出生的人才能免费打带状疱疹疫苗，提前一天出生就不给打，你想用电子病历看看打这针疫苗能不能防痴呆。【为什么用】直接比“主动去打疫苗的人”和“没打的人”，前者往往更注重健康（健康使用者偏倚），普通回归根本调不干净。【有啥用】断点回归（RDD）专盯出生在 1933 年 9 月 2 日前后几周的那群人——他们除了刚好跨过政策门槛外几乎完全像随机分组，比较切点两侧发病率跳变就能拿到接近 RCT 的因果证据。

**何时使用 (When to Use)**
- 指南按硬切点给药或筛查(如出生周龄资格、HbA1c阈值)
- 连续分配变量在切点附近不可被人为精确操控
- 在切点局部带宽内比较紧邻两侧人群结局跃迁

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 两段阈值回归 | 两段回归检验连续关系斜率转折，RDD 检验外生分配门槛导致的跳跃效应 |
| 工具变量 2SLS | 模糊断点回归 (Fuzzy RDD) 在局部带宽内本质上等价于以切点指示为工具变量的 2SLS |

**失效红线 (Failure Red Lines)**
- 未用 McCrary 密度检验排查分配变量在阈值附近的人为操控堆积
- 未检验基线协变量在切点处的连续性或过度外推远离断点的全局人群
- 带宽选择随意而非采用 Calonico-Cattaneo-Titiunik 最优稳健带宽

**顶刊创新组合**: 局部多项式 RDD (最优带宽) + 密度连续性 McCrary 检验防人为操纵 · 模糊断点回归 (Fuzzy RDD) 结合两阶段残差纳入估依从者 LATE

**检索分面**: outcome=`binary, continuous, time_to_event` | exposure=`continuous_nonlinear, binary_treatment` | pain_point=`unmeasured_confounding, non_linearity_threshold`
**适配数据库**: EHR, UKB, Medicare, Claims, Registry

**数据前提**
- 清晰的外生分配连续变量 (出生日期、化验切点、政策阈值) 与硬切点 c
- 切点两侧足够样本密度以支持局部线性拟合与带宽敏感性检验

**核心工具包**: R: `rdrobust, rddensity` | Stata: `rdrobust, rddensity`

**R 最小可运行骨架**
```r
library(rdrobust)
set.seed(803); n <- 800
score <- runif(n, -2, 2); trt <- as.integer(score >= 0)
y <- 0.5 * score - 0.8 * trt + rnorm(n, 0, 1)
fit <- rdrobust(y = y, x = score, c = 0, kernel = 'triangular', p = 1)
summary(fit)
```

**Stata 代码骨架**
```stata
rdrobust y score, c(0) kernel(triangular) p(1)
rddensity score, c(0)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 检验分配变量在切点处无堆积操纵 (McCrary/rddensity 检验) 且基线协变量平滑连续
- [ ] 展示最优带宽及 0.5x/1.5x/2x 带宽、不同多项式阶数与甜甜圈孔洞敏感性分析
- [ ] 明确结果属于切点附近的局部平均处理效应 (LATE)，不可盲目外推至远离切点人群

**顶刊范例 (Verified Exemplars)**
- **Nature (2025)** — Nature 利用英国带状疱疹疫苗出生日期硬切点 RDD 证实接种显著降低痴呆风险  
  *A natural experiment on the effect of herpes zoster vaccination on dementia.* (DOI: `10.1038/s41586-025-08800-x` | PMID: `40175543` | PMCID: `PMC12058522`)
- **The Lancet. Neurology (2026)** — Lancet Neurol 加拿大自然实验复现验证带状疱疹疫苗接种切点对痴呆的保护  
  *Herpes zoster vaccination and incident dementia in Canada: an analysis of natural experiments.* (DOI: `10.1016/s1474-4422(25)00455-7` | PMID: `41579903` | PMCID: `PMC13101831`)
- **Journal of the American Heart Association (2026)** — JAHA 退伍军人队列用模糊 RDD+两阶段残差评估免自付政策对降压药依从性效应  
  *Out-of-Pocket Costs and Antihypertensive Medication Use Among Veterans: A Natural Experiment.* (DOI: `10.1161/jaha.125.047792` | PMID: `41954047` | PMCID: `PMC13279226`)

---

## M8-04 · 工具变量 IV/2SLS — 工具变量与两阶段最小二乘 (IV/2SLS)

- **English Name**: Instrumental Variable & 2SLS  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Instrumental variable, Two-stage least squares, 医生处方偏好工具

**一句话定位**: 借助仅影响治疗选择而不直接作用于结局的外生工具（如医生偏好、距离）控制未测混杂。
**新手小情景 (Beginner Scenario)**: 【情景】你在医保库对比两种术式，医生是根据病灶大小和心肺耐受度选术式的，但医保理赔表里压根没录这两个核心病情指标（严重未测量混杂）。【为什么用】当关键混杂压根不在数据库里时，无论做多精细的 PSM、IPTW 还是 TMLE 都无能为力，只能调表里有的变量。【有啥用】工具变量法（IV/2SLS）找一个“只影响你做哪种手术、却不直接决定你死活”的外生变量（如住处到两类医院的距离、接诊医生的既往偏好），绕开未测混杂估计局部因果效应。

**何时使用 (When to Use)**
- EHR/医保中存在严重未测病情严重度导致常规 PSM/IPTW 失灵
- 存在合格外生工具(医生处方偏好、医院距离、随机鼓励)
- 需估计工具依从者局部平均因果效应 LATE

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 孟德尔随机化 MR | MR 是以遗传变异为工具的特例，临床 IV 常采用医疗行为或地理外生变异 |
| 倾向评分匹配 PSM | PSM 只能平衡已测量协变量，IV 可穿透未测量适应证混杂 |

**失效红线 (Failure Red Lines)**
- 第一阶段F值<10(弱工具变量)使2SLS向观察性偏倚甚至反转
- 将含未测混杂因素影响医生偏好的因素当作外生工具违背独立性
- 误把局部依从者效应LATE等同全人群ATE

**顶刊创新组合**: 医生处方偏好/就医距离工具变量 + 两阶段最小二乘 (2SLS) 与第一阶段 F 检 · 工具变量与倾向评分同队列对照侦测未测量严重度混杂

**检索分面**: outcome=`continuous, binary, time_to_event` | exposure=`binary_treatment` | pain_point=`unmeasured_confounding`
**适配数据库**: Medicare, Claims, EHR, Registry, CPRD

**数据前提**
- 满足三大核心假定：强相关性 (一阶段 F>10)、排他性限制与外生独立性
- 清晰界定工具变量构造窗口 (如该医生前 10 例患者的历史处方偏好)

**核心工具包**: R: `AER, ivreg` | Stata: `ivregress`

**R 最小可运行骨架**
```r
library(AER)
set.seed(804); n <- 600
u <- rnorm(n); z <- rbinom(n, 1, 0.5)
trt <- rbinom(n, 1, plogis(-0.5 + 1.4 * z + 1.0 * u))
y <- 2.0 - 0.6 * trt + 1.2 * u + rnorm(n, 0, 1)
fit <- ivreg(y ~ trt | z)
summary(fit, diagnostics = TRUE)
```

**Stata 代码骨架**
```stata
ivregress 2sls y age (trt = pref_z), vce(cluster doc_id)
estat firststage
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 报告第一阶段偏 F 统计量 (须远大于 10 防弱工具偏倚) 与依从者比例
- [ ] 检验工具变量是否与已测基线协变量近似平衡，并论证排他性限制 (Z 只通过 X 影响 Y)
- [ ] 明确解释工具变量估出的是依从者局部平均效应 (LATE/CACE) 而非全人群 ATE

**顶刊范例 (Verified Exemplars)**
- **Epidemiology (Cambridge, Mass.) (2026)** — Epidemiology Medicare 队列对比区域密度与医生处方偏好两类工具变量表现  
  *Comparing Area-level Patient Density and Physician Prescribing Preference Instruments for the Effect of Antidiabetics on Adverse Cardiovascular Events Among Medicare Beneficiaries.* (DOI: `10.1097/ede.0000000000001938` | PMID: `41397233`)
- **JAMA network open (2026)** — JAMA Netw Open 透析队列以“到高全科参与透析中心差值距离”作工具变量  
  *Primary Care Involvement and Health Care Utilization Among Patients With End-Stage Kidney Disease.* (DOI: `10.1001/jamanetworkopen.2026.0807` | PMID: `41784961` | PMCID: `PMC12964153`)
- **The Lancet. Global health (2026)** — Lancet Glob Health 埃博拉多国 IPD 队列用工具变量分析评估洛哌丁胺生存效应  
  *Loperamide and survival in Ebola virus disease: an instrumental variable analysis of pooled individual patient data from the 2013-16 west African epidemic.* (DOI: `10.1016/j.langlo.2026.104109` | PMID: `43085375`)

---

## M8-05 · 自身对照 SCCS — 自身对照病例系列与病例交叉

- **English Name**: Self-Controlled Case Series & Case-Crossover  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Self-controlled case series, Case-crossover, 自身对照消除固定混杂

**一句话定位**: 仅纳入发生结局的病例，对比同一患者风险窗与对照窗发病率，完全消除个体不随时间变的混杂。
**新手小情景 (Beginner Scenario)**: 【情景】你想用百万级医保库检验接种某款疫苗后 14 天内会不会诱发罕见心肌炎，如果把全库没得病的 99.99 万人全拿来做队列，混杂极难配平且算力吃紧。【为什么用】打疫苗者和不打疫苗者在健康意识、基础病和基因上差异巨大，拿不同人互比很容易残留混杂。【有啥用】自身对照病例系列（SCCS）只挑真正发生心肌炎的患者，拿同一个患者接种后 14 天风险期跟自己的其余平稳期比，基因、性别、基础体质等所有不变混杂自动 100% 抵消。

**何时使用 (When to Use)**
- 研究疫苗接种、急性感染或短期用药后数天内突发事件
- 遗传、长期慢病与基线社会经济地位等固定混杂难以测量
- 仅能可靠采集病例数据或高成本登记库

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 传统队列研究 | 传统队列需比较不同人受易漏固定混杂影响，SCCS 仅在病例自身内做窗口对比 |
| 时间分层病例交叉 (S4-02) | 病例交叉按单次事件回溯对比固定对照窗，SCCS 显式建模随访人时并支持多发事件 |

**失效红线 (Failure Red Lines)**
- 结局事件改变后续暴露概率(如卒中后停药)却未做事件依赖扩展
- 研究慢性持续暴露或长潜伏期结局而非短暂急性风险窗
- 忽略年龄与季节时间趋势混杂未分段调整

**顶刊创新组合**: SCCS 分段风险窗 (1-7/8-14/15-28 天) + 暴露前预风险窗控健康接种效应 · SCCS 与匹配队列双设计互验疫苗/急性感染后短期严重不良事件

**检索分面**: outcome=`count_rate, binary` | exposure=`time_varying` | pain_point=`unmeasured_confounding, time_zero_immortal`
**适配数据库**: Claims, EHR, CPRD, Registry, Medicare

**数据前提**
- 仅纳入发生急性结局的病例，但必须具备完整观察期起止日与全部暴露日期
- 检验结局发生是否显著改变后续暴露概率或导致高短期死亡 (违背时用修正 SCCS)

**核心工具包**: R: `SCCS, survival` | Stata: `stsplit, xtpoisson`

**R 最小可运行骨架**
```r
library(SCCS)
set.seed(805); n <- 120
dat <- data.frame(indiv = 1:n, astart = rep(1, n), aend = rep(365, n),
                  adrug = sample(60:240, n, TRUE),
                  aevent = sample(30:330, n, TRUE))
fit <- standardsccs(event ~ adrug, indiv = indiv, astart = astart, aend = aend,
                    aevent = aevent, adrug = adrug, aedrug = adrug + 28,
                    expogrp = c(0, 7, 14), data = dat)
print(fit$coefficients)
```

**Stata 代码骨架**
```stata
* 按观察期切分风险窗 (0-7d, 8-14d, 15-28d) 与季节年龄段后拟合条件 Poisson
xtpoisson events i.risk_win i.age_grp, fe i(indiv) exposure(dur) irr
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 设置暴露前预风险窗 (如接种前 -28 至 -1 天) 剥离“近期生病推迟接种”的健康接种偏倚
- [ ] 对高致死或阻断后续接种的结局 (如卒中/心梗) 采用事件依赖修正 SCCS 模型
- [ ] 明确校正年龄与日历季节等随时间变化的混杂因素并展示各分段风险窗 IRR

**顶刊范例 (Verified Exemplars)**
- **Nature medicine (2022)** — Nature Med 英格兰全人群用 SCCS 评估新冠疫苗接种与感染后 28 天心肌炎风险  
  *Risks of myocarditis, pericarditis, and cardiac arrhythmias associated with COVID-19 vaccination or SARS-CoV-2 infection.* (DOI: `10.1038/s41591-021-01630-0` | PMID: `34907393` | PMCID: `PMC8863574`)
- **Lancet (London, England) (2021)** — Lancet 瑞典全国队列联用 SCCS 与匹配队列量化新冠后急性心梗与卒中风险  
  *Risk of acute myocardial infarction and ischaemic stroke following COVID-19 in Sweden: a self-controlled case series and matched cohort study.* (DOI: `10.1016/s0140-6736(21)00896-5` | PMID: `34332652` | PMCID: `PMC8321431`)
- **Nature medicine (2021)** — Nature Med 用 SCCS 量化首剂新冠疫苗接种后 28 天神经系统住院并发症 IRR  
  *Neurological complications after first dose of COVID-19 vaccines and SARS-CoV-2 infection.* (DOI: `10.1038/s41591-021-01556-7` | PMID: `34697502` | PMCID: `PMC8629105`)

---

## M8-06 · 中断时间序列 ITS — 中断时间序列分析 (ITS / 分段回归与 ARIMA)

- **English Name**: Interrupted Time Series (ITS / Segmented & ARIMA)  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: Interrupted time series, ITS, Controlled interrupted time series, ARIMA-ITS, 中断时间序列

**一句话定位**: 基于政策或指南实施前后多期聚合监测序列，分离原有趋势并估计即刻跃变与斜率变化。
**新手小情景 (Beginner Scenario)**: 【情景】国家在 2023 年 7 月扩大了 SGLT2 抑制剂的医保/指南适应证，你想用全国按月汇总的处方库评估这项政策到底带来了多大增长，但全国同步施行，找不到完全没受影响的随机对照组。【为什么用】如果只拿“政策前 1 年均值”硬减“政策后 1 年均值”，会把原本就在自然上涨的趋势和冬夏换季波动误算成政策功劳。【有啥用】中断时间序列（ITS）把政策前至少十几个时间点的趋势和季节性先画出来作为反事实基准，再精准剥离出政策落地瞬间的“台阶跳变”和落地后的“斜率加速”。

**何时使用 (When to Use)**
- 全人群同步推行的医保政策、临床指南或公共卫生干预评估
- 仅有按周/月汇总的处方率、发病率或住院率时间序列数据
- 需同时量化政策实施瞬间的即刻水平变化与长期斜率改变

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 双重差分法 (DID) | DID 依赖未干预对照组消除共同时间冲击；单组 ITS 靠自身长前测趋势外推，加对照组即为 CITS |
| 两段阈值回归 | 两段回归搜索连续暴露未知拐点；ITS 干预时间点由外部政策严格外生确定，且须校正自相关与季节性 |

**失效红线 (Failure Red Lines)**
- 干预前后时间点过少(如不足8-12期)导致趋势与季节项严重过拟合
- 直接跑普通OLS忽略残差一阶/高阶自相关(AR/MA)严重低估标准误
- 忽视同期叠加混杂政策(co-intervention)错把外部冲击归因于目标政策

**顶刊创新组合**: 对照中断时间序列 (CITS) 引入阴性对照药物/地区抵消同期外部冲击 · ITS 分段泊松/负二项回归 + 傅里叶季节项 + Newey-West 滞后稳健标准误

**检索分面**: outcome=`count_rate, continuous, longitudinal_repeated` | exposure=`area_contextual, time_varying` | pain_point=`confounding_selection, non_ph_time_varying, unmeasured_confounding`
**适配数据库**: Claims, Registry, CPRD, Medicare, WONDER, EHR

**数据前提**
- 清晰界定外部政策生效日期与必要过渡洗脱期（lag/phase-in period）
- 等间隔高频聚合序列（干预前后通常各至少 12–24 个月度/周度观测点及对应分母人时）

**核心工具包**: R: `nlme, sandwich, lmtest` | Stata: `itsa, newey`

**R 最小可运行骨架**
```r
library(nlme)
library(sandwich)
library(lmtest)
set.seed(806); T_n <- 60; t0 <- 31
time <- 1:T_n; month <- ((time - 1) %% 12) + 1
post <- as.integer(time >= t0); time_after <- pmax(0, time - t0 + 1)
err <- as.numeric(arima.sim(model = list(ar = 0.5), n = T_n, sd = 1.2))
rate <- 50 + 0.3 * time + 2.0 * sin(2 * pi * month / 12) - 6.0 * post - 0.25 * time_after + err
df <- data.frame(rate, time, month, post, time_after)
fit_gls <- gls(rate ~ time + post + time_after + sin(2 * pi * month / 12) + cos(2 * pi * month / 12),
               correlation = corARMA(p = 1), data = df, method = 'ML')
fit_ols <- lm(rate ~ time + post + time_after + sin(2 * pi * month / 12) + cos(2 * pi * month / 12), data = df)
nw <- coeftest(fit_ols, vcov = NeweyWest(fit_ols, lag = 3, prewhite = FALSE))
cat(sprintf('GLS AR(1) Level=%.2f, Slope=%.2f | NW Level p=%.4g\n',
            coef(fit_gls)['post'], coef(fit_gls)['time_after'], nw['post', 'Pr(>|t|)']))
```

**Stata 代码骨架**
```stata
tsset time
* Newey-West segmented regression with Fourier seasonality
gen sin1 = sin(2 * _pi * month / 12)
gen cos1 = cos(2 * _pi * month / 12)
newey rate time post time_after sin1 cos1, lag(3)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 检查残差自相关图 (ACF/PACF) 与 Durbin-Watson/Ljung-Box 检验，采用 GLS ARMA、ARIMA 或 Newey-West 方差
- [ ] 对月/周序列显式建模季节性（傅里叶谐波或月份固定效应），并检验计数率的过离散
- [ ] 排查政策同期共存干预，条件允许时增加阴性对照序列升级为对照 ITS (CITS)

**顶刊范例 (Verified Exemplars)**
- **BMC medical research methodology (2021)** — 以澳大利亚医保处方库示范ARIMA-ITS处理季节性与自相关，给出完整建模与检验流程  
  *Interrupted time series analysis using autoregressive integrated moving average (ARIMA) models: a guide for evaluating large-scale health interventions.* (DOI: `10.1186/s12874-021-01235-8` | PMID: `33752604` | PMCID: `PMC7986567`)
- **BMJ (Clinical research ed.) (2020)** — BMJ 149国自然实验用中断时间序列估物理隔离前后发病率比，并经随机效应Meta汇总  
  *Physical distancing interventions and incidence of coronavirus disease 2019: natural experiment in 149 countries.* (DOI: `10.1136/bmj.m2743` | PMID: `32669358` | PMCID: `PMC7360923`)
- **The Lancet. Global health (2021)** — 中国964万产妇国家级监测库用中断时间序列评估全面二孩政策前后早产率变化  
  *Preterm births in China between 2012 and 2018: an observational study of more than 9 million women.* (DOI: `10.1016/s2214-109x(21)00298-9` | PMID: `34416213` | PMCID: `PMC8386289`)

---

## M8-07 · 药物警戒不成比例 — 药物警戒不成比例分析 (ROR / PRR / BCPNN)

- **English Name**: Pharmacovigilance Disproportionality Analysis (ROR/PRR/BCPNN)  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Disproportionality analysis, Reporting odds ratio, Proportional reporting ratio, BCPNN, FAERS signal detection, 不成比例分析

**一句话定位**: 基于自发不良事件报告库四格表，检测特定药物-不良反应组合的异常上报信号。
**新手小情景 (Beginner Scenario)**: 【情景】一款新上市的免疫抗肿瘤药在 FDA 不良事件库（FAERS）里出现几十例罕见精神异常或继发肿瘤报告，你想查它是不是真正的上市后安全警示信号。【为什么用】自发报告库里只有“出了事才上报的人”，根本不知道全国总共有多少人吃过这药，所以绝对算不出真实发病率，也不能套队列 Cox 回归。【有啥用】不成比例分析把“目标药上报该事件的占比”跟“全库其他药上报该事件的背景占比”做四格表比对，联用 ROR、PRR 与贝叶斯 BCPNN（IC025）锁定可疑信号，为后续真实世界队列验证指明靶点。

**何时使用 (When to Use)**
- 挖掘FAERS、VigiBase或VAERS等自发报告库的罕见药物安全信号
- 新药或生物制剂(如ICI/CAR-T)上市后早期不良反应假设生成
- 结合起病时间(TTO)与同类适应证活性对照药筛查偏倚信号

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 活性对照新发队列 (ACNU) | 不成比例分析缺用药分母仅作假设生成；ACNU 队列有精确暴露人时可估真实发病率与因果风险 |
| 自身对照病例系列 (SCCS) | SCCS 需要完整纵向就诊史与暴露时间窗估相对发生率；不成比例仅依赖横截面自发报告四格表 |

**失效红线 (Failure Red Lines)**
- 将ROR/PRR信号直接解读为药物真实发病率或因果风险倍数
- 未剔除FAERS重复报告(PRIMARYID)且未限定首要怀疑药物(PS)
- 未做适应证分层与警示前后对比，将知名偏倚(notoriety)误作真信号

**顶刊创新组合**: FAERS + VigiBase 双库交叉验证 + 同适应证活性对照药敏感性分析 · 频数法 (ROR/PRR) + 贝叶斯收缩法 (BCPNN IC025/EBGM) + Weibull 起病时间 (TTO) 分型

**检索分面**: outcome=`binary, count_rate` | exposure=`binary_treatment, categorical_ordinal` | pain_point=`database_sampling_bias, confounding_selection, coding_phenotype_bias`
**适配数据库**: Registry, EHR, Multi-Cohort

**数据前提**
- 按 FDA 规范去重（保留最新 FDA_DT 与最大 PRIMARYID），统一 MedDRA PT/SOC 术语与药物通用名
- 明确区分首要怀疑药 (PS) 与合并用药，预设信号阈值（如 a≥3、ROR下限>1 且 IC025>0）

**核心工具包**: R: `stats` | Stata: `cci`

**R 最小可运行骨架**
```r
# 2x2 disproportionality: a=target drug+AE, b=target drug+other AE, c=other drug+AE, d=other+other
a <- 85; b <- 4150; c <- 6200; d <- 980000
N <- a + b + c + d
ror <- (a * d) / (b * c)
se_log_ror <- sqrt(1 / a + 1 / b + 1 / c + 1 / d)
ror_ci <- exp(log(ror) + c(-1.96, 1.96) * se_log_ror)
prr <- (a / (a + b)) / (c / (c + d))
chi2 <- suppressWarnings(chisq.test(matrix(c(a, b, c, d), nrow = 2), correct = FALSE)$statistic)
# WHO-UMC BCPNN shrinkage Information Component (Noren et al. 2013)
E_exp <- (a + b) * (a + c) / N
ic <- log2((a + 0.5) / (E_exp + 0.5))
ic025 <- ic - 3.3 * (a + 0.5)^(-0.5) - 2 * (a + 0.5)^(-1.5)
cat(sprintf('ROR=%.2f (%.2f-%.2f) | PRR=%.2f (chi2=%.1f) | IC=%.2f (IC025=%.2f)\n',
            ror, ror_ci[1], ror_ci[2], prr, chi2, ic, ic025))
```

**Stata 代码骨架**
```stata
* 2x2 Reporting Odds Ratio (ROR) and exact/Woolf 95% CI from FAERS counts
cci 85 6200 4150 980000, woolf
* Adjusted ROR via multivariable logistic regression controlling age/sex/reporter
* logit ae_event i.target_drug age i.sex i.year, or
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 遵循 READUS-PV 药物警戒报告清单，详述 FAERS/VigiBase 去重规则与 MedDRA 版本
- [ ] 联用频数法 (ROR/PRR) 与贝叶斯法 (BCPNN IC025/EBGM) 防止小样本假阳性
- [ ] 增加同适应证活性对照药、去合并用药与监管警示前后时间窗检验，明确声明不可推因果

**顶刊范例 (Verified Exemplars)**
- **EClinicalMedicine (2023)** — FAERS十年数据用ROR筛选免疫检查点抑制剂5类精神不良事件信号并剔除合并用药干扰  
  *Psychiatric disorders associated with immune checkpoint inhibitors: a pharmacovigilance analysis of the FDA Adverse Event Reporting System (FAERS) database.* (DOI: `10.1016/j.eclinm.2023.101967` | PMID: `37131541` | PMCID: `PMC10149185`)
- **JAMA dermatology (2021)** — VigiBase病例-非病例ROR分析非那雄胺自杀信号，叠加适应证分层、活性对照与2012前后偏倚检验  
  *Investigation of Suicidality and Psychological Adverse Events in Patients Treated With Finasteride.* (DOI: `10.1001/jamadermatol.2020.3385` | PMID: `33175100` | PMCID: `PMC7658800`)
- **EClinicalMedicine (2024)** — 双库(FAERS+VigiBase)联用ROR与校正ROR识别CAR-T后继发肿瘤信号并刻画起病时间  
  *Characterization of second primary malignancies post CAR T-cell therapy: real-world insights from the two global pharmacovigilance databases of FAERS and VigiBase.* (DOI: `10.1016/j.eclinm.2024.102684` | PMID: `39007060` | PMCID: `PMC11245995`)

---
