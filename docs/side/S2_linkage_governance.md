# S2 · 多源链接与数据治理 (Multi-Source Linkage & Data Governance)

> **Track**: Side Track | **卡片数**: 4（已填充核心卡 4 / 待补范例 0）
> **定位说明**: 解决多库记录链接误差、跨国变量口径差异、波次对齐错位及信息性删失核查。

---

## S2-01 · 多库记录链接 — 多源记录链接与关联覆盖率治理

- **English Name**: Multi-Database Record Linkage Governance  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Record linkage, Probabilistic linkage, Linkage consent bias, 多库链接治理
- **Pitfall Stage**: `多源链接治理`

> **问题 (Problem)**: 将调查队列、医院住院登记、癌症登记与国家死因库拼接时出现匹配失败、重名错配或仅部分人群同意链接。
> **解法 (Solution)**: 明确汇报确定性/概率性链接键、匹配覆盖率、未成功链接人群的特征差异及对应的逆概率加权或局限讨论。

**一句话定位**: 规范队列与住院/死因登记库链接覆盖率审计，避免未链接者沉默错当未发病。
**新手小情景 (Beginner Scenario)**: 【情景】你把社区基线调查队列和医院住院登记、国家死因登记拼到一起追踪结局，但因为缺唯一身份证号，只能靠姓名、生日和邮编模糊链接，且有 15% 的人未签链接同意书。【为啥踩坑】漏匹配会让真实死掉的人在库里一直显示“存活”，重名错配会把别人的死亡挂错头；未同意链接人群往往健康状况更差，直接忽略会带来隐蔽选择偏倚。【怎么破】透明报告链接匹配率与未链接原因，把“链接成功 vs 失败人群”基线列张对比表，优先用高置信确定性规则并仅在完整链接子群中做敏感性复核。

**何时使用 (When to Use)**
- UKB/HRS/CHARLS 链接外部医保理赔、肿瘤或死因登记
- 部分地区或部分入组年份尚未完成数据回传链接
- 需区分“真未发生事件”与“未纳入链接范围失访”

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 单靠自报问卷随访 | 链接客观医疗登记避免回忆偏倚与死亡失访遗漏，但须严防区域覆盖缺口 |
| 直接把未匹配记录设为无事件 | 若整省/整年未接入外部库，设为0事件会系统低估真实发病率 |

**失效红线 (Failure Red Lines)**
- 将尚未完成医院记录链接的地区/年份直接当作零发病
- 未披露因未签链接同意书导致的样本选择偏倚
- 按不同链接数据源截止日期未分别设定行政删失上限

**顶刊创新组合**: 确定性优先 + Jaro-Winkler 概率兜底混合链接 + 未匹配人群基线核查 · 高置信匹配阈值敏感性分析检验链接误差稳健性

**检索分面**: outcome=`time_to_event, binary` | exposure=`binary_treatment, continuous_nonlinear` | pain_point=`database_sampling_bias, coding_phenotype_bias`
**适配数据库**: Registry, EHR, Claims, UKB, HRS, Multi-Cohort

**数据前提**
- 规范化清洗链接键 (去空格、统一拼写、生日格式与行政区划码)
- 保留未匹配及未同意链接人群的基线特征以量化链接选择偏倚

**核心工具包**: R: `dplyr` | Stata: `merge`

**R 最小可运行骨架**
```r
library(dplyr)
set.seed(1201)
base <- data.frame(id = 1:100, age = rnorm(100, 62, 8), linked = rbinom(100, 1, 0.85))
audit <- base %>% group_by(linked) %>% summarise(n = n(), mean_age = mean(age), .groups = 'drop')
cat(sprintf('Linkage rate=%.1f%%\n', 100 * mean(base$linked)))
print(audit)
```

