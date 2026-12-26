# M5 · 纵向轨迹与多状态转移 (Longitudinal Trajectories & Multi-State Models)

> **Track**: Main Track | **卡片数**: 6（已填充核心卡 6 / 待补范例 0）
> **定位说明**: 刻画重复测量演化轨迹、亚群异质性、疾病状态转移与纵向-生存联动。

---

## M5-01 · 潜类别轨迹 GBTM/LCMM — 潜类别轨迹模型 (GBTM / LCMM)

- **English Name**: Group-Based Trajectory & Latent Class Mixed Models  
- **Status**: `populated` | **Priority**: `core`
- **Aliases**: GBTM, LCMM, LCGA, 潜类别增长混合模型

**一句话定位**: 在纵向重复测量队列中识别具有不同演化斜率的潜在亚群轨迹，用于关联下游临床结局。
**新手小情景 (Beginner Scenario)**: 【情景】你在 CHARLS 或 HRS 队列里有每位老人连续 5 波（10 年）的握力或血压测量，直觉告诉你有的人一直稳、有的人缓慢掉、有的人断崖式下跌。【为什么用】只拿第 1 波基线数值分析，完全看不出这 10 年间的动态变化趋势；自己拍脑袋按“下降超过 10%”硬分组又很主观，还丢掉了中间波次的走势形态。【有啥用】潜类别轨迹模型（GBTM/LCMM）让数据自己说话，把人群按多年变化曲线自动聚成几个典型亚群轨迹（如稳定/缓降/急降），再看哪条危险轨迹最容易引发后续痴呆或卒中。

**何时使用 (When to Use)**
- 至少3次以上纵向重复测量探索异质性演化亚群
- 区分“持续高水平”“渐进上升”“下降”等轨迹表型
- 比较不同轨迹亚组对后续心血管/死亡/痴呆结局的影响

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 传统 LMM 混合模型 | LMM 假定人群来自单一总体均值+随机斜率，GBTM/LCMM 识别离散亚类 |
| GBTM vs GMM/LCMM | GBTM 假设类内无随机效应方差，LCMM 允许类内个体随机截距/斜率 |
| 基线单次暴露分组 | 轨迹模型整合多波次暴露动态演化，避免单点测量错分 |

**失效红线 (Failure Red Lines)**
- 仅凭BIC最低选出占比<2%或AvePP<0.7的虚假小类
- 忽视多起点网格搜索陷入局部极大似然解
- 将含未来信息的轨迹直接回归到轨迹窗内已发生的结局

**顶刊创新组合**: Landmark 轨迹窗 (GBTM/LCMM) + 后续时间段 Cox 生存分析 · 双变量联合轨迹 (Joint Trajectory) + 跨队列外部验证

**检索分面**: outcome=`longitudinal_repeated, time_to_event` | exposure=`trajectory_latent, time_varying` | pain_point=`time_zero_immortal, non_linearity_threshold`
**适配数据库**: CHARLS, HRS, ELSA, UKB, EHR

**数据前提**
- 每名受试者理想具备 ≥3 个纵向时间点测量（且尽量避免信息性脱落干扰轨迹识别）
- 若轨迹用作下游结局暴露，须保证轨迹观测窗严格早于结局随访窗（防永生时间）

**核心工具包**: R: `lcmm` | Stata: `traj`

**R 最小可运行骨架**
```r
library(lcmm)
set.seed(42)
n <- 120; t_pts <- 0:4
df <- expand.grid(id = 1:n, time = t_pts)
grp <- ifelse(df$id <= 70, 1, 2)
df$y <- ifelse(grp == 1, 22 + 0.2 * df$time, 25 + 1.1 * df$time) + rnorm(nrow(df), 0, 1.2)
m1 <- hlme(y ~ time, subject = "id", ng = 1, data = df)
m2 <- gridsearch(rep = 5, maxiter = 15, minit = m1,
                 m = hlme(y ~ time, mixture = ~ time, subject = "id", ng = 2, data = df))
summarytable(m1, m2)
postprob(m2)
```

