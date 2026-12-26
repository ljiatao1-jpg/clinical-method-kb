# M4 · 时变混杂与动态方案 (Time-Varying Confounding & Dynamic Regimes)

> **Track**: Main Track | **卡片数**: 5（已填充核心卡 5 / 待补范例 0）
> **定位说明**: 解决治疗-混杂反馈、宽限期永生时间与动态序贯治疗策略评估。

---

## M4-01 · 目标试验模拟 TTE — 目标试验模拟 (TTE)

- **English Name**: Target Trial Emulation (TTE)  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Target trial emulation, Specifying protocol, 观察性试验模拟

**一句话定位**: 用显式随机试验方案（入排、策略、T0、随访、对比）对齐观察性数据消除设计偏倚。
**新手小情景 (Beginner Scenario)**: 【情景】你想用医院十年历史病历回答一个原本该做 RCT 的临床难题：“无症状重度瓣膜狭窄，立刻手术还是先观察？”【为什么用】新手拿回顾性病历分析时，最容易在起点对齐、入排标准和分组时点上偷换概念，悄悄引入永生时间和选择偏倚，导致结论和真实 RCT 相反。【有啥用】目标试验模拟（TTE）逼着你先在纸上写好一份“假想随机试验方案”（谁能进、哪天算第 0 天、具体治疗策略和随访终点），再按表严丝合缝映射到数据库，从源头杜绝设计错位。

**何时使用 (When to Use)**
- 利用大型 EHR 或队列回答尚无 RCT 结论的临床比较疗效问题
- 同时存在永生时间、现患用药与适应证混杂风险
- 需与审稿人逐条对照目标试验七大核心要素表

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 传统回溯性队列 Cox | 传统队列常模糊 T0 与洗脱期，TTE 强制新用药者与三时点对齐 |
| 克隆删失加权 CCW | TTE 是总方法框架；当策略含宽限期时具体用 CCW 落地 |

**失效红线 (Failure Red Lines)**
- 只口头宣称TTE却仍混入现患用药者(prevalent users)
- 资格判定、治疗分配与随访起点T0未同日对齐
- 缺乏活性对照(active comparator)导致健康使用者偏倚

**顶刊创新组合**: TARGET 规范 TTE 方案表 + 新用药活性对照 + 阴性对照结局 · 多中心去中心化 EHR 网络并行 TTE + 随机效应 Meta 合并

**检索分面**: outcome=`time_to_event, binary` | exposure=`binary_treatment, time_varying` | pain_point=`time_zero_immortal, confounding_selection`
**适配数据库**: EHR, TriNetX, CPRD, Medicare, Claims, Registry

**数据前提**
- 事前明确写出假想 RCT 七要素协议表 (入排/策略/分配/T0/结局/对比/分析)
- 验证入排资格、暴露启动与随访起点在同一时间零点 T0 严格对齐

**核心工具包**: R: `survival, MatchIt, dplyr` | Stata: `teffects, stcox`

**R 最小可运行骨架**
```r
library(survival); library(MatchIt); library(dplyr)
set.seed(401); n <- 500
raw <- data.frame(id = 1:n, age = rnorm(n, 64, 9), prior_event = rbinom(n, 1, 0.1),
                  arm = rbinom(n, 1, 0.45), fu = rexp(n, 0.12), ev = rbinom(n, 1, 0.35))
elig <- raw %>% filter(age >= 50, prior_event == 0)
m <- matchit(arm ~ age, data = elig, method = 'nearest', caliper = 0.2)
md <- match.data(m)
fit <- coxph(Surv(fu, ev) ~ arm, data = md, cluster = subclass)
cat(sprintf('TTE matched n=%d, ITT HR=%.2f\n', nrow(md), exp(coef(fit)['arm'])))
```

