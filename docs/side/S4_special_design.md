# S4 · 特殊研究设计与结构选择 (Special Study Design & Structural Selection)

> **Track**: Side Track | **卡片数**: 4（已填充核心卡 4 / 待补范例 0）
> **定位说明**: 通过活性对照、病例交叉、配对 T0 继承与巢式病例对照从源头锁死系统偏倚。

---

## S4-01 · 活性对照设计 — 新用药者活性对照设计 (Active Comparator)

- **English Name**: Active Comparator New-User Design  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Active comparator new-user, ACNU design, 活性对照防适应证混杂
- **Pitfall Stage**: `特殊设计选择`

> **问题 (Problem)**: 直接拿新药使用者与“未用药者”比较，存在巨大适应证严重度差异与健康使用者偏倚。
> **解法 (Solution)**: 将未用药对照替换为具有相同一线临床适应证、在同一治疗阶梯启动的另一常见标准药物新用药者 (ACNU)。

**一句话定位**: 用相同适应证的新用药替代药作活性对照，大幅消解适应证与健康使用者混杂。
**新手小情景 (Beginner Scenario)**: 【情景】你想用医保库评估新降糖药 SGLT2i 能不能防心衰，最省事的做法是拿“吃 SGLT2i 的人”跟“不吃这款药的糖尿病患者”对比。【为啥踩坑】吃药的人往往血糖控制差、病程长或合并症重，而不吃药的可能刚轻度确诊靠饮食控制；两组病情天差地别，且“不吃药者”连起始时间零点都定不准。【怎么破】改用“新用药者 + 活性对照设计（ACNU）”：只纳入首次启药者，拿新开 SGLT2i 对比同阶段、同适应证的新开 DPP-4i，开方当天天然对齐时间零点，适应证混杂瞬间砍掉大半。

**何时使用 (When to Use)**
- 评估降糖药、降压药或抗凝药的比较疗效与安全性
- “未用药”者往往处于不同疾病分期或无治疗指征
- 需同时配合 T0 新启用与清洗期对齐

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 与未用药非使用者对比 | 非使用者缺乏明确药物启动时点 T0，适应证混杂与健康偏倚极强 |
| 多中心随机对照试验 | ACNU 是观察性药物流行病学逼近头对头 RCT 的核心结构设计 |

**失效红线 (Failure Red Lines)**
- 研究他汀或二甲双胍“用 vs 不用”却发现对各种看似无关死因均呈神效
- 选用的活性对照药实为二线挽救药物与一线研究药病情层级不同
- 未剔除研究药与对照药基线期已有交叉联用者

**顶刊创新组合**: 新用药者活性对照 (ACNU) + 清洗期去现患 + 倾向评分匹配/重叠加权 · ACNU 设计 + 阴性对照结局检验适应证混杂控制效果

**检索分面**: outcome=`time_to_event, binary` | exposure=`binary_treatment` | pain_point=`confounding_selection, time_zero_immortal`
**适配数据库**: Claims, Medicare, CPRD, EHR, TriNetX

**数据前提**
- 挑选与目标新药适应证相同、指南推荐线数相近且处于同期的活性对照药物
- 两组均须满足相同长度的既往无两药处方清洗期 (常见 6-12 个月)

**核心工具包**: R: `MatchIt, cobalt, dplyr` | Stata: `psmatch2`

**R 最小可运行骨架**
```r
library(MatchIt); library(cobalt); library(dplyr)
set.seed(1401); n <- 400
rx <- data.frame(id = 1:n, washout_ok = rbinom(n, 1, 0.85),
                 drug = sample(c('SGLT2i', 'DPP4i'), n, TRUE),
                 hba1c = rnorm(n, 8.0, 1.1), age = rnorm(n, 63, 9))
acnu <- rx %>% filter(washout_ok == 1) %>% mutate(trt = as.integer(drug == 'SGLT2i'))
m <- matchit(trt ~ hba1c + age, data = acnu, method = 'nearest', caliper = 0.2)
cat(sprintf('ACNU matched pairs=%d, max |SMD|=%.3f\n', nrow(match.data(m))/2, max(abs(bal.tab(m)$Balance$Diff.Adj))))
```