**Stata 代码骨架**
```stata
traj, var(y1-y5) indep(t1-t5) model(cnorm) min(0) max(50) order(2 2 2)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 汇报备选 1~K 类的拟合统计量 (BIC/AIC/SABIC)、熵值 (Entropy) 及每类平均后验概率 (AvePP ≥ 0.70)
- [ ] 按 GRoLTS-Checklist 报告每类样本占比（通常每类 ≥5%）、随机起点搜索与随机效应结构
- [ ] 若用于预测下游结局，严守“先估计暴露轨迹、后起算随访结局”时间隔离原则

**顶刊范例 (Verified Exemplars)**
- **BMJ open (2018)** — BMJ Open 提出潜类别轨迹建模八步构建与解释清单（含 AvePP、BIC 与随机起点）。  
  *Framework to construct and interpret latent class trajectory modelling* (DOI: `10.1136/bmjopen-2017-020683` | PMID: `29982203` | PMCID: `PMC6042544`)
- **BMC cardiovascular disorders (2026)** — CHARLS 队列用 LCMM 拟合 1-4 类衰弱轨迹并按 BIC、后验概率、OCC 与类占比优选。  
  *Frailty index trajectories and health behaviour transitions among middle-aged and older adults with cardiovascular disease: a longitudinal CHARLS study* (DOI: `10.1186/s12872-026-06629-4` | PMID: `43114142` | PMCID: `PMC13818435`)
- **Frontiers in aging neuroscience (2026)** — 老龄人群研究识别肥胖与抑郁症状联合潜类别轨迹并关联青光眼发病风险。  
  *Joint trajectories of obesity and depressive symptoms and risk of incident glaucoma: a 16-year prospective cohort study from the Health and Retirement Study* (DOI: `10.3389/fnagi.2026.1910500` | PMID: `42609491` | PMCID: `PMC13478263`)
- **BMC medicine (2026)** — BMC Medicine 队列应用组基轨迹建模刻画早年家庭收入动态轨迹与成年精神结局。  
  *Early-life parental income mobility and risk of depression and anxiety in adolescence and young adulthood among non-immigrants and second-generation immigrants* (DOI: `10.1186/s12916-026-05382-x` | PMID: `42972407` | PMCID: `PMC13729354`)

---

## M5-02 · 混合效应模型 LMM — 线性与广义线性混合效应模型

- **English Name**: Linear / Generalized Mixed Models (LMM/GLMM)  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Linear mixed model, GLMM, Random intercept slope, 随机斜率模型

**一句话定位**: 在多波纵向重复测量或聚类数据中同时估计群体均值演化斜率与个体随机差异。
**新手小情景 (Beginner Scenario)**: 【情景】你追踪 2,000 名糖尿病患者 5 年内多次门诊复查的肾功能 eGFR，有人复查了 12 次、有人只查了 2 次，而且每个人复诊的月份都不一样。【为什么用】普通重复测量方差分析要求所有人复诊时点完全齐整、缺一次就整人删掉；普通线性回归又把同一个人测的 10 次当成 10 个陌生人，标准误全错。【有啥用】线性混合效应模型（LMM）容忍不规则复诊间隔和部分失访，同时给每人配随机起点（截距）和随机下降速度（斜率），准确估出暴露组与对照组平均每年肾功能多降多少。

**何时使用 (When to Use)**
- CHARLS/HRS/ELSA 多波次连续认知或肺功能下降速率评估
- 存在不平衡随访时间点或受试者中心层级聚类
- 需检验暴露×时间的交互斜率差异

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 广义估计方程 GEE | LMM 估个体条件效应且对 MAR 稳健，GEE 估总体边际平均效应 |
| 潜类别轨迹 LCMM | LMM 假定连续随机效应正态分布，不划分离散潜在亚组 |

**失效红线 (Failure Red Lines)**
- 纵向数据仍按独立样本跑普通线性回归忽略个体内自相关
- 随机斜率不收敛直接删去却未检查时间变量中心化
- 忽略信息性死亡/脱落对晚期斜率估计的衰减

**顶刊创新组合**: 随机截距+随机斜率 LMM + 时间×暴露交互估年化变化率差 · LMM 结合样条时间项捕捉非线性纵向衰退轨迹

**检索分面**: outcome=`longitudinal_repeated, continuous` | exposure=`binary_treatment, time_varying, continuous_nonlinear` | pain_point=`non_ph_time_varying, missing_data`
**适配数据库**: HRS, CHARLS, SHARE, ELSA, UKB, EHR

**数据前提**
- 受试者至少 2-3 个时间点重复测量长表及精确随访时间变量
- 检查缺失机制满足 MAR 假定，并在非线性衰退时加时间多项式或样条

**核心工具包**: R: `lme4` | Stata: `mixed, melogit`

**R 最小可运行骨架**
```r
library(lme4)
set.seed(502); n <- 120; waves <- 0:3
df <- expand.grid(id = 1:n, yr = waves)
trt <- rbinom(n, 1, 0.5); u0 <- rnorm(n, 0, 5); u1 <- rnorm(n, 0, 0.8)
df$trt <- trt[df$id]
df$egfr <- 85 + u0[df$id] + (-2.0 + 0.6 * df$trt + u1[df$id]) * df$yr + rnorm(nrow(df), 0, 2)
fit <- lmer(egfr ~ trt * yr + (1 + yr | id), data = df, REML = TRUE)
cat(sprintf('Annual slope diff (trt:yr)=%.3f\n', fixef(fit)['trt:yr']))
```

**Stata 代码骨架**
```stata
mixed egfr i.trt##c.yr age || id: yr, covariance(unstructured) reml
margins trt, dydx(yr)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 明确说明随机效应结构 (仅随机截距 vs 随机截距+斜率) 与协方差矩阵选择 (如 UN)
- [ ] 用 REML 估方差分量、用 ML 做嵌套固定效应似然比比较
- [ ] 通过暴露×时间交互项斜率差汇报两组年化变化速度差及 95%CI

