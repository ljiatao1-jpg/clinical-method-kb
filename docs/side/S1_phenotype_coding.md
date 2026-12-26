# S1 · 表型定义与编码效度 (Phenotype Definition & Coding Validity)

> **Track**: Side Track | **卡片数**: 4（已填充核心卡 4 / 待补范例 0）
> **定位说明**: 规避单一诊断码误分、跨版本 ICD 映射断层、现患混入及潜伏期反向因果。

---

## S1-01 · 多源表型算法 — 多源可计算表型算法验证

- **English Name**: Multi-Source Computable Phenotype Algorithms  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Computable phenotype, PPV/NPV coding validation, 复合表型算法
- **Pitfall Stage**: `表型与编码`

> **问题 (Problem)**: 仅凭单次门诊 ICD 诊断码定义复杂慢性病或急性事件，导致大量误诊或漏诊（低 PPV）。
> **解法 (Solution)**: 联合住院主诊断 + ≥2 次间隔门诊诊断 + 专科用药/检查检验 + 死亡登记构建复合算法，并引用 PPV/敏感度验证文献。

**一句话定位**: 单一 ICD 编码易致表型错分，须组合住院、门诊复核与处方检验构建高 PPV 算法。
**新手小情景 (Beginner Scenario)**: 【情景】你在医院 EHR 或医保库里找“新发脑卒中”患者，直接写了一句代码：只要病历里出现过 1 次卒中 ICD 码就算发病。【为啥踩坑】门诊医生开头部 CT 前经常随手挂一个“疑似脑卒中”诊断码，哪怕检查完排除了，这条码还留在库里，结果你圈出来的病例里有三四成其实是假阳性。【怎么破】改用“≥1 次住院主诊断，或 ≥2 次相隔 30 天以上门诊诊断，或诊断+溶栓/专科用药”的复合表型算法，并引用该库既往验证文献写出阳性预测值（PPV）。

**何时使用 (When to Use)**
- 理赔/EHR 定义慢性病、心梗、卒中或痴呆事件
- 单次疑似编码远高于临床实际患病率时
- 需向审稿人证明结局定义的阳性预测值 (PPV)

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 单次任意诊断码 | 敏感度高但把“待排查”误纳为确诊；复合算法显著提升特异度与 PPV |
| 纯自然语言文本 NLP | NLP 依赖非结构化病历且跨院难迁移；结构化复合规则透明可复现 |

**失效红线 (Failure Red Lines)**
- 把急诊“待排查/疑似”单次编码直接当作确诊结局
- 只用住院编码却漏掉大量仅在门诊管理的早期病例
- 未引用对应数据库(CPRD/UKB/Medicare)既有PPV验证文献

**顶刊创新组合**: 复合表型算法 (住院+复诊+处方) + 病历盲审 PPV 抽检 · 宽松口径 vs 严格住院主诊断双口径敏感性互验

**检索分面**: outcome=`binary, time_to_event` | exposure=`binary_treatment` | pain_point=`coding_phenotype_bias`
**适配数据库**: UKB, CPRD, Medicare, Claims, EHR, TriNetX

**数据前提**
- 区分门诊/急诊/住院诊断来源及主次诊断位次与开方日期
- 具备同类数据库的既有表型验证文献或可抽样复核的电子病历金标准

**核心工具包**: R: `dplyr` | Stata: `egen`

**R 最小可运行骨架**
```r
library(dplyr)
set.seed(1101)
enc <- data.frame(id = rep(1:100, each = 3),
                  setting = sample(c('inpatient', 'outpatient'), 300, TRUE, c(0.2, 0.8)),
                  dx_stroke = rbinom(300, 1, 0.25), day = rep(c(1, 45, 90), 100))
pheno <- enc %>% group_by(id) %>% summarise(
  inpat_hit = any(setting == 'inpatient' & dx_stroke == 1),
  outpat_2x = sum(setting == 'outpatient' & dx_stroke == 1) >= 2,
  case_composite = as.integer(inpat_hit | outpat_2x), .groups = 'drop')
cat(sprintf('Composite phenotype cases=%d/%d\n', sum(pheno$case_composite), nrow(pheno)))
```