**Stata 代码骨架**
```stata
keep if washout_ok == 1 & inlist(drug, 1, 2)
gen trt = (drug == 1)
logit trt hba1c age
predict ps, pr
psmatch2 trt, pscore(ps) neighbor(1) caliper(0.05) noreplacement
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 临床论证所选活性对照药与研究药在适应证、病情分期及指南定位上的可比性
- [ ] 排除两药同时启用的交叉处方者及清洗期内既往用过任一药物的现患使用者
- [ ] 展示匹配/加权前后的基线 SMD 对比，确认 ACNU 已将适应证差异压至极低

**顶刊范例 (Verified Exemplars)**
- **Pharmacoepidemiology and drug safety (2024)** — PDS 药物流行病学核心教程系统阐释新用药者活性对照与 TTE 统一框架  
  *Core Concepts in Pharmacoepidemiology: New-User Designs.* (DOI: `10.1002/pds.70048` | PMID: `39586646` | PMCID: `PMC11588434`)
- **Cephalalgia : an international journal of headache (2026)** — All of Us 队列采用新用药者活性对照设计评估偏头痛单抗脑血管安全性  
  *Cerebrovascular risk with calcitonin gene-related peptide monoclonal antibodies versus onabotulinumtoxinA in patients with migraine: A real-world pharmacoepidemiologic study in the National Institutes of Health All of Us Research Program.* (DOI: `10.1177/03331024261464438` | PMID: `42390441`)
- **Calcified tissue international (2026)** — Calcif Tissue Int 采用 ACNU 设计对比替米沙坦与其他 ARB 类药物骨质疏松风险  
  *Comparative Effectiveness of Individual Angiotensin Receptor Blockers on Osteoporosis and Osteoporotic Fracture Risk: A Nationwide Active-Comparator New-User Cohort Study.* (DOI: `10.1007/s00223-026-01630-7` | PMID: `42944858`)

---

## S4-02 · 时间分层病例交叉 — 时间分层病例交叉设计 (Time-Stratified Case-Crossover)

- **English Name**: Time-Stratified Case-Crossover Design  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Time-stratified case-crossover, 自身时间对照, 急性环境触发事件
- **Pitfall Stage**: `特殊设计选择`

> **问题 (Problem)**: 用单向历史窗对比分析空气污染或极端天气的急性健康触发效应，会受长期季节与周期单调趋势污染。
> **解法 (Solution)**: 在病例事件发生所属的同一年、月、星期几（如本月其余所有周三）双向匹配对照日，用条件 Logistic 拟合。

**一句话定位**: 采用同月同星期几双向时间分层对照，完美剥离季节周期、星期效应与个体固定混杂。
**新手小情景 (Beginner Scenario)**: 【情景】你想研究 PM2.5 爆表当天会不会立刻触发急性心梗急诊，于是把每个心梗患者发病当天污染值跟“发病前 7 天”做配对比较。【为啥踩坑】空气污染和心梗都随季节大幅波动，如果只往过去取单向历史对照窗，冬天一路降温升污染的单调时间趋势会混进结果里，让你算偏触发效应。【怎么破】改用时间分层病例交叉设计：把每例患者发病的“同一年、同一个月、同一个星期几”的所有其他日期作为双向对照（既含之前也含之后），自动消除季节、星期效应和长期趋势。

**何时使用 (When to Use)**
- 评估PM2.5、气温或寒潮对当日急诊/死亡的急性触发
- 仅收集到发病或死亡病例登记库而无健康人群基线队列
- 防止双向季节趋势引起的偏倚

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 单向历史对照病例交叉 | 只往过去选对照在气温上升或下降季节必然引入系统性季节趋势偏倚 |
| 时间序列 Poisson GAM | 时间序列需汇总全人口每日计数并靠样条去季节，时间分层设计直接通过配对去趋势 |

**失效红线 (Failure Red Lines)**
- 在季节上升期仅选发生日前7天作对照导致虚假正向或负向偏倚
- 将需要数年潜伏期的慢性积累暴露硬套病例交叉设计
- 病例本身导致后续暴露完全不可能发生却仍使用事后未来对照窗

**顶刊创新组合**: 时间分层双向病例交叉 (同年月同星期) + 条件 Logistic 回归 · 病例交叉 + DLNM 交叉基估个体级急性环境暴露滞后效应

**检索分面**: outcome=`binary, count_rate` | exposure=`time_varying, continuous_nonlinear` | pain_point=`unmeasured_confounding, non_linearity_threshold`
**适配数据库**: Claims, EHR, Registry, Medicare

**数据前提**
- 精准到日的急性临床事件发病日期 (如心梗/卒中/主动脉夹层急诊日)
- 匹配患者住址或医院所在区域的逐日暴露时间序列 (空气污染/温度)

**核心工具包**: R: `survival, dplyr` | Stata: `clogit`

**R 最小可运行骨架**
```r
library(survival); library(dplyr)
set.seed(1402); n_case <- 150
# 每例构建同月同星期的 1 个病例日 + 3 个双向对照日
rows <- lapply(1:n_case, function(i) {
  pm_base <- rnorm(1, 35, 10)
  pm <- pmax(5, pm_base + c(6, 0, 0, 0) + rnorm(4, 0, 5))
  data.frame(stratum = i, case = c(1, 0, 0, 0), pm10 = pm / 10, temp = rnorm(4, 20, 4))
})
cc <- bind_rows(rows)
fit <- clogit(case ~ pm10 + temp + strata(stratum), data = cc)
cat(sprintf('Case-crossover OR per 10ug/m3=%.2f\n', exp(coef(fit)['pm10'])))
```

**Stata 代码骨架**
```stata
clogit case pm10 temp, group(stratum) or
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 必须采用“同一年、同一月、同一星期几”的时间分层双向对照，禁用单向历史对照
- [ ] 明确暴露滞后日定义 (lag0、lag1 或多日滑动平均 lag0-2) 并校正气象混杂 (温度/湿度)
- [ ] 仅适用于瞬时/短期波动暴露触发的急性发病事件，不适用于慢性渐进起病结局