**Stata 代码骨架**
```stata
keep if age >= 50 & prior_event == 0
logit arm age c1 c2
predict ps, pr
gen sw = cond(arm==1, 1/ps, 1/(1-ps))
stset fu, failure(ev==1)
stcox i.arm [pw=sw], vce(robust)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 正文或 Table 1 必须给出“目标试验 vs 观察性模拟”七要素并排对照协议表
- [ ] 明确区分模拟的是意向性治疗效应 (ITT) 还是符合方案效应 (Per-Protocol)
- [ ] 逐项核查是否存在资格认定、暴露分配与随访起点错位 (永生/现患偏倚)

**顶刊范例 (Verified Exemplars)**
- **EBioMedicine (2026)** — EBioMedicine 四大去中心化 EHR 网络并行 TTE 筛选阿尔茨海默老药新用  
  *Discovering repurposable drugs for Alzheimer's disease and related dementias: target trial emulation using decentralised real-world data.* (DOI: `10.1016/j.ebiom.2026.106466` | PMID: `42697072` | PMCID: `PMC13572180`)
- **Ophthalmology (2026)** — Ophthalmology 多中心队列用 TTE + PSM 对比早产儿视网膜病变抗 VEGF 与激光  
  *Neurodevelopmental Outcomes After Anti-VEGF vs Laser for Retinopathy of Prematurity.* (DOI: `10.1016/j.ophtha.2026.12.006` | PMID: `43166801`)
- **PLoS medicine (2026)** — PLoS Medicine 实体瘤队列采用 TTE 对比 SSRI 与苯二氮卓联合免疫检查点疗效  
  *Selective serotonin reuptake inhibitors and immune checkpoint blockade in solid tumors: A target trial emulation with pan-cancer transcriptomic analyses.* (DOI: `10.1371/journal.pmed.1005262` | PMID: `42809593` | PMCID: `PMC13645231`)

---

## M4-02 · 克隆删失加权 CCW — 克隆-删失-加权 (CCW)

- **English Name**: Clone-Censor-Weighting (CCW)  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Clone censor weighting, Grace period emulation, 宽限期策略模拟

**一句话定位**: 在 T0 将个体克隆至各治疗策略臂，随访偏离策略即人工删失并用 IPCW 校正选择偏倚。
**新手小情景 (Beginner Scenario)**: 【情景】你想比较癌症确诊后“6 个月内完成放疗”与“不做放疗”的生存率，现实中患者可能在第 1 个月或第 5 个月才开始放疗，存在 6 个月宽限期。【为什么用】如果在第 0 天不知道谁会在未来 6 个月内放疗，靠事后结果去分组会触发严重永生时间偏倚；砍掉前 6 个月又会丢失早期死亡信息。【有啥用】克隆-删失-加权（CCW）在确诊当天把每人“克隆”成两份同时放进两组，随访中哪份违背了对应策略就立刻人工删失，再用逆概率加权补回删失带来的选择偏倚，无偏对比宽限期策略。

**何时使用 (When to Use)**
- 临床对比“确诊后3个月内启动治疗”与“延迟/不启动”
- 策略存在宽限期 (grace period) 且初始无法确定最终归属
- 防止按未来是否完成治疗分组引入严重永生时间偏倚

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| Landmark 分析 | CCW 保留 T0 起所有事件避免丢样，并可通过 IPCW 还原无删失总体 |
| 标准 PSM/IPTW | 当暴露在随访窗口动态发生而非 T0 瞬间确定时标准 PSM 失效 |

**失效红线 (Failure Red Lines)**
- 人为删失后未加IPCW逆概率删失权重造成严重选择偏倚
- 克隆后样本翻倍却直接用常规SE而未做个体聚类Bootstrap
- 未定义清晰的策略偏离规则与宽限期边界

**顶刊创新组合**: CCW 宽限期模拟 + 稳定化时变 IPCW + 非参数 Bootstrap 置信区间 · CCW 与 Landmark 敏感性并列核验不同宽限期窗口

**检索分面**: outcome=`time_to_event` | exposure=`time_varying, binary_treatment` | pain_point=`time_zero_immortal, confounding_selection`
**适配数据库**: EHR, Registry, SEER, Claims, MIMIC

**数据前提**
- 干预策略含宽限期 (如确诊后 3/6 个月内启治) 且个体起治时间各异
- 记录宽限期内随访各时间窗的时变协变量以构建人工删失逆概率权重

**核心工具包**: R: `survival, dplyr` | Stata: `expand, stcox`

**R 最小可运行骨架**
```r
library(survival); library(dplyr)
set.seed(402); n <- 200; grace <- 3
dat <- data.frame(id = 1:n, age = rnorm(n, 65, 8), fu = pmax(1, ceiling(rexp(n, 0.15))),
                  ev = rbinom(n, 1, 0.5), trt_t = ifelse(runif(n) < 0.5, sample(1:4, n, TRUE), 99))