**Stata 代码骨架**
```stata
merge 1:1 pid using death_registry.dta
gen linked = (_merge == 3)
tab linked
ttest age, by(linked)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 明确披露链接方式 (确定性/概率性/混合)、链接键字段、匹配阈值及整体链接成功率
- [ ] 在补充表展示“链接成功 vs 链接失败/未同意”人群基线对比以排查选择偏倚
- [ ] 在概率链接研究中评估不同置信阈值下主效应量变化，防范假匹配稀释效应

**顶刊范例 (Verified Exemplars)**
- **Global heart (2026)** — Global Heart 数字心电队列用概率记录链接拼接住院与死亡信息系统  
  *Tele-Electrocardiography and Mortality: Clinical Outcomes in Digital Electrocardiography Cohort-Data from Belo Horizonte, Brazil (CODE-BH).* (DOI: `10.5334/gh.1554` | PMID: `42180796` | PMCID: `PMC13196674`)
- **JAMA network open (2026)** — JAMA Netw Open 巴西亿人队列采用跨行政库大规模记录链接追踪儿童死亡  
  *Gestational Weight Gain and Mortality Among Children in Brazil.* (DOI: `10.1001/jamanetworkopen.2026.45176` | PMID: `43062829` | PMCID: `PMC13788490`)
- **Revista brasileira de epidemiologia = Brazilian journal of epidemiology (2025)** — 公共卫生数据集实证展示确定性与 Jaro-Winkler 概率混合记录链接流程  
  *Record linkage in public health datasets: a practical experience in a fast in-process analytical database.* (DOI: `10.1590/1980-549720250053` | PMID: `41337538` | PMCID: `PMC12667511`)

---

## S2-02 · 跨队列变量对齐 — 跨队列变量语义协调与量纲对齐

- **English Name**: Cross-Cohort Variable Harmonization  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Variable harmonization, Cross-cohort semantic alignment, 跨队列量纲对齐
- **Pitfall Stage**: `多源链接治理`

> **问题 (Problem)**: CHARLS、HRS、ELSA 与 SHARE 在教育分级、家庭收入、抑郁量表 (CES-D 8 vs 10 vs EURO-D) 上题项与截断值不同，直接合并生硬报错。
> **解法 (Solution)**: 采用国际老龄研究协调标准（如 Gateway to Global Aging 规则），按队列内分位数或经验证跨量表切点映射后再进入分析。

**一句话定位**: 协调跨国队列教育、经济与量表题项差异，严防测量口径不一制造假性跨国异质性。
**新手小情景 (Beginner Scenario)**: 【情景】你想联合美国 HRS、中国 CHARLS、欧洲 SHARE 三国老龄库做抑郁与卒中研究，打开变量表傻眼了：HRS 用 8 题 CES-D、CHARLS 用 10 题 CES-D、SHARE 用 12 题 EURO-D。【为啥踩坑】三个量表满分、题项和计分规则完全不同，如果直接拿原始总分拼在一起或乱套同一个截断值，跨国差异里一大半其实是“尺子刻度不一样”造的假象。【怎么破】优先使用 Gateway to Global Aging 官方协调版数据，按各量表各自经验证的临床切点统一定义二分类抑郁或库内标准化为 Z 分，并采用两阶段 Meta 合并。

**何时使用 (When to Use)**
- 同时分析 CHARLS、HRS、ELSA、SHARE 或多中心院内数据
- 不同队列采用的抑郁/认知/躯体功能量表条目数不一致
- 货币收入/教育年限受国情发展水平差异极强

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 强行取表面相同文字合并 | 表面文字一致但量表总分与切点完全不同，直接合并导致系统偏倚 |
| 队列各自独立发表不合并 | 通过规范化协调可做两阶段 IPD Meta 提升统计效能并检验普适性 |

**失效红线 (Failure Red Lines)**
- 把CES-D-8、CES-D-10和EURO-D直接当连续原分混池回归
- 用绝对美元/人民币收入未做购买力与队列内三分位标准化
- 忘记不同队列体检/空腹采血标准差异导致生化指标偏倚

**顶刊创新组合**: Gateway to Global Aging 官方协调变量 + 跨队列两阶段 IPD Meta · 各队列独立 Z 标准化/验证切点对齐 + 留一队列敏感性分析

**检索分面**: outcome=`binary, continuous, time_to_event` | exposure=`categorical_ordinal, continuous_nonlinear` | pain_point=`cross_cohort_pooling, coding_phenotype_bias`
**适配数据库**: HRS, CHARLS, SHARE, ELSA, Multi-Cohort, UKB

**数据前提**
- 逐项核对各队列量表题项数、记分方向、测量单位与参考周期差异
- 建立公开可追溯的跨队列变量映射对照表 (Crosswalk Table)

**核心工具包**: R: `dplyr` | Stata: `egen`

**R 最小可运行骨架**
```r
library(dplyr)
set.seed(1202)
df <- data.frame(cohort = rep(c('HRS_8', 'CHARLS_10', 'SHARE_12'), each = 100),
                 raw_score = c(rpois(100, 2.2), rpois(100, 8.5), rpois(100, 3.1)))