**顶刊范例 (Verified Exemplars)**
- **European heart journal (2026)** — EHJ 用时间分层病例交叉 + 条件 Logistic 估 PM2.5 每增 10 单位心梗风险  
  *Air pollution before and during the COVID-19 pandemic: changes in risk of acute myocardial infarction.* (DOI: `10.1093/eurheartj/ehag102` | PMID: `41684267` | PMCID: `PMC13690819`)
- **The Lancet regional health. Europe (2026)** — Lancet Reg Health Eur 131 万德国医保队列用时间分层病例交叉看升温触发心血管病  
  *Upward Air Temperature Shifts and Acute Cardiovascular Events in Individuals with Atherosclerotic Cardiovascular Disease: A Time-Stratified Case-Crossover Study.* (DOI: `10.1016/j.lanepe.2026.101730` | PMID: `42294354` | PMCID: `PMC13262291`)
- **American journal of epidemiology (2026)** — AJE 全国双向时间分层病例交叉设计评估短期环境暴露与急性精神危机风险  
  *Association of short-term ambient environmental exposures with suicide and drug overdose deaths among U.S. Veterans.* (DOI: `10.1093/aje/kwag099` | PMID: `42118586` | PMCID: `PMC13405249`)

---

## S4-03 · 配对队列T0继承 — 非暴露配对队列的基准时间继承 (Index Date Assignment)

- **English Name**: Index Date Assignment for Unexposed Controls  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Prescription-time distribution matching, Index date matching, 未暴露者T0匹配继承
- **Pitfall Stage**: `特殊设计选择`