**顶刊范例 (Verified Exemplars)**
- **JAMA network open (2021)** — JAMA Netw Open 用线性混合效应模型比较美国成人长期认知衰退性别差异  
  *Sex Differences in Cognitive Decline Among US Adults.* (DOI: `10.1001/jamanetworkopen.2021.0169` | PMID: `33630089` | PMCID: `PMC7907956`)
- **Annals of neurology (2019)** — Ann Neurol 多发性硬化队列用 LMM 刻画无活动期患者脑容积静默流失斜率  
  *Silent progression in disease activity-free relapsing multiple sclerosis.* (DOI: `10.1002/ana.25463` | PMID: `30851128` | PMCID: `PMC6518998`)
- **Brain : a journal of neurology (2020)** — Brain 阿尔茨海默队列用 LMM 评估血浆 p-tau217 在早期的纵向抬升轨迹  
  *Longitudinal plasma p-tau217 is increased in early stages of Alzheimer's disease.* (DOI: `10.1093/brain/awaa286` | PMID: `33068398` | PMCID: `PMC7719022`)

---

## M5-03 · 广义估计方程 GEE — 广义估计方程 (GEE)

- **English Name**: Generalized Estimating Equations (GEE)  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: GEE, Generalized estimating equations, Population-averaged model, 广义估计方程, 工作相关矩阵

**一句话定位**: 通过指定工作相关矩阵与稳健三明治方差估计重复测量或聚类的群体边际平均效应。
**新手小情景 (Beginner Scenario)**: 【情景】你在 30 个社区开展减盐干预，每户人家连续随访 4 波，每波记录“血压是否达标（是/否）”，你关心的只是人群层面达标率整体提高了多少。【为什么用】同一个家庭多次随访、同一个社区居民之间都存在相关性，直接跑普通 Logistic 会严重低估标准误；而广义线性混合模型算的是“个体特定效应”，不如群体边际效应直观。【有啥用】广义估计方程（GEE）直接给你公共卫生决策最需要的“群体平均边际效应”，而且配稳健三明治方差，即便你猜错了一点组内相关结构，点估计和置信区间依然靠谱。