arm1 <- dat %>% mutate(arm = 1, cens_t = ifelse(trt_t > grace, grace, fu),
                       fu_c = pmin(fu, cens_t), ev_c = ifelse(fu <= cens_t, ev, 0))
arm0 <- dat %>% mutate(arm = 0, cens_t = ifelse(trt_t <= fu, trt_t, fu),
                       fu_c = pmin(fu, cens_t), ev_c = ifelse(fu < trt_t, ev, 0))
clones <- bind_rows(arm1, arm0) %>% mutate(art_cens = as.integer(ev_c == 0 & fu_c < fu))
p_unc <- 1 - pmin(pmax(fitted(glm(art_cens ~ arm + age, family = binomial(), data = clones)), 0.05), 0.95)
clones$ipcw <- 1 / p_unc
fit <- coxph(Surv(fu_c, ev_c) ~ arm + age, weights = ipcw, cluster = id, data = clones)
cat(sprintf('CCW weighted HR=%.2f\n', exp(coef(fit)['arm'])))
```

**Stata 代码骨架**
```stata
expand 2, gen(arm)
* 按各臂策略定义人工删失时间 fu_c 与标志 art_cens 后估计 IPCW
logit art_cens i.arm age c1
predict p_c, pr
gen ipcw = 1 / (1 - p_c)
stset fu_c, failure(ev_c==1)
stcox i.arm age [pw=ipcw], vce(cluster id)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 因为个体被克隆为两份，置信区间必须用集群 Bootstrap (按原始 id 重抽) 或稳健方差
- [ ] 清晰交代人工删失规则、时变 IPCW 权重模型及权重分布截尾阈值
- [ ] 补充改变宽限期长度 (如 3 vs 6 个月) 的敏感性分析

**顶刊范例 (Verified Exemplars)**
- **JAMA network open (2026)** — JAMA Netw Open 结直肠癌队列用 CCW+稳定 IPCW 模拟 6 个月他汀启治宽限期  
  *Statin Initiation and Mortality After Colorectal Cancer Treatment.* (DOI: `10.1001/jamanetworkopen.2026.33680` | PMID: `42742942` | PMCID: `PMC13579435`)
- **JAMA network open (2026)** — JAMA Netw Open 无症状重度二尖瓣反流用 CCW 评估早期手术长期生存获益  
  *Early Mitral Valve Surgery and Survival in Asymptomatic Severe Primary Mitral Regurgitation.* (DOI: `10.1001/jamanetworkopen.2026.37061` | PMID: `42832200` | PMCID: `PMC13639776`)
- **Clinical epidemiology (2026)** — Clin Epidemiol 方法学专论系统阐释 CCW 的起点对齐、分类与纳入要点  
  *When to Start, How to Classify, and Whom to Include: A Methodological Assessment and Illustrative Example of the Clone-Censor-Weight Approach for Evaluating Intervention Timing in Observational Studies.* (DOI: `10.2147/clep.s618946` | PMID: `42801249` | PMCID: `PMC13615852`)

---

## M4-03 · 边际结构模型 MSM — 边际结构模型 (MSM)