**Stata 代码骨架**
```stata
bysort id: egen inpat_hit = max(setting == 1 & dx_stroke == 1)
bysort id: egen outpat_n  = total(setting == 2 & dx_stroke == 1)
gen case_composite = (inpat_hit == 1 | outpat_n >= 2)
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 完整附录列出全部 ICD/ATC/LOINC 编码清单与组合逻辑 (AND/OR 及间隔天数)
- [ ] 引用目标数据库既有验证文献报告 PPV、灵敏度与特异度，无文献时抽样复核
- [ ] 敏感性分析对比严格口径 (仅住院主诊断) 与主复合算法的效应量一致性

**顶刊范例 (Verified Exemplars)**
- **BMC medical research methodology (2026)** — OneFlorida+ EHR 评估 2 型糖尿病可计算表型算法的跨人群偏倚  
  *Biases in computable phenotypes for identifying patients with type 2 diabetes.* (DOI: `10.1186/s12874-026-02965-3` | PMID: `43035657` | PMCID: `PMC13772540`)
- **AJE advances : research in epidemiology (2026)** — AJE Advances 提出结局验证中校正 PPV/灵敏度/特异度偏倚的敏感性框架  
  *Sensitivity analysis to estimate bias-corrected validity measures in outcome validation studies under the "all possible cases" assumption in routinely collected health databases.* (DOI: `10.1093/ajeadv/uuag045` | PMID: `43236104` | PMCID: `PMC13896077`)
- **Ophthalmology science (2025)** — Ophthalmol Sci 开发并验证基于 EHR 的正常眼压性青光眼可计算表型算法  
  *Development and Evaluation of a Computable Phenotype for Normal Tension Glaucoma.* (DOI: `10.1016/j.xops.2025.100858` | PMID: `40727323` | PMCID: `PMC12301754`)

---

## S1-02 · 跨版编码映射 — 跨版本编码映射 (ICD-9/10 & 药物词典)

- **English Name**: Cross-Version Coding Mapping (ICD-9/10, ATC/RxNorm)  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: ICD-9 to ICD-10 crosswalk, ATC/RxNorm mapping, 跨版编码断层
- **Pitfall Stage**: `表型与编码`

> **问题 (Problem)**: 跨年代队列(如 2015 年 ICD-9 切换 ICD-10)直接拼合代码导致发病率断崖跳变。
> **解法 (Solution)**: 采用官方 GEMs 双向映射交叉校验，按切点前后分别检查事件率连续性，必要时纳入年份交互检验。

**一句话定位**: 核查跨年代 ICD-9/10 与药品编码版本切换断层，防止统计假性趋势跳跃。
**新手小情景 (Beginner Scenario)**: 【情景】你分析 2012–2018 年美国医保队列的慢性肾病发病率，画完年度折线图惊呆了：2015 年 10 月之后发病率突然暴涨一倍。【为啥踩坑】这根本不是肾病突然大爆发，而是美国 2015 年 10 月全行业从 ICD-9 切换到 ICD-10，编码颗粒度和对应关系变了，直接把两套代码硬拼就出现了断崖跳变。【怎么破】使用官方验证的 GEMs 双向映射表统一新旧代码，按年份画月度发病率检查切点前后是否平滑连续，必要时在模型里按日历年分层或做切点前后敏感性分析。

**何时使用 (When to Use)**
- 跨越多十年的 Medicare、SEER、TriNetX 或 UKB 住院记录
- 发现在编码切换年份前后结局事件率骤升或骤降
- 跨库统一暴露药物 (RxNorm/ATC/BNF) 口径

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 直接粗暴截断年份 | 舍弃切换前数据损失样本；规范交叉映射保留长期随访人时 |
| 单纯按文字关键词检索 | 不同编码体系病种颗粒度不同，关键词漏查同义临床编码 |

**失效红线 (Failure Red Lines)**
- 2015年10月美国ICD-10切换前后发病率突跳却直接跑趋势分析
- 跨国库(CPRD Read/SNOMED vs ICD-10)漏掉局部特异代码
- 药品换算漏掉复方制剂有效成分导致暴露漏计

**顶刊创新组合**: 官方 GEMs 双向映射表 + 跨切点月度发病率连续性核查图 · 日历年切点前后分层回归验证编码换代未扭曲效应量

**检索分面**: outcome=`binary, time_to_event, count_rate` | exposure=`binary_treatment, categorical_ordinal` | pain_point=`coding_phenotype_bias, cross_cohort_pooling`
**适配数据库**: Medicare, Claims, EHR, SEER, Registry

**数据前提**
- 完整记录每条就诊记录的编码版本 (ICD-9-CM vs ICD-10-CM) 与日历年月
- 准备官方或经验证的双向映射表 (GEMs / ClinDx / OMOP 概念映射)

**核心工具包**: R: `dplyr` | Stata: `tabulate`

**R 最小可运行骨架**
```r
library(dplyr)
set.seed(1102)
df <- data.frame(year = rep(2013:2018, each = 100),
                 era = rep(c(rep('ICD9', 3), rep('ICD10', 3)), each = 100))