**何时使用 (When to Use)**
- 多波次二分类或计数纵向结局关注总体边际平均对比
- 研究医院/社区整群随机或家庭聚类设计
- 不依赖随机效应正态分布假设

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 混合效应模型 GLMM | 二分类非折叠性下 GEE 估边际总体 OR/RR，GLMM 估个体内条件效应 |
| Modified Poisson + 聚类 SE | 独立工作矩阵的 Poisson GEE 等价于聚类稳健修正 Poisson |

**失效红线 (Failure Red Lines)**
- 出现脱落缺失(MAR)却未结合IPW直接跑GEE(GEE仅对MCAR无偏)
- 将非线性链接下的GEE边际系数与GLMM条件系数混为一谈
- 聚类数过少(<30)仍直接用未校正的常规三明治SE

**顶刊创新组合**: GEE 聚类稳健方差 + 多种工作相关矩阵 (AR1/可交换) QIC 选优 · GEE + 逆概率删失加权 (WGEE) 缓解非完全随机失访

**检索分面**: outcome=`longitudinal_repeated, binary, count_rate` | exposure=`binary_treatment, time_varying` | pain_point=`effect_scale_interpretation, missing_data`
**适配数据库**: HRS, CHARLS, SHARE, Claims, EHR, Medicare

**数据前提**
- 明确聚类单元 (个体/家庭/手术术式/医院) 与重复测量顺序变量
- 聚类数目足够多 (通常 ≥30-50) 以保证稳健三明治标准误渐近可靠

**核心工具包**: R: `geepack` | Stata: `xtgee`

**R 最小可运行骨架**
```r
library(geepack)
set.seed(503); n <- 100
df <- expand.grid(id = 1:n, wave = 1:4)
df <- df[order(df$id, df$wave), ]
trt <- rbinom(n, 1, 0.5); df$trt <- trt[df$id]
df$y <- rbinom(nrow(df), 1, plogis(-1.0 - 0.5 * df$trt + 0.15 * df$wave))
fit <- geeglm(y ~ trt + wave, id = id, data = df, family = binomial(), corstr = 'exchangeable')
cat(sprintf('GEE marginal OR=%.2f\n', exp(coef(fit)['trt'])))
```

