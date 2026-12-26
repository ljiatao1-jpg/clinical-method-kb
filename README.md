# clinical_method_kb

人机共用的临床研究数据分析决策知识库（Human-and-AI Clinical Research Data Analysis Decision Knowledge Base）。支持 **30 秒静态网页反向选法**，以及面向 AI 智能体的 **结构化 JSON / Markdown 决策索引**。

## 在线访问 (GitHub Pages)

- **在线网址**：https://ljiatao1-jpg.github.io/clinical-method-kb/（零后端纯静态单页，电脑/平板/手机浏览器即开即用，支持 30 秒反向选法与全局即时检索）
- **当前版本**：`v2.1.0`（**77/77 张卡 100% 满血**，**251/251 篇**顶刊范例经 EuropePMC / 本地 XML 实测核验 0 错误，**77 条**新手三段式详细小情景）

## 架构概览 (Dual-Track Architecture)

- **主线方法库 (`data/main_track.json`)**：覆盖 9 大分析场景、**61 张**独立方法卡（基础结局与效应建模、生存分析含 RMTL、混杂控制与因果估计、时变混杂与动态方案、纵向轨迹与多状态转移、复杂暴露与机制分析含 GAM 与 PCA/LPA、临床预测与诊断评价含 ROC/DeLong/时依 ROC、准实验/药物警戒/遗传因果推断含 ITS 与 ROR/PRR/BCPNN、缺失/交互/多重比较校正 FDR/敏感性/跨队列合并），共 **203 篇**核验顶刊范例。
- **支线防坑指南 (`data/side_track.json`)**：覆盖 4 大上游数据与研究设计类别、**16 张** `问题 (problem) -> 解法 (solution)` 防坑卡（表型与编码、多源链接治理、数据库偏倚、特殊设计选择），共 **48 篇**核验顶刊范例。
- **单一事实来源 (SSOT)**：所有构建产物均由 `data/*.json` 经质量门禁校验后编译生成。未补充经核验顶刊范例的骨架卡须显式标记为 `待补范例`，严禁编造文献。

## 目录结构

```text
clinical_method_kb/
├── index.html                  # 编译生成的零后端单文件静态网页（可直接打开或部署 GitHub Pages）
├── data/
│   ├── main_track.json         # 主线方法卡 SSOT
│   └── side_track.json         # 支线防坑卡 SSOT
├── templates/
│   └── index.html              # 静态网页壳模板（/* __KB_DATA_JSON__ */ 注入位点）
├── scripts/
│   ├── schema.py               # 枚举、视觉宽度计算、禁用词、术语标准化与 JSON 工具
│   ├── validate.py             # 结构、宽度、术语、防污染、去重与实时文献核验门禁
│   ├── build.py                # 校验后编译生成 docs/ 与 index.html
│   ├── scan_journals.py        # 顶刊与本地中立池候选方法扫描器（只读、支持离线）
│   └── ingest_paper.py         # 单篇/结构化文献准入校验与原子更新工具
├── docs/                       # 自动生成的 Markdown 知识库与 AI_INDEX.md / kb_bundle.json
└── tests/                      # 单元测试、CLI 烟雾测试、R 语法与网页渲染验证
```

## 常用命令 (CLI)

### 1. 离线质量与规则校验
```bash
python scripts/validate.py --data-dir data --json-report docs/validation_report.json
```

### 2. 联网与本地 XML 文献溯源核验
```bash
python scripts/validate.py --data-dir data --check-network --xml-dir "D:\antigravity工作目录\method_kg" --json-report docs/validation_network_report.json
```

### 3. 编译 Markdown 文档库与静态网页
```bash
python scripts/build.py --data-dir data --docs-dir docs --template templates/index.html --out-html index.html
```

### 4. 扫描候选新方法（不自动写入 `data/`）
```bash
# 离线扫描本地 650 篇中立池
python scripts/scan_journals.py --offline --pool-dir "D:\antigravity工作目录\method_kg" --kb-dir data --out docs/candidate_methods.json

# 联网扫描近 5 年顶刊 + 本地池
python scripts/scan_journals.py --years 5 --max-per-journal 25 --pool-dir "D:\antigravity工作目录\method_kg" --kb-dir data --out docs/candidate_methods.json
```

### 5. 单篇文献准入校验与增量更新
```bash
# 预检（支持 --doi / --pmid / --pmcid / --pdf / --json，重复文献返回退出码 2）
python scripts/ingest_paper.py --doi "10.1007/s00134-025-07979-x" --target-card M2-01 --dry-run

# 原子写入、校验并重新编译（任一环节失败自动回滚）
python scripts/ingest_paper.py --json path/to/update.json --apply
```

### 6. 运行自动化测试
```bash
python -m unittest discover -s tests -v
```

## GitHub Pages 部署

`index.html` 为自包含静态单页（无任何外部 CDN/脚本依赖），将仓库根目录推送至 GitHub 并开启 GitHub Pages（`main` 分支根目录）即可直接在线访问，亦可通过浏览器本地打开 `index.html`。