- **English Name**: Marginal Structural Models (MSM)  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: MSM (时变混杂), Marginal structural Cox model, 时依 IPTW/IPCW

**一句话定位**: 用时依逆概率治疗与删失权重 (IPTW×IPCW) 解决“既往治疗影响后续混杂”的反馈偏倚。
**新手小情景 (Beginner Scenario)**: 【情景】在 ICU 里研究连续多日使用糖皮质激素对脓毒症死亡率的影响：第 2 天乳酸升高会促使医生加激素，而第 1 天打的激素本身又会改变第 2 天的乳酸水平。【为什么用】这时“乳酸”既是后续用药的混杂因素，又是既往用药的中间结果；如果把随访期乳酸直接放进常规回归调整，会把激素原本通过降乳酸起效的那部分疗效给错误扣掉。【有啥用】边际结构模型（MSM）不把时变混杂塞进结局模型，而是用每天的逆概率治疗和删失权重把治疗与时变混杂解耦，正确估出持续用药方案的净因果效应。

**何时使用 (When to Use)**
- 纵向随访中治疗状态动态切换且受既往化验/病情影响
- 既往治疗本身会改变后续生物指标(治疗-混杂反馈)
- 需估计持续治疗策略 vs 持续未治疗策略的边际因果效应

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 传统时依协变量 Cox | 将受既往治疗影响的混杂直接入 Cox 会阻断中介并引入对撞偏倚 |
| 参数 G-formula | MSM 仅建暴露/删失权重模型；G-formula 需对全部时变混杂建联合参数模型 |

**失效红线 (Failure Red Lines)**
- 直接将Bare 'MSM'与多状态模型混淆
- 使用非稳定时依权重且随访波次长导致权重累积爆炸
- 漏掉失访或死亡引起的IPCW删失权重校正

**顶刊创新组合**: 稳定化时变 IPTW × IPCW 边际结构 Cox 模型 · MSM 与传统时依 Cox 及 G-formula 三模型互验反馈偏倚

**检索分面**: outcome=`time_to_event, longitudinal_repeated` | exposure=`time_varying` | pain_point=`non_ph_time_varying, confounding_selection`
**适配数据库**: EHR, MIMIC, Claims, Registry, CPRD

**数据前提**
- 多时点离散人-期面板长表，同时记录每期暴露与受既往暴露影响的时变混杂
- 检查每期累积乘积权重均值接近 1 且无极端权重主导估计

**核心工具包**: R: `survival, ipw` | Stata: `logit, stcox`

**R 最小可运行骨架**
```r
library(survival); library(ipw)
set.seed(403); n <- 200; Tmax <- 4
df <- expand.grid(id = 1:n, t = 1:Tmax)
df <- df[order(df$id, df$t), ]
df$L <- rnorm(nrow(df)); df$A <- rbinom(nrow(df), 1, plogis(0.4 * df$L))
df$tstart <- df$t - 1; df$tstop <- df$t; df$Y <- rbinom(nrow(df), 1, 0.08)
w <- ipwtm(exposure = A, family = 'binomial', link = 'logit',
           numerator = ~ 1, denominator = ~ L, id = id, timevar = t,
           type = 'all', trunc = 0.01, data = df)
fit <- coxph(Surv(tstart, tstop, Y) ~ A, weights = w$weights.trunc, cluster = id, data = df)
summary(fit)
```