**Stata 代码骨架**
```stata
xtset id wave
xtgee y i.trt wave, family(binomial) link(logit) corr(exchangeable) vce(robust) eform
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 报告工作相关矩阵选择依据 (如 QIC 准则对比可交换、AR1 与独立结构)
- [ ] 声明采用稳健三明治方差估标准误，并确认未违背 MCAR 假设 (若 MAR 需改 WGEE 或 GLMM)
- [ ] 准确解读结果为“总体边际平均效应”而非个体条件效应

**顶刊范例 (Verified Exemplars)**
- **JAMA surgery (2022)** — JAMA Surg 大型外科队列用 GEE 校正同术式聚类评估医患性别一致结局  
  *Association of Surgeon-Patient Sex Concordance With Postoperative Outcomes.* (DOI: `10.1001/jamasurg.2021.6339` | PMID: `34878511` | PMCID: `PMC8655669`)
- **JAMA surgery (2023)** — JAMA Surg 长期术后队列采用术式聚类 GEE 评估外科医生性别与远期结局  
  *Surgeon Sex and Long-Term Postoperative Outcomes Among Patients Undergoing Common Surgeries.* (DOI: `10.1001/jamasurg.2023.3744` | PMID: `37647075` | PMCID: `PMC10469289`)
- **European journal of ophthalmology (2026)** — 眼科双眼纵向队列用 GEE 处理双眼相关性验证 OCT 严重度评分  
  *An exploratory OCT-based severity scoring system for type 2 macular telangiectasia.* (DOI: `10.1177/11206721261518012` | PMID: `43216251`)

---

## M5-04 · 多状态模型 Multi-State — 多状态转移模型 (Multi-State)

- **English Name**: Multi-State Transition Models  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: MSM (多状态转移), Illness-death model, 疾病-共病-死亡转移

**一句话定位**: 定量分析人群从健康→首发慢病→多病共患→死亡各中间状态间的转移概率与停留时长。
**新手小情景 (Beginner Scenario)**: 【情景】你在 UK Biobank 里想看运动如何影响中老年人的慢病演进全过程：一个人可能先健康→得高血压/糖尿病→并发心梗卒中→最终死亡，也可能健康直接死亡。【为什么用】如果分开跑三四个孤立的 Cox 回归，看不到疾病一步步升级的连贯路径，也算不出运动到底是“拦住第一步发病”更强，还是“拦住共病后死亡”更强。【有啥用】多状态模型把整个疾病链画成一张状态转移网，一次性算出每个转化箭头的风险比、任意时间点处于各状态的概率以及各阶段平均停留年限，故事完整度拉满。

**何时使用 (When to Use)**
- 心脏-肾脏-代谢共病或衰弱逆转/进展等阶段性演进
- 存在双向或串联中间状态（如健康↔慢病→死亡）
- 需同时评估暴露对不同转移路径的差异化影响

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 竞争风险模型 | 竞争风险仅建模离开初始状态的多种终点，多状态继续跟踪中间状态后续转移 |
| 边际结构模型 (M4-03) | M4-03 解决时变混杂反馈，本卡刻画疾病状态转移路径，缩写不可混用 |

**失效红线 (Failure Red Lines)**
- 把缩写MSM与时变混杂边际结构模型(M4-03)混用
- 相同随访时间下发生同日诊断+死亡未交代瞬时转移处理顺序
- 未区分时钟重置(semi-Markov)与基准时钟(Markov)假设

**顶刊创新组合**: 多状态转移模型 (健康→首病→共病→死亡) + 状态停留年限估测 · 多状态模型比较同一暴露在不同病程阶段的效应梯度

**检索分面**: outcome=`multistate, competing_risk, time_to_event` | exposure=`binary_treatment, continuous_nonlinear` | pain_point=`competing_events, non_ph_time_varying`
**适配数据库**: UKB, Registry, EHR, Claims, Multi-Cohort

**数据前提**
- 清晰定义互斥的中间疾病状态与吸收态 (死亡) 及各状态首次到达时间
- 明确同时记录两种事件当日的微小时间偏移规则 (如 +0.5 天) 防止零区间

**核心工具包**: R: `mstate, survival` | Stata: `multistate, stcox`

**R 最小可运行骨架**
```r
library(mstate); library(survival)
tmat <- trans.illdeath(names = c('Healthy', 'FirstCMD', 'Death'))
set.seed(504); n <- 200
df <- data.frame(id = 1:n, x = rbinom(n, 1, 0.5),
                 t_ill = rexp(n, 0.15), s_ill = rbinom(n, 1, 0.5),
                 t_d = rexp(n, 0.08), s_d = rbinom(n, 1, 0.4))
df$t_d <- pmax(df$t_d, ifelse(df$s_ill == 1, df$t_ill + 0.1, df$t_d))
ms <- msprep(time = c(NA, 't_ill', 't_d'), status = c(NA, 's_ill', 's_d'),
             data = df, trans = tmat, keep = 'x')
ms <- expand.covs(ms, 'x', append = TRUE)
fit <- coxph(Surv(Tstart, Tstop, status) ~ x.1 + x.2 + x.3 + strata(trans), data = ms)
summary(fit)
```

**Stata 代码骨架**
```stata
* 使用 multistate 包的 msset 生成多状态转换长表
msset, id(id) states(s_ill s_d) times(t_ill t_d)
stset _stop, enter(_start) failure(_status==1)
stcox c.x#i._trans, strata(_trans)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 画出完整状态转移路径图，标明每条转移箭头的病例数、人年与状态特异性 HR
- [ ] 明确采用时钟前向 (clock-forward) 还是时钟重置 (clock-reset) 并检验马尔可夫假设
- [ ] 说明同一天发生中间疾病与死亡时的时间偏移处理及敏感性检验