df$ev <- rbinom(nrow(df), 1, ifelse(df$era == 'ICD9', 0.08, 0.09))
chk <- df %>% group_by(year, era) %>% summarise(rate = mean(ev), .groups = 'drop')
print(chk)
```

**Stata 代码骨架**
```stata
gen icd10_era = (year >= 2016)
bysort year: egen ann_rate = mean(ev)
logit ev i.trt##i.icd10_era age, or
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 给出跨越 ICD-9/10 切换节点 (如 2015Q4) 前后的月度/季度事件率趋势图核查断层
- [ ] 说明多对一/一对多映射冲突时的临床裁决原则并附完整新旧对照编码表
- [ ] 敏感性分析按 ICD-9 与 ICD-10 时期分层重跑，检验暴露-结局关联无时代跳变

**顶刊范例 (Verified Exemplars)**
- **American journal of epidemiology (2026)** — AJE 开发横跨 ICD-9-CM 与 ICD-10-CM 时代的统一先天畸形层级编码树  
  *A new tool for pregnancy research: a unified definition for major congenital malformation across ICD eras.* (DOI: `10.1093/aje/kwag060` | PMID: `41848193` | PMCID: `PMC13419262`)
- **Annals of surgery open : perspectives of surgical history, education, and clinical approaches (2025)** — Ann Surg Open 对比自动映射软件与德尔菲专家法完成 ICD-9 向 ICD-10 转换  
  *Evaluation of an Automated Software Method Versus a Delphi Process to Translate Emergency General Surgery ICD Diagnosis Codes: Lost in Translation.* (DOI: `10.1097/as9.0000000000000606` | PMID: `41451181` | PMCID: `PMC12727385`)
- **Journal of safety research (2025)** — 开发 ClinDx 临床诊断分组桥接长期纵贯库中 ICD-9-CM 与 ICD-10-CM 断层  
  *Clinical diagnosis groups developed to bridge the ICD-9-CM to ICD-10-CM coding transition and monitor trends in workers' compensation claims - Ohio, 2011-2018.* (DOI: `10.1016/j.jsr.2024.12.007` | PMID: `39986860` | PMCID: `PMC12036673`)

---

## S1-03 · 清洗期去现患 — 清洗期 (Washout) 与现患病例剔除

- **English Name**: Washout Window & Prevalent Case Exclusion  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Washout period, Incident user design, Prevalent user bias, 清洗期去现患
- **Pitfall Stage**: `表型与编码`

> **问题 (Problem)**: 基线未设足够长既往观察窗，把早已患病或长期服药者误当成新发病例/新用药者。
> **解法 (Solution)**: 在 T0 前强制要求固定观察清洗期（如 6–12 个月无目标结局与目标药物处方），联合自报病史、用药史与住院记录三重剔除。

**一句话定位**: 在 T0 前设置足量清洗期剔除既患与现患用药者，防止倒果为因与存活者偏倚。
**新手小情景 (Beginner Scenario)**: 【情景】你在某三甲医院 EHR 里把“2020 年首次出现糖尿病诊断码”的患者当成新发糖尿病病例，追踪他们后续吃药与并发症的关系。【为啥踩坑】很多人其实十年前就在外院确诊糖尿病了，只是 2020 年头一次来这家医院看病建档；不加过滤就把大量病程十年的老病人（现患）混进了新发队列，严重扭曲基线风险。【怎么破】强制规定一段入组前连续在保/在册的清洗期（Washout，慢病通常 1–2 年），确认期间无任何该病诊断和用药记录才算真新发，且暴露组与对照组清洗期必须等长。

**何时使用 (When to Use)**
- 所有新发疾病队列研究或新用药者 (new-user) 设计
- EHR/理赔数据开库初期容易混入既往未录入病史的现患者
- 需平衡清洗期长度与可用样本保留率

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 仅凭基线一次自报问卷排除 | 联合电子病历与既往处方能堵住自报漏填的隐性现患病例 |
| 固定日历日全员统一起点 | 需保证每人 T0 前均有至少 W 天可观测记录（非入库首日即起点） |