> **问题 (Problem)**: 比较发病/启药组与普通未暴露人群时，后者没有自然启动时刻，直接设入库首日作起点会带来巨大永生时间与年代偏倚。
> **解法 (Solution)**: 按日历日期、年龄或疾病病程将暴露者的启动日 (Index Date) 1:k 风险集抽样继承给当时仍存活且无病的未暴露对照。

**一句话定位**: 通过风险集抽样或分布匹配为未暴露对照赋值等价 T0，消除起点时间错位。
**新手小情景 (Beginner Scenario)**: 【情景】你比较新确诊癌症患者与无癌普通人的后续卒中风险，癌患从“确诊那天”开始随访，但无癌对照组压根没得癌，你随手让他们全从“2010 年入库首日”起算。【为啥踩坑】癌症患者可能在 2018 年才确诊，而对照组从 2010 年算起，两组所处的医疗年代、年龄结构和随访前存活条件全错位，立刻引爆永生时间和年代偏倚。【怎么破】按年龄、性别、入库年份给每例癌患匹配 1:5 或 1:10 当时仍存活且无癌的对照，让对照直接继承所配对病例的“确诊日”作为自己的时间零点 T0，再同步起跑随访。

**何时使用 (When to Use)**
- 研究新发诊断(房颤/妊娠病)或手术后远期临床结局
- 无法找到天然活性对照药物，只能对比普通未暴露群体
- 防止对照组全从健康建档起算导致随访年代完全脱节

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 全员固定设入库首日作起点 | 入库首日起算会使暴露组在确诊/启动前多出一段“必活期”(永生时间) |
| 随机分配任意日历日期 | 如未限制在“当时仍存活、未发病且符合条件”，随机日期仍可能失效 |

**失效红线 (Failure Red Lines)**
- 直接将病例确诊时间点之前的状态当作基线并从建档第一天起算随访
- 为对照继承T0时未核查其在该假定T0时刻是否早已死亡或已有结局
- 未按日历年份匹配导致疫情/新指南前后诊疗水平差异混杂

**顶刊创新组合**: 风险集内按年龄/性别/年份匹配未暴露对照并继承病例 T0 日期 · 处方时间分布匹配 (PTDM) 消除无自然起点的未用药组永生偏倚

**检索分面**: outcome=`time_to_event` | exposure=`binary_treatment` | pain_point=`time_zero_immortal, confounding_selection`
**适配数据库**: Registry, Claims, EHR, UKB, CPRD, Medicare

**数据前提**
- 完整记录暴露/确诊者的精确事件日以及全体候选未暴露者的在册存活区间
- 确保被抽中对照在继承的 T0 当天处于存活、在册且未发生主结局/暴露状态

**核心工具包**: R: `survival, dplyr` | Stata: `sttocc, stcox`

**R 最小可运行骨架**
```r
library(survival); library(dplyr)
set.seed(1403)
cases <- data.frame(id = 1:50, t0 = runif(50, 1, 5), fu_end = runif(50, 5.5, 10), ev = rbinom(50, 1, 0.4), exp = 1)
pool <- data.frame(id = 51:350, fu_end = runif(300, 1, 10), ev = rbinom(300, 1, 0.25), exp = 0)
matched <- lapply(seq_len(nrow(cases)), function(i) {
  t0_i <- cases$t0[i]
  elig <- filter(pool, fu_end > t0_i)
  ctrl <- elig[sample(nrow(elig), min(3, nrow(elig))), ]
  ctrl$t0 <- t0_i; bind_rows(cases[i, ], ctrl) %>% mutate(pair_id = i, fu_post = fu_end - t0)
}) %>% bind_rows()
fit <- coxph(Surv(fu_post, ev) ~ exp + strata(pair_id), data = matched)
cat(sprintf('Index-date matched n=%d, HR=%.2f\n', nrow(matched), exp(coef(fit)['exp'])))
```