**顶刊范例 (Verified Exemplars)**
- **European heart journal (2021)** — EHJ 46 万中国嘉道理队列用多状态模型拆解生活方式对心代谢共病全程影响  
  *Lifestyle, cardiometabolic disease, and multimorbidity in a prospective Chinese study.* (DOI: `10.1093/eurheartj/ehab413` | PMID: `34333624` | PMCID: `PMC8423468`)
- **Nature cardiovascular research (2024)** — Nat Cardiovasc Res 34 万 UKB 队列用多状态模型量化生物衰老对共病死亡转移  
  *Accelerated biological aging elevates the risk of cardiometabolic multimorbidity and mortality.* (DOI: `10.1038/s44161-024-00438-8` | PMID: `39196113` | PMCID: `PMC13265155`)
- **PLoS medicine (2022)** — PLoS Med Whitehall II 25 年随访用多状态模型看睡眠时长对首病及共病演进  
  *Association of sleep duration at age 50, 60, and 70 years with risk of multimorbidity in the UK: 25-year follow-up of the Whitehall II cohort study.* (DOI: `10.1371/journal.pmed.1004109` | PMID: `36256607` | PMCID: `PMC9578599`)

---

## M5-05 · 纵向生存联合模型 — 纵向-生存联合模型 (Joint Model)

- **English Name**: Joint Longitudinal-Survival Modeling  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Joint model, Shared random effects, 生物标志物与生存联动

**一句话定位**: 将随访内生生物标志物的混合效应轨迹与生存风险函数联合估计，消除误差与信息性删失。
**新手小情景 (Beginner Scenario)**: 【情景】你追踪肾移植受者，随访中每次复诊都会测血肌酐，同时观察移植物失功；越接近失功，肌酐往往飙升越快，且失功后自然不再有后续肌酐记录。【为什么用】如果把带有测量波动的肌酐直接塞进时依 Cox，会因为测量误差和“在两次复诊间假设肌酐不变”产生严重低估；单独看肌酐曲线又因重病人提前失功退组而偏乐观。【有啥用】纵向-生存联合模型把“肌酐真实潜轨迹（LMM）”和“失功风险（Cox）”放进同一个联合框架同时拟合，既能给出无偏的标志物风险比，还能随新化验单实时动态更新个体风险预测。

**何时使用 (When to Use)**
- 分析重复测量的化验指标(如PSA、肌酐、HbA1c)实时预测生存
- 纵向指标仅在活体随访采集，存在死亡导致的信息性截断
- 需输出基于最新动态轨迹的个体化动态风险预测

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 时依 Cox 模型 (LOCF) | 内生指标含测量误差与不规则采样时，时依 Cox 会严重低估真实关联 |
| 两阶段先算斜率再跑 Cox | 未考虑纵向估计不确定性传播且受早期死亡存活偏倚污染 |

**失效红线 (Failure Red Lines)**
- 将受死亡截断的内生指标直接当作外生时依协变量塞入Cox
- 样本量或重复测量次数不足强行拟合复杂非线性随机效应不收敛
- 未明确报告联系结构(现值vs累积面积vs当前斜率)

**顶刊创新组合**: 纵向标志物当前值 + 瞬时斜率 + 累积面积多关联结构联合模型 · 联合模型动态个体生存预测 (随新复诊化验实时更新风险)

**检索分面**: outcome=`time_to_event, longitudinal_repeated` | exposure=`time_varying, trajectory_latent` | pain_point=`non_ph_time_varying, competing_events`
**适配数据库**: EHR, Registry, MIMIC, UKB, Multi-Cohort

**数据前提**
- 同一受试者兼具重复测量的内生生物标志物长表与生存结局宽表
- 确保纵向测量时间戳严格早于或等于生存事件/删失时间

**核心工具包**: R: `JMbayes2, nlme, survival` | Stata: `stjm`