harm <- df %>% group_by(cohort) %>% mutate(
  z_dep = as.numeric(scale(raw_score)),
  high_dep = case_when(cohort == 'HRS_8' ~ raw_score >= 3,
                       cohort == 'CHARLS_10' ~ raw_score >= 10, TRUE ~ raw_score >= 4))
print(harm %>% summarise(prev = mean(high_dep), z_mean = round(mean(z_dep), 3)))
```

**Stata 代码骨架**
```stata
bysort cohort: egen z_dep = std(raw_score)
gen high_dep = (cohort==1 & raw_score>=3) | (cohort==2 & raw_score>=10) | (cohort==3 & raw_score>=4)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 在补充表逐列列出各队列原始变量名、量表版本、切点依据与协调转换规则
- [ ] 严禁将不同题项数或不同量表 (如 CES-D 8/10 与 EURO-D 12) 的原始总分直接合并
- [ ] 优先采用各库内部分析后两阶段合并，并用留一队列法检验异质性是否由单一库口径引起

**顶刊范例 (Verified Exemplars)**
- **JAMA (2020)** — JAMA 跨队列研究将不同抑郁量表统一协调至 CES-D 标尺评估心血管风险  
  *Association Between Depressive Symptoms and Incident Cardiovascular Diseases.* (DOI: `10.1001/jama.2020.23068` | PMID: `33320224` | PMCID: `PMC7739139`)
- **Neuroepidemiology (2020)** — HRS-HCAP 专题阐释跨国老龄队列认知评估方案的标准化协调框架  
  *The Health and Retirement Study Harmonized Cognitive Assessment Protocol Project: Study Design and Methods.* (DOI: `10.1159/000503004` | PMID: `31563909` | PMCID: `PMC6949364`)
- **The Lancet regional health. Europe (2023)** — Lancet Reg Health Eur 协调欧洲多国人口普查教育分级分析癌症死亡不平等  
  *Socioeconomic inequalities in cancer mortality between and within countries in Europe: a population-based study.* (DOI: `10.1016/j.lanepe.2022.100551` | PMID: `36818237` | PMCID: `PMC9929598`)

---

## S2-03 · 波次区间对齐 — 面板波次与区间删失时间对齐

- **English Name**: Panel Wave Alignment & Interval Censoring  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Interval censoring, Panel wave midpoint, 面板波次事件时间定位
- **Pitfall Stage**: `多源链接治理`

> **问题 (Problem)**: CHARLS/HRS 每 2 年随访一次只能确定“某疾病发生在两次访视之间”，粗暴把访视日当发病日会导致人时和风险歪曲。
> **解法 (Solution)**: 记录末次无病波次与首次确诊波次区间，采用区间删失生存模型或中点时间插补，并在敏感性分析验证边界。

**一句话定位**: 应对双年面板随访中的区间删失事件，规范发病时间定位与敏感性边界。
**新手小情景 (Beginner Scenario)**: 【情景】你在 CHARLS 或 HRS 里研究握力与新发中风，问卷每 2 年访谈一次：某老人 2015 年访谈说没中风，2018 年访谈说“这两年得过中风”，但记不清具体哪个月。【为啥踩坑】真实发病落在这 2–3 年的区间里（区间删失），如果新手直接拿 2018 年访谈日期当发病日，会把所有病例的无病生存时间系统性拉长，低估发病率。【怎么破】有精确诊断年月就优先取事件日；仅知波次区间时，主分析常用区间中点或离散时间生存模型（互补双对数 cloglog），并做区间删失专门模型作敏感性验证。

**何时使用 (When to Use)**
- 靠间隔2-3年随访问卷才发现新发慢病(高血压/认知)
- 精确发病日期未知而死亡日期已知的混合数据
- 需要统一多队列波次跨度差异

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 直接取首次报告访视日期 | 人为向右推迟发病时间；区间删失或中点法更逼近真实分布 |
| 完全改为固定波次二分类结局 | 当各受访者实际间隔月数差异大或中途死亡频发时二分类会丢弃时间信息 |

**失效红线 (Failure Red Lines)**
- 将2018年访视才报患病的病例精确按访视当天算时间却混合死因精确日
- 跨波次失访跳过一轮后再出现时直接把事件归入最后波次
- 忽略在两波之间死亡者可能已发生非致命事件(死亡前信息缺失)

**顶刊创新组合**: 离散时间互补双对数模型 (cloglog) 对照区间中点 Cox 敏感性 · 区间删失参数/半参数生存模型验证波次间隔对 HR 的影响