**失效红线 (Failure Red Lines)**
- 未确认T0前有充足连续参保/注册观测窗口就默认“既往无病”
- 纳入已耐受长期服药者(prevalent users)掩盖早期不良反应
- 清洗期选得过长导致仅剩极少年轻/特殊健康样本

**顶刊创新组合**: 等长固定回溯清洗窗 (1-2 年) + 拉长清洗窗敏感性验证新发纯度 · 全历史回溯 vs 固定窗口双口径对比防范不对称漏判

**检索分面**: outcome=`time_to_event, binary` | exposure=`binary_treatment, continuous_nonlinear` | pain_point=`time_zero_immortal, coding_phenotype_bias`
**适配数据库**: Claims, Medicare, CPRD, EHR, TriNetX, Registry

**数据前提**
- 受试者入组前连续在保/在册记录起止日期与既往诊断/处方明细
- 暴露组与对照组必须采用完全相同长度的基线清洗观察窗

**核心工具包**: R: `dplyr` | Stata: `keep`

**R 最小可运行骨架**
```r
library(dplyr)
set.seed(1103); n <- 300
df <- data.frame(id = 1:n, pre_enroll_days = sample(180:900, n, TRUE),
                 prior_dx = rbinom(n, 1, 0.12), prior_rx = rbinom(n, 1, 0.15))
clean <- df %>% filter(pre_enroll_days >= 365, prior_dx == 0, prior_rx == 0)
cat(sprintf('Incident cohort after 365d washout: %d/%d\n', nrow(clean), n))
```

**Stata 代码骨架**
```stata
keep if pre_enroll_days >= 365
keep if prior_dx == 0 & prior_rx == 0
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 报告入组前连续在册/参保清洗期长度 (如 365 天) 及因现患/既往用药被剔除的人数
- [ ] 确认暴露组与对照组清洗窗等长，防止因可用历史长度不同造成不对称错分
- [ ] 在敏感性分析中延长清洗窗 (如 1 年→2 年或全历史) 检验发病率与效应量稳定性

**顶刊范例 (Verified Exemplars)**
- **American journal of epidemiology (2025)** — AJE 在 Medicare 库开发并验证精准区分新发与现患痴呆的回溯算法  
  *Developing a novel algorithm to identify incident and prevalent dementia in Medicare claims-the ARIC Study.* (DOI: `10.1093/aje/kwaf166` | PMID: `40754790` | PMCID: `PMC12459984`)
- **Heart rhythm (2025)** — Heart Rhythm 系统测算理赔库估计房颤真实新发率的最优回溯清洗窗长度  
  *The optimal lookback period for estimating incidence and temporal trends in atrial fibrillation.* (DOI: `10.1016/j.hrthm.2025.07.053` | PMID: `40886748`)
- **Journal of epidemiology and population health (2025)** — 理赔库实证评估不同回溯清洗期长度对心衰、肝病与 HIV 发病率估计的偏倚  
  *Effect of lookback period length on disease incidence estimates in claims databases.* (DOI: `10.1016/j.jeph.2025.203144` | PMID: `41192093`)

---

## S1-04 · 反向因果延迟 — 临床前期延迟期 (Lag-Time) 防反向因果

- **English Name**: Lag-Time Window Against Reverse Causation  
- **Status**: `populated` | **Priority**: `standard`
- **Aliases**: Reverse causation lag, Protopathic bias, 前驱症状反向因果
- **Pitfall Stage**: `表型与编码`

> **问题 (Problem)**: 痴呆、肿瘤或心衰患者在临床确诊前数年的前驱症状已导致体重下降、睡眠改变或停用他汀，引发假性保护或致病关联。
> **解法 (Solution)**: 主分析或核心敏感性分析中强制设置暴露后滞后剔除窗（如剔除 T0 后前 1/2/5 年内发生的结局或设延迟起点）。

**一句话定位**: 剔除暴露后初期确诊病例以隔离慢性病亚临床前驱期导致的反向因果混淆。
**新手小情景 (Beginner Scenario)**: 【情景】你在老龄队列里追踪 5 年发现“体重下降快、平时少动的人更容易得痴呆”，于是准备下结论说“减重和久坐诱发痴呆”。【为啥踩坑】痴呆在正式确诊前的 3–5 年里，大脑早已进入前驱退变期，正是潜伏期的痴呆本身让老人嗅觉减退不想吃饭、懒得动弹——你把“果”当成了“因”（反向因果）。【怎么破】主分析或关键敏感性分析中设置延迟期（Lag-time），剔除随访前 1–3 年内就确诊的病例，如果剔除后关联消失，就能及时识破反向因果假象、避免发错结论。

**何时使用 (When to Use)**
- 潜伏期长伴临床前生理改变结局(痴呆/肿瘤/全因死亡)
- 怀疑“低BMI/低胆固醇/戒酒导致高死亡”实为已病虚弱所致
- 药物启停直接受早期未确诊症状驱动（前驱偏倚）

**易混方法对比**

| 相似方法 | 核心差异 |
|---|---|
| 基线仅排除已确诊病例 | 慢性病确诊前 2-5 年即有亚临床代谢衰退，单纯基线排除无法防反向因果 |
| 孟德尔随机化 MR | Lag-time 是队列内部验证工具，MR 从遗传层根本消除反向因果 |

**失效红线 (Failure Red Lines)**
- 发现低胆固醇或戒酒者死亡率陡升却不做2-5年Lag分析
- 直接将早期前驱症状诱发的止痛/抑酸药当成致癌元凶
- 剔除前2年病例时未同步将所有未事件者的随访起点后移2年

**顶刊创新组合**: 阶梯延迟期剔除 (Lag 1/2/3/5 年) + 轨迹回溯检查前驱症状期 · 延迟期剔除结合孟德尔随机化双重排除反向因果

**检索分面**: outcome=`time_to_event, binary` | exposure=`continuous_nonlinear, binary_treatment` | pain_point=`coding_phenotype_bias, time_zero_immortal`
**适配数据库**: UKB, HRS, CHARLS, SHARE, CPRD, Registry

**数据前提**
- 足够长的随访年限 (慢病/痴呆/肿瘤通常需 ≥5-10 年) 以支撑剔除早期事件
- 记录随访期精确发病时间以实施 1 年、2 年或 5 年延迟截断

**核心工具包**: R: `survival, dplyr` | Stata: `stcox`

**R 最小可运行骨架**
```r
library(survival); library(dplyr)
set.seed(1104); n <- 400
dat <- data.frame(fu_yr = rexp(n, 0.12), ev = rbinom(n, 1, 0.4),
                  x = rnorm(n), age = rnorm(n, 64, 7))