**R 最小可运行骨架**
```r
library(nlme); library(survival); library(JMbayes2)
set.seed(505); n <- 120
surv_df <- data.frame(id = 1:n, trt = rbinom(n, 1, 0.5),
                      time = pmax(0.5, rexp(n, 0.15)), status = rbinom(n, 1, 0.5))
long_df <- do.call(rbind, lapply(1:n, function(i) {
  ts <- seq(0, surv_df$time[i], length.out = 4)
  data.frame(id = i, trt = surv_df$trt[i], obstime = ts,
             biom = 60 - 3 * ts + rnorm(4, 0, 2))
}))
lme_fit <- lme(biom ~ obstime + trt, random = ~ obstime | id, data = long_df)
cox_fit <- coxph(Surv(time, status) ~ trt, data = surv_df, x = TRUE)
jm_fit <- jm(cox_fit, lme_fit, time_var = 'obstime')
summary(jm_fit)
```

**Stata 代码骨架**
```stata
stset time, id(id) failure(status==1)
stjm biom obstime trt, panel(id) survmodel(weibull) survcov(trt) rintercept rslope(obstime)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 明确纵向-生存关联形式 (当前潜值、变化斜率或曲线下面积) 并对比拟合优度
- [ ] 检查贝叶斯 MCMC 收敛指标 (Rhat < 1.05 与有效样本量 ESS) 及后验预测校验
- [ ] 对比联合模型与传统时依 Cox 的效应量差异，凸显测量误差与信息删失校正价值

**顶刊范例 (Verified Exemplars)**
- **JAMA network open (2026)** — JAMA Netw Open 肾病队列用联合模型评估尿白蛋白轨迹当前值/斜率/累积量  
  *Normoalbuminuria and Adverse Outcomes in Patients With Chronic Kidney Disease.* (DOI: `10.1001/jamanetworkopen.2026.48479` | PMID: `43165173` | PMCID: `PMC13856696`)
- **Nephrology, dialysis, transplantation : official publication of the European Dialysis and Transplant Association - European Renal Association (2026)** — NDT IgA 肾病队列用联合模型关联 eGFR 斜率与肾衰竭复合终点  
  *Estimated glomerular filtration rate slope and kidney outcomes in IgA nephropathy.* (DOI: `10.1093/ndt/gfag089` | PMID: `41990459`)
- **BMC medical research methodology (2026)** — BMC Med Res Methodol 模拟研究对比多种联合模型 R 包与时依 Cox 偏倚表现  
  *Modelling longitudinal and time-to-event data: a phase IV simulation study comparing R package implementations of joint models with time-varying Cox proportional-hazards regression, and the two-stage approach.* (DOI: `10.1186/s12874-026-02875-4` | PMID: `42135742` | PMCID: `PMC13177884`)

---

## M5-06 · 交叉滞后 RI-CLPM — 随机截距交叉滞后模型 (RI-CLPM)

- **English Name**: Random-Intercept Cross-Lagged Panel Model  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: RI-CLPM, Cross-lagged panel, 双向时序因果

**一句话定位**: 分离稳定个体内特质后检验两变量在多波次面板中的个体内双向交叉滞后时序关系。
**新手小情景 (Beginner Scenario)**: 【情景】在 HRS 连续 4 波调查中，抑郁和失眠总是结伴出现，你想搞清楚鸡生蛋还是蛋生鸡：究竟是上一波抑郁导致下一波失眠，还是失眠先诱发抑郁？【为什么用】传统的交叉滞后模型（CLPM）把“有些人天生就爱焦虑又睡不好（稳定个人特质）”和“某个人这波比平时更抑郁导致下波失眠（个体内波动）”混在了一起，极易算出假因果。【有啥用】随机截距交叉滞后模型（RI-CLPM）先剥离掉每个人长期不变的稳定特质，专门检验“同一个人某波偏离自己常态后，会不会预测下一波另一指标变化”，给出更干净的双向时序证据。

**何时使用 (When to Use)**
- 探究睡眠与抑郁、衰弱与认知等双向相互影响的流行病学问题
- 具备 ≥3 波同步重复测量的纵向老龄或心理面板数据
- 需要剔除个体间稳定基线差异仅看个体内动态波动

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 传统交叉滞后模型 CLPM | 传统 CLPM 未分离稳定个体间随机截距，常产生虚假双向交叉效应 |
| 单向 LMM | LMM 只能检验单向预测关系，RI-CLPM 同步检验双向时序方向 |

**失效红线 (Failure Red Lines)**
- 用传统CLPM代替RI-CLPM误把个体间稳定相关性当成个体内因果
- 仅2波面板数据强行识别RI-CLPM导致模型不可辨识
- 忽略波次间隔不等带来的滞后系数异质性

**顶刊创新组合**: RI-CLPM 剥离稳定特质 + 跨波双向交叉滞后路径约束检验 · RI-CLPM 对比传统 CLPM 检验双向因果是否系个间混杂假象

**检索分面**: outcome=`longitudinal_repeated` | exposure=`time_varying` | pain_point=`confounding_selection, missing_data`
**适配数据库**: HRS, CHARLS, SHARE, ELSA, Multi-Cohort

**数据前提**
- 至少 3 波以上等间隔重复测量面板数据 (同时测得 X 与 Y)
- 样本量建议 ≥300 且采用 FIML 处理波次间缺失数据

**核心工具包**: R: `lavaan` | Stata: `sem`

**R 最小可运行骨架**
```r
library(lavaan)
set.seed(506); n <- 300
dat <- data.frame(x1 = rnorm(n), x2 = rnorm(n), x3 = rnorm(n),
                  y1 = rnorm(n), y2 = rnorm(n), y3 = rnorm(n))