**Stata 代码骨架**
```stata
* 为每例病例在当时仍存活在册的未暴露池中按风险集匹配对照并赋 T0 = case_t0
gen fu_post = fu_end - assigned_t0
stset fu_post, failure(ev==1)
stcox i.exp, strata(pair_id)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 明确对照在继承 T0 当天必须满足“仍存活、未发病、未暴露”的严苛风险集条件
- [ ] 允许今日被抽为未暴露对照者在日后发生暴露时按规则删失或进入暴露臂 (防未来信息偷窥)
- [ ] 按配对集分层或用聚类稳健方差估计匹配队列 Cox 模型置信区间

**顶刊范例 (Verified Exemplars)**
- **JAMA network open (2025)** — JAMA Netw Open 为未接种人群按接种者日期分布随机指派基准时间 T0  
  *COVID-19 mRNA Vaccination and 4-Year All-Cause Mortality Among Adults Aged 18 to 59 Years in France.* (DOI: `10.1001/jamanetworkopen.2025.46822` | PMID: `41343214` | PMCID: `PMC12679329`)
- **American journal of epidemiology (2016)** — AJE 系统比较 PTDM 处方时间分布匹配与时依模型在消除永生偏倚中的表现  
  *Comparison of Statistical Approaches for Dealing With Immortal Time Bias in Drug Effectiveness Studies.* (DOI: `10.1093/aje/kwv445` | PMID: `27455963` | PMCID: `PMC4983651`)
- **BMC medical research methodology (2022)** — BMC Med Res Methodol 剖析终身慢病回顾性队列中未暴露者 T0 指派的永生陷阱  
  *Immortal time bias for life-long conditions in retrospective observational studies using electronic health records.* (DOI: `10.1186/s12874-022-01581-1` | PMID: `35350993` | PMCID: `PMC8962148`)

---

## S4-04 · 巢式病例对照/队列 — 巢式病例对照与病例队列设计

- **English Name**: Nested Case-Control & Case-Cohort Designs  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Nested case-control, Case-cohort design, 生物样本降本设计
- **Pitfall Stage**: `特殊设计选择`

> **问题 (Problem)**: 全队列上万人保存血清或影像，逐例检测蛋白组/代谢组经费不可行，但粗暴事后挑健康对照极易引发时间偏倚。
> **解法 (Solution)**: 在母队列内采用风险集密度抽样 (NCC) 或预设随机亚队列 (Case-Cohort)，并用匹配条件 Logistic 或 Prentice 加权 Cox 拟合。

**一句话定位**: 用风险集抽样或随机亚队列开展生物样本降本检测，获得无偏的风险比或危险比。
**新手小情景 (Beginner Scenario)**: 【情景】你的 50 万人大队列在基线冻存了血样，你想测昂贵的蛋白组或 CHIP 基因测序来预测新发心梗，但全库 50 万人全测要花几千万，经费根本扛不住。【为啥踩坑】如果为了省钱，事后随便挑 1,000 个发病者和 2,000 个“随访结束时一直健康的人”去测血，会破坏时间风险集结构，无法无偏还原队列的风险比 HR。【怎么破】改用巢式病例对照（发病时刻从当时仍在风险集的人群里抽对照，用条件 Logistic 估 HR）或病例-队列设计（随机抽小比例子队列加全部病例，用加权 Cox，且一套血样可复用多种结局）。

**何时使用 (When to Use)**
- UKB等大队列需对昂贵组学/质谱/读片做回顾性降本检测
- 结局相对罕见，全队列实测样本量远超预算限制
- 需要保证抽样结果能无偏近似全队列 Cox HR

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 普通医院便利病例对照 | 普通病例对照脱离母队列、时序混杂极强；NCC 与 Case-Cohort 保留母队列时间锚点 |
| NCC vs Case-Cohort | NCC 对每个单一结局重抽对照；Case-Cohort 同一随机亚队列可复用至多个不同结局 |

**失效红线 (Failure Red Lines)**
- 抽取对照组时错误要求“全随访结束仍健康存活”破坏风险集无偏性
- 跑Case-Cohort却漏用Prentice/Barlow加权直接套用普通Cox
- 样本冻存时间差异与检测批次效应未纳入匹配或校正

**顶刊创新组合**: 风险集抽样巢式病例对照 + 条件 Logistic 无偏还原队列 HR · 病例-队列设计 (随机子队列 + 全部病例) + Barlow/Prentice 加权 Cox 复用多结局

**检索分面**: outcome=`time_to_event, binary` | exposure=`continuous_nonlinear, mixture_compositional` | pain_point=`database_sampling_bias, time_zero_immortal`
**适配数据库**: UKB, Registry, Multi-Cohort, EHR

**数据前提**
- 明确母队列全部成员的入组时间、事件/删失时间与生物样本可得性
- 巢式病例对照须在每例发病时刻从风险集抽对照；病例-队列须从基线随机抽子队列

**核心工具包**: R: `survival, dplyr` | Stata: `sttocc, clogit`

**R 最小可运行骨架**
```r
library(survival); library(dplyr)
set.seed(1404); N <- 500
coh <- data.frame(id = 1:N, x = rnorm(N), time = rexp(N, 0.1), ev = rbinom(N, 1, 0.12))
# 病例-队列 (Case-Cohort): 随机抽取 20% 子队列 + 全部发病病例，Prentice/Barlow 加权 Cox
p_sub <- 0.2; coh$sub <- rbinom(N, 1, p_sub)
cc_dat <- coh %>% filter(sub == 1 | ev == 1) %>%
  mutate(tstart = ifelse(ev == 1 & sub == 0, pmax(0, time - 1e-4), 0),
         wt = ifelse(ev == 1 & sub == 0, 1, 1 / p_sub))