for (lag in c(0, 1, 2)) {
  sub <- filter(dat, fu_yr > lag)
  fit <- coxph(Surv(fu_yr - lag, ev) ~ x + age, data = sub)
  cat(sprintf('Lag=%dy: n=%d, ev=%d, HR=%.2f\n', lag, nrow(sub), sum(sub$ev), exp(coef(fit)['x'])))
}
```

**Stata 代码骨架**
```stata
foreach lag in 0 1 2 {
  stset fu_yr, failure(ev==1)
  stcox x age if fu_yr > `lag'
}
```

**审稿人核查清单 (Reviewer Checklist)**
- [ ] 根据目标疾病临床前驱期长度合理设定延迟窗 (急性病数周、肿瘤 1-2 年、痴呆 2-5 年)
- [ ] 明确写出剔除早期病例后剩余的样本数与事件数，检验是否因效能下降导致宽区间
- [ ] 比较 0 年、1 年、2 年及更长延迟期 HR 变化趋势，识别关联是否随延迟拉长迅速衰减

**顶刊范例 (Verified Exemplars)**
- **European journal of epidemiology (2021)** — Eur J Epidemiol 评估体力活动与死亡研究中反向因果及测量误差的偏倚幅度  
  *Physical activity and all-cause and cause-specific mortality: assessing the impact of reverse causation and measurement error in two large prospective cohorts.* (DOI: `10.1007/s10654-020-00707-3` | PMID: `33428024` | PMCID: `PMC8035269`)
- **Neurology (2023)** — Neurology 女性长随访队列用延迟期剖析体力活动与帕金森前驱期反向因果  
  *Association of Physical Activity and Parkinson Disease in Women: Long-term Follow-up of the E3N Cohort Study.* (DOI: `10.1212/wnl.0000000000207424` | PMID: `37197993` | PMCID: `PMC10435054`)
- **Clinical gastroenterology and hepatology : the official clinical practice journal of the American Gastroenterological Association (2022)** — 190 万老龄队列用延迟期扩展 Cox 排查 PPI 与死亡关联中的前驱症状偏倚  
  *The Mortality Risk of Proton Pump Inhibitors in 1.9 Million US Seniors: An Extended Cox Survival Analysis.* (DOI: `10.1016/j.cgh.2021.01.014` | PMID: `33453399` | PMCID: `PMC12381940`)

---