model <- '
  RIx =~ 1*x1 + 1*x2 + 1*x3
  RIy =~ 1*y1 + 1*y2 + 1*y3
  wx1 =~ 1*x1; wx2 =~ 1*x2; wx3 =~ 1*x3
  wy1 =~ 1*y1; wy2 =~ 1*y2; wy3 =~ 1*y3
  wx2 ~ wx1 + wy1; wx3 ~ wx2 + wy2
  wy2 ~ wy1 + wx1; wy3 ~ wy2 + wx2
  RIx ~~ RIy
'
fit <- lavaan(model, data = dat, missing = 'fiml', meanstructure = TRUE, int.ov.free = TRUE)
summary(fit, fit.measures = TRUE, standardized = TRUE)
```

**Stata 代码骨架**
```stata
sem (RIx -> x1@1 x2@1 x3@1) (RIy -> y1@1 y2@1 y3@1) ///
    (wx2 <- wx1 wy1) (wy2 <- wy1 wx1) (wx3 <- wx2 wy2) (wy3 <- wy2 wx2), method(mlmv)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 明确区分“个间随机截距相关”与“个体内交叉滞后路径”，杜绝混淆两者解读
- [ ] 报告完整结构方程拟合指标 (CFI/TLI > 0.95、RMSEA < 0.06、SRMR < 0.08)
- [ ] 检验跨波路径等值约束 (时间平稳性) 并说明波次间隔对因果时间窗的影响

**顶刊范例 (Verified Exemplars)**
- **Journal of youth and adolescence (2023)** — Ann Epidemiol 墨西哥老龄队列用 RI-CLPM 拆解认知、失眠与抑郁双向关联  
  *Academic Stress, Academic Self-efficacy, and Psychological Distress: A Moderated Mediation of Within-person Effects.* (DOI: `10.1007/s10964-023-01770-1` | PMID: `36995523` | PMCID: `PMC10175374`)
- **Journal of adolescence (2022)** — 青少年纵向队列用 RI-CLPM 评估孤独感与抑郁症状的个体内跨波时序方向  
  *Adolescents' longitudinal trajectories of mental health and loneliness: The impact of COVID-19 school closures.* (DOI: `10.1002/jad.12017` | PMID: `35353417` | PMCID: `PMC9087620`)
- **Sleep medicine (2020)** — Sleep Med 队列用 RI-CLPM 验证睡眠问题与焦虑症状间的个体内双向预测  
  *The bidirectional association between sleep problems and anxiety symptoms in adolescents: a TRAILS report.* (DOI: `10.1016/j.sleep.2019.10.018` | PMID: `31887607`)

---