**Stata 代码骨架**
```stata
logit A L_t L_lag A_lag t
predict p_den, pr
logit A A_lag t
predict p_num, pr
gen sw_t = cond(A==1, p_num/p_den, (1-p_num)/(1-p_den))
bysort id (t): gen sw = exp(sum(ln(sw_t)))
stcox i.A [pw=sw], vce(cluster id)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 明确画出 DAG 说明哪几个时变变量属于“受既往暴露影响的混杂因素”
- [ ] 报告稳定化权重 (分子为基线/既往暴露模型) 的均值、中位数、极值及 1%/99% 截尾结果
- [ ] 使用聚类稳健方差或按个体 id 的非参数 Bootstrap 构造置信区间

**顶刊范例 (Verified Exemplars)**
- **The Lancet. Public health (2026)** — Lancet Public Health 出生队列用 IPW-MSM 评估童年期时变噪声暴露效应  
  *Residential noise exposure and children's emotional and behavioural difficulties in France: a birth cohort study.* (DOI: `10.1016/s2468-2667(26)00128-3` | PMID: `42480566` | PMCID: `PMC13752250`)
- **American journal of epidemiology (2026)** — AJE 流感队列并列比较 MSM、传统 Cox 与嵌套方案评估化学预防效应  
  *Leukotriene-modifying agent chemoprophylaxis for severe influenza illness: a multi-approach study.* (DOI: `10.1093/aje/kwag072` | PMID: `41921057` | PMCID: `PMC13231862`)
- **EClinicalMedicine (2026)** — EClinicalMedicine 瑞典全国队列用 IPTW-MSM 对比三类降糖药卒中风险  
  *The effect of SGLT2 inhibitors, GLP-1 receptor agonists, or DPP-4 inhibitors on stroke risk in type 2 diabetes: a nationwide longitudinal cohort study in Sweden with contextualisation analysis.* (DOI: `10.1016/j.eclinm.2026.104220` | PMID: `42831062` | PMCID: `PMC13634272`)

---

## M4-04 · 参数 G-formula — 参数 G-公式 (Parametric G-Formula)

- **English Name**: Parametric G-Formula  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Parametric g-formula, Dynamic treatment regime, 反事实干预模拟

**一句话定位**: 通过拟合整套时变混杂与结局条件模型，蒙特卡洛模拟反事实动态干预下的长期累积风险。
**新手小情景 (Beginner Scenario)**: 【情景】你在 15 年纵向队列里想回答一个更贴近现实的政策问题：“如果把所有高血压患者的收缩压长期控在 130 以下，同时鼓励戒烟，15 年累计卒中率会降多少？”【为什么用】传统回归只能给一个抽象的“收缩压每降 10 mmHg 的 HR”，回答不了多因素联合、随时间动态达标调整下的真实长期绝对风险变化。【有啥用】参数 G-formula 先用数据拟合出协变量、暴露和结局随时间演变的规律，再在电脑里做蒙特卡洛“平行宇宙”模拟，直接算出坚持某套动态干预 15 年后的绝对风险与风险差。

**何时使用 (When to Use)**
- 评估“若全人群血压/血糖持续达标或按阈值启药”的累积风险
- 随访波次多、动态阈值干预规则复杂且时变反馈强
- 需要直接比较多个持续动态生活/药物干预策略的绝对风险差

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 边际结构模型 MSM | G-formula 自然支持阈值触发型动态方案且不惧权重发散，但依赖多模型参数正确性 |
| 标准多变量回归 | 普通回归无法处理受暴露影响的中间混杂，G-formula 通过前向积分模拟化解 |

**失效红线 (Failure Red Lines)**
- 未将模拟生成的自然病程(natural course)风险与实测KM对比校验
- 模型设定过于僵化导致G-null悖论产生假性效应
- 忽略非参数Bootstrap导致置信区间严重偏窄

**顶刊创新组合**: 参数 G-formula 反事实动态策略模拟 + 自然病程拟合检验 · G-formula 多因素联合生活方式干预 + 竞争死亡处理

**检索分面**: outcome=`time_to_event, continuous` | exposure=`time_varying` | pain_point=`non_ph_time_varying, effect_scale_interpretation`
**适配数据库**: UKB, HRS, CHARLS, EHR, Registry, Multi-Cohort

**数据前提**
- 多波次纵向人-期长表，包含完整时变混杂、时变暴露与结局/竞争死亡时序
- 计算资源足以支持大样本蒙特卡洛模拟与 ≥200 次非参数 Bootstrap

**核心工具包**: R: `gfoRmula` | Stata: `gformula`

**R 最小可运行骨架**
```r
library(gfoRmula)
set.seed(404)
id <- rep(1:100, each = 4); t0 <- rep(0:3, times = 100)
L <- rnorm(400); A <- rbinom(400, 1, plogis(0.3 * L))
Y <- ifelse(t0 == 3, rbinom(400, 1, plogis(-2 - 0.5 * A + 0.4 * L)), 0)
obs <- data.frame(id = id, t0 = t0, L = L, A = A, Y = Y)
res <- gformula_survival(obs_data = obs, id = 'id', time_name = 't0',
  outcome_name = 'Y', covnames = c('L', 'A'), covtypes = c('normal', 'binary'),
  covparams = list(covmodels = c(L ~ lag1_A, A ~ L)),
  ymodel = Y ~ A + L, intvars = list('A'), interventions = list(list(c(static, rep(1, 4)))),
  int_descript = c('Always treat'), nsimul = 500, nsamples = 0, seed = 404)