**检索分面**: outcome=`time_to_event, competing_risk` | exposure=`binary_treatment, time_varying` | pain_point=`time_zero_immortal, cross_cohort_pooling`
**适配数据库**: HRS, CHARLS, SHARE, ELSA, Registry

**数据前提**
- 记录每个体“末次确认无病波次日 (L)”与“首次报告患病波次日 (R)”
- 核查是否另含自报确诊年月或外部死因/住院精确事件日期

**核心工具包**: R: `survival, dplyr` | Stata: `stintreg, cloglog`

**R 最小可运行骨架**
```r
library(survival); library(dplyr)
set.seed(1203); n <- 250
dat <- data.frame(x = rbinom(n, 1, 0.5), L = sample(c(0, 2, 4), n, TRUE))
ev <- rbinom(n, 1, plogis(-1.0 + 0.5 * dat$x))
dat$R <- ifelse(ev == 1, dat$L + 2, Inf)
fit_ic <- survreg(Surv(L + 0.01, R, type = 'interval2') ~ x, dist = 'weibull', data = dat)
dat$t_mid <- ifelse(ev == 1, dat$L + 1, dat$L + 2)
fit_mid <- coxph(Surv(t_mid, ev) ~ x, data = dat)
cat(sprintf('Interval Weibull beta=%.2f | Midpoint Cox HR=%.2f\n', coef(fit_ic)['x'], exp(coef(fit_mid)['x'])))
```

**Stata 代码骨架**
```stata
stintreg i.x age, interval(t_left t_right) distribution(weibull)
* 离散波次面板也可用: cloglog ev i.x age i.wave, eform
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 明确说明波次访视间隔 (如每 2 年) 及区间内事件时间的定位规则 (中点/离散波次/区间删失)
- [ ] 不把“末次访视日”直接当作真实发病日以免系统拉长无病生存人时
- [ ] 用区间删失专门模型或离散时间 cloglog 与中点 Cox 做敏感性交叉验证

**顶刊范例 (Verified Exemplars)**
- **Statistics in medicine (2026)** — Stat Med 指出离散随访时点必然引入区间删失并提出联合区间删失模型  
  *Joint Analysis for Multivariate Longitudinal and Event Time Data With a Change Point Anchored at Interval-Censored Event Time.* (DOI: `10.1002/sim.70765` | PMID: `42855169` | PMCID: `PMC13652669`)
- **BMC medical research methodology (2026)** — BMC Med Res Methodol 提出面向区间删失与双删失数据的两样本生存曲线法  
  *Two-sample survival probability curves: a graphical method for survival data beyond right censoring.* (DOI: `10.1186/s12874-026-02986-y` | PMID: `43073665` | PMCID: `PMC13791528`)
- **Therapeutic advances in musculoskeletal disease (2026)** — 关节炎纵向队列采用显式校正区间删失的参数生存模型评估病情转归  
  *Factors associated with the occurrence, resolution, and recurrence of tender psoriatic dactylitis: Results from a longitudinal cohort study.* (DOI: `10.1177/1759720x261506733` | PMID: `43129246`)

---

## S2-04 · 删失失访核查 — 删失规则透明化与失访机制核查

- **English Name**: Censoring Rules & Loss-to-Follow-up Audit  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Informative censoring, Differential follow-up, IPCW censoring audit, 删失失访审计
- **Pitfall Stage**: `多源链接治理`

> **问题 (Problem)**: 两组患者失访率严重不对称（如重症组频繁退组或转院失联），或直接将失访与死亡合并编码为模糊删失。
> **解法 (Solution)**: 明确列出删失四要素（研究结束、末次有效就诊、转保、死亡），比较两组失访率与失访者特征，必要时采用 IPCW 校正。

**一句话定位**: 分列删失原因并核查暴露组与对照组是否发生差异性失访导致的信息性删失偏倚。
**新手小情景 (Beginner Scenario)**: 【情景】你比较两种晚期肿瘤方案的 3 年生存，随访中 A 组有 35% 的病人失联退组，而 B 组只有 5% 失联，你按惯例把所有失联者全标成普通右删失就跑了 Cox。【为啥踩坑】重病人往往是因为病情恶化回家姑息或转院才失联（信息性删失），不是随机消失；把他们当健康失访处理，会让 A 组看起来死得很少，结论完全翻车。【怎么破】先列失访原因表并对比两组失访率与失访者基线特征；尽量链接国家死因库找回院外死亡，无法找回时用逆概率删失加权（IPCW）或最坏情形敏感性分析检验稳健度。

**何时使用 (When to Use)**
- 长期观察性 EHR/队列中随访长达数年且存在高退组率
- 对照组仅在偶发就诊时才有记录，导致末次接触显著早于实际
- 需要排查“病情恶化后退出随访”带来的幸存者假象

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 仅报总体删失率 | 总体删失率掩盖两组失访原因与时间分布的不对称性 |
| 完全case剔除失访者 | 直接删掉失访者完全扭曲风险集并丢失大量有效人时 |

**失效红线 (Failure Red Lines)**
- 把全因死亡和失访一并记作“status=0 删失”而未分开计数
- 两组失访比例相差超一倍仍假设满足独立无信息删失
- EHR研究把未再就诊患者一路假定存活到全库行政截止日

**顶刊创新组合**: 失访机制基线对比表 + 稳定化逆概率删失加权 (IPCW) · 外部死因链接补全硬终点 + 最坏/最佳情景边界敏感性

**检索分面**: outcome=`time_to_event, competing_risk` | exposure=`binary_treatment, time_varying` | pain_point=`competing_events, database_sampling_bias`
**适配数据库**: HRS, CHARLS, SHARE, EHR, Claims, Registry

**数据前提**
- 明确区分行政截止删失、竞争死亡与中途失联退组三类随访终止原因
- 记录随访期基线及动态协变量以构建每个时间点的留存概率模型

**核心工具包**: R: `survival, dplyr` | Stata: `stcox, logit`

**R 最小可运行骨架**
```r
library(survival); library(dplyr)
set.seed(1204); n <- 300
dat <- data.frame(id = 1:n, trt = rbinom(n, 1, 0.5), sev = rnorm(n),
                  fu = rexp(n, 0.15), ev = rbinom(n, 1, 0.45))