fit <- coxph(Surv(tstart, time, ev) ~ x, weights = wt, cluster = id, data = cc_dat)
cat(sprintf('Case-cohort n=%d/%d, HR=%.2f\n', nrow(cc_dat), N, exp(coef(fit)['x'])))
```

**Stata 代码骨架**
```stata
* 巢式病例对照风险集抽样 (1:4 匹配) 后条件 Logistic 估 HR
stset time, id(id) failure(ev==1)
sttocc, match(age_grp sex) n(4)
clogit _case biomarker c1, group(_set) or
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 巢式病例对照必须按发病时刻从当时风险集抽样 (允许未来发病者充当早期对照)，严禁只从终末健康者抽
- [ ] 病例-队列必须报告子队列抽样比例及加权方式 (Prentice / Self-Prentice / Barlow) 与稳健方差
- [ ] 明确比较两设计取舍：研究单一结局选巢式病例对照，一套冻存血看多种结局选病例-队列

**顶刊范例 (Verified Exemplars)**
- **European journal of epidemiology (2026)** — Eur J Epidemiol EPIC4ND 介绍面向痴呆与帕金森生物标志物的病例-队列设计  
  *EPIC4ND-European Prospective Investigation into Cancer and Nutrition follow-up for neurodegenerative diseases.* (DOI: `10.1007/s10654-026-01430-1` | PMID: `42484778` | PMCID: `PMC13809295`)
- **BMC medicine (2026)** — BMC Med 建 1:1 匹配巢式病例对照评估尿蛋白组评分对高血糖死亡的预测价值  
  *Urinary proteomic scores as non-invasive markers of diabetic complications and predictors of all-cause mortality in prediabetes and type 2 diabetes: a nested case-control study.* (DOI: `10.1186/s12916-026-05476-6` | PMID: `43167729` | PMCID: `PMC13853852`)
- **Statistics in biosciences (2026)** — Stat Biosci 方法学研究阐明病例-队列设计在检测效应修饰中的抽样效率优势  
  *Case-cohort designs to improve efficiency for detecting effect modification.* (DOI: `10.1007/s12561-026-09537-5` | PMID: `43048665` | PMCID: `PMC13776587`)

---