print(res)
```

**Stata 代码骨架**
```stata
gformula Y L A, id(id) t(t0) outcome(Y) commands(L: regress, A: logit, Y: logit) ///
  equations(L: lag1_A, A: L, Y: A L) intvars(A) interventions(A: A=1) samples(200)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 必须展示“自然病程 (Natural Course) 模拟曲线 vs 实际观测曲线”吻合度检验图
- [ ] 同时汇报长期绝对累积风险、风险差 (RD) 及风险比 (RR) 与 Bootstrap 95%CI
- [ ] 说明各时变协变量模型的排序敏感性以防范 G-null 悖论与模型误设

**顶刊范例 (Verified Exemplars)**
- **BMC medicine (2025)** — BMC Med UKB 队列用参数 G-formula 模拟健康饮食对污染相关慢病的 13 年减负  
  *A hypothetical intervention analysis for the effects of healthy dietary patterns on reducing major chronic diseases and mortality associated with air pollutant mixtures.* (DOI: `10.1186/s12916-025-04489-x` | PMID: `41286771` | PMCID: `PMC12642279`)
- **European heart journal (2026)** — EHJ ASCVD 队列用参数 G-formula 估 PCSK9i 5 年绝对风险降幅 ARR 与 RRR  
  *PCSK9 inhibitor treatment and outcomes in patients with atherosclerotic cardiovascular disease but without prior ischaemic events: an observational study.* (DOI: `10.1093/eurheartj/ehag176` | PMID: `41989103` | PMCID: `PMC13472681`)
- **American journal of epidemiology (2025)** — AJE 专题评述参数 G-formula 中自然病程拟合检验的现行实践与标准  
  *Evaluating natural course performance in parametric g-formula: review of current practice and illustration based on the United Autoworkers-General Motors cohort.* (DOI: `10.1093/aje/kwae410` | PMID: `39445377`)

---

## M4-05 · 滚动进入匹配 REM — 滚动进入与序贯试验匹配

- **English Name**: Rolling Entry / Sequential Trial Matching  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Sequential trial emulation, Rolling entry matching, 序贯试验嵌套

**一句话定位**: 在每个月/季度符合资格的时间点重复构建嵌套子试验并汇总，高效利用多次合格人时。
**新手小情景 (Beginner Scenario)**: 【情景】你在 5 年的门诊数据库里研究启用新药的疗效，很多患者在第 1 年还没达标，到了第 2 年或第 4 年才符合启药条件并开始吃药。【为什么用】如果只挑“首次入库那天”建队列，后面几年才新启药的大批患者全都白白浪费了，样本量和事件数严重缩水。【有啥用】滚动进入匹配（REM）相当于每个月或每个季度都重开一场新的嵌套小试验，把当月新启药者和当月同样符合条件但未启药者配对，最后把几十个小试验汇总，既对齐时间零点又大幅提效。