dat$ltfu <- as.integer(dat$ev == 0 & rbinom(n, 1, plogis(-1.2 + 0.8 * dat$sev + 0.5 * dat$trt)) == 1)
p_stay <- 1 - pmin(pmax(fitted(glm(ltfu ~ trt + sev, family = binomial(), data = dat)), 0.05), 0.95)
dat$ipcw <- ifelse(dat$ltfu == 0, mean(dat$ltfu == 0) / p_stay, 0)
fit <- coxph(Surv(fu, ev) ~ trt + sev, weights = ipcw, data = filter(dat, ipcw > 0))
cat(sprintf('LTFU=%.1f%%, IPCW HR=%.2f\n', 100 * mean(dat$ltfu), exp(coef(fit)['trt'])))
```

**Stata 代码骨架**
```stata
logit ltfu i.trt sev age
predict p_ltfu, pr
gen ipcw = 1 / (1 - p_ltfu) if ltfu == 0
stset fu, failure(ev==1)
stcox i.trt sev [pw=ipcw] if ltfu == 0, vce(robust)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 分别报告各暴露组失访率、中位随访时间 (Reverse KM) 及失访者与留存者基线对比
- [ ] 禁止将“失联”与“死亡”混写为同一个模糊删失编码，死亡应按竞争事件或主终点单列
- [ ] 存在差异性失访时必须补做 IPCW 逆概率删失加权或极端边界敏感性分析

**顶刊范例 (Verified Exemplars)**
- **Arthritis care & research (2026)** — Arthritis Care Res 全国队列用 IPCW 校正因退保导致的信息性失访偏倚  
  *Poor air quality and risk of systemic lupus erythematosus: A nationwide case-cohort study using the air quality index.* (DOI: `10.1002/acr.80224` | PMID: `43170562`)
- **Nature and science of sleep (2026)** — 睡眠目标试验队列并行对比 ITT、PP 与 IPCW 校正后的认知结局估计  
  *A 6-8-Hour Nighttime Sleep Strategy and Subsequent Cognitive Performance: A Target Trial Emulation Study.* (DOI: `10.2147/nss.s633219` | PMID: `42904162` | PMCID: `PMC13682316`)
- **International journal of radiation oncology, biology, physics (2026)** — 多中心放疗队列在竞争风险框架下联用 IPCW 处理删失验证并发症预测  
  *Multicenter External Validation of Normal Tissue Complication Probability Models for Radiation-Induced Primary Hypothyroidism in Head and Neck Cancer Survivors With Long-Term Endocrine Outcomes.* (DOI: `10.1016/j.ijrobp.2026.06.3077` | PMID: `42409271`)

---