**何时使用 (When to Use)**
- 慢性病队列中患者在不同随访时期逐步满足用药或筛选标准
- 单次基线T0新用药者过少而对照者有多个合格时间点
- 模拟多轮序贯入组随机对照试验以提升统计检验效能

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 单一基线 T0 匹配 | 单次 T0 丢弃后续新达标者人时；序贯模拟复用各时间窗合格对照 |
| 克隆删失加权 CCW | CCW 用于单一起点后的宽限期归属，REM 用于跨多轮日历时间的重复入组 |

**失效红线 (Failure Red Lines)**
- 同一对照个体跨多轮被重复抽样却漏用个体聚类稳健/Bootstrap方差
- 各轮试验未按进入日历期或年龄分层对齐基线风险
- 将未来信息泄入早期子试验的协变量窗口

**顶刊创新组合**: 月度/季度序贯嵌套子试验 + 汇总加权 Cox/Pooled Logistic · 序贯目标试验 + 集群稳健方差处理同个体跨试验复用

**检索分面**: outcome=`time_to_event` | exposure=`binary_treatment, time_varying` | pain_point=`time_zero_immortal, confounding_selection`
**适配数据库**: EHR, Claims, Medicare, Registry, CPRD

**数据前提**
- 个体在纵向随访的多个日历周期内反复满足入组资格
- 需追踪原始个体 ID 以便在汇总分析时校正跨子试验相关性

**核心工具包**: R: `survival, dplyr` | Stata: `stcox`

**R 最小可运行骨架**
```r
library(survival); library(dplyr)
set.seed(405); n <- 250
trials <- lapply(1:6, function(m) {
  ids <- sample(1:n, 120)
  trt <- rbinom(120, 1, 0.25); age <- rnorm(120, 62, 8)
  fu <- rexp(120, rate = 0.1 * exp(-0.25 * trt + 0.02 * (age - 62)))
  data.frame(trial_m = m, id = ids, trt = trt, age = age, fu = fu, ev = rbinom(120, 1, 0.4))
})
pooled <- bind_rows(trials)
fit <- coxph(Surv(fu, ev) ~ trt + age + strata(trial_m), cluster = id, data = pooled)
cat(sprintf('Sequential trials pooled rows=%d, HR=%.2f\n', nrow(pooled), exp(coef(fit)['trt'])))
```

**Stata 代码骨架**
```stata
* 将每月嵌套子试验纵向 append 合并，保留原始 id 与 trial_m
stset fu, failure(ev==1)
stcox i.trt age, strata(trial_m) vce(cluster id)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 明确子试验起算间隔 (如逐月/逐季)、汇总加权方式及每人最多可入组次数
- [ ] 因为同一患者可反复作为多个子试验对照，必须用按原始 id 的聚类稳健方差或 Bootstrap
- [ ] 清晰界定跨子试验合并后的目标估计量 (固定效应加权 vs 按试验人数标化)

**顶刊范例 (Verified Exemplars)**
- **JAMA oncology (2026)** — JAMA Oncol 全国肺癌队列用月度序贯 TTE 评估 5 年后 CT 随访生存获益  
  *Chest Computed Tomography Receipt Beyond 5 Years After Lung Cancer Diagnosis and Survival.* (DOI: `10.1001/jamaoncol.2026.4659` | PMID: `43056125` | PMCID: `PMC13786098`)
- **Diabetes care (2026)** — Diabetes Care 糖尿病中心队列用月度序贯 TTE 评估综合管理项目血糖肾脏结局  
  *Enrollment in Unified Diabetes Care and Longitudinal Glycemic and Kidney Biomarkers: A Sequential Target Trial Emulation.* (DOI: `10.2337/dc26-2011` | PMID: `43070925`)
- **American journal of epidemiology (2026)** — AJE 方法学专论提出序贯目标试验模拟的“估计量优先”无模型定义框架  
  *On estimands in sequential target trial emulation.* (DOI: `10.1093/aje/kwag306` | PMID: `43122937`)

---
