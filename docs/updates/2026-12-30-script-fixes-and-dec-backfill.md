# 检索脚本修复与 2026 年 12 月期刊/预印本全量补差（2026-12-30）

本次任务在**保持每周一 14:00 定时任务配置不变**（`CRON_TZ=Asia/Shanghai 0 14 * * 1`）的前提下，修复了近期检索漏检与代理 TLS 稳定性问题，上线正式期刊增量检索脚本，并将全平台检索与人工审阅截止推进至 **2026-12-29 UTC**（详见 [2026-12-30-script-fixes-and-dec-backfill-decisions.json](2026-12-30-script-fixes-and-dec-backfill-decisions.json) 与 [2026-12-30-script-fixes-and-dec-backfill-queries.json](2026-12-30-script-fixes-and-dec-backfill-queries.json)）。

本轮全库活跃条目由 `4,267` 条增至 **4,373** 条（净增 **+106** 篇：`2026.md` +110 篇、`2025.md` -3 篇、`2024.md` -1 篇），包含 **14 篇** 新增深度学习预印本、**92 篇** 新增 SCIE 且中科院 2025 大类 1–2 区正式期刊论文（**12 月全量补差**），以及 **7 篇** 既有预印本正式发表迁档（`4` 篇由 2025 迁入 2026、`1` 篇由 2024 迁入 2025 *Science Advances*、`2` 篇同在 2026 内由预印本迁入正式期刊）；撤稿移出 `0` 篇。主页 `README.md` 仅通过 `scripts/refresh_index.py` 更新年度统计与栏目锚点，未追加更新日志。

## 一、脚本与规则修复（根治漏检与网络抖动）

1. **修复 `scripts/search_arxiv_html.py` 默认返回 0 条问题**：arXiv 高级搜索页面传 `announced_date_first` 常返回空结果；已改为默认 `--date-type submitted_date`（按 `-submitted_date` 排序），并补充代理/直连交替重试与 SSL EOF 容错，本次补查共检出 `127` 条独特记录（其中比 Atom API 多检出 `25` 条 HTML 独有记录），直接独占补回 **2 篇** arXiv 新文（`2612.43153v1` 与 `2612.43174v1`），与 Atom API 合计共新增 **9 篇** arXiv。
2. **加固 `scripts/search_preprints.py` 代理与 TLS 重试**：在 `request()` 首轮即启用 `OP_IGNORE_UNEXPECTED_EOF` SSL 上下文并升级为 `6` 次代理/直连自动切换重试，避免本机代理偶发 HTTP 503/EOF 导致整批中断。
3. **新增正式期刊增量检索脚本 `scripts/search_journals.py`**：基于 `config/journal-policy.json` 全量 `242` 种 SCIE + 中科院 2025 大类 1–2 区期刊（`416` 个 ISSN），通过 Europe PMC（`NOT SRC:PPR`）与 Crossref 核心期刊通道按月/按周检索正式发表与 Online-First 论文，并内置勘误（Erratum/Corrigendum）、会议摘要（Meeting Abstract）及无 DOI 无摘要条目的噪声过滤。
4. **单元测试与维护文档同步**：更新 `docs/weekly-maintenance.md`、`docs/search-method.md` 与 `tests/test_journal_search.py` / `tests/test_arxiv_html.py`，测试套件由 `51` 项扩充至 `58` 项并全部通过。

## 二、重点正式发表迁档与新增代表性论文

- **预印本转正迁档（7 篇）**：
  - **STITCH**（bioRxiv `729557v2` -> 2026 *PLOS Computational Biology* `10.1371/journal.pcbi.1015028`）
  - **Genome-anchored foundation model embeddings**（`arXiv:2506.19681` -> 2026 *Nature Communications* `10.1038/s41467-026-78947-2`）
  - **OnSight Pathology**（`arXiv:2512.04187` -> 2026 *Nature Communications* `10.1038/s41467-026-80658-7`）
  - **PathVLM-R1**（`arXiv:2504.09258` -> 2026 *IEEE JBHI* `10.1109/jbhi.2026.3762750`）
  - **Efficient Multimodal Computational Pathology via Bilateral Reinforcement Reasoning**（`arXiv:2505.15687` -> 2026 *IEEE TMI* `10.1109/tmi.2026.3767412`）
  - **Virtual staining of label-free tissue in imaging mass spectrometry**（`arXiv:2411.13120` -> 2025 *Science Advances* `10.1126/sciadv.adv0741`）
  - **POLE mutations screening on histopathology slides**（medRxiv `26345335` -> 2026 *npj Precision Oncology* `10.1038/s41698-026-01809-z`）
- **2026 年 12 月正式期刊补差（92 篇，涵盖 40 种白名单期刊）**：
  - **Nature 正刊子刊与医学顶刊**：*Nature Cancer*（**Hist2Prot** `10.1038/s43018-026-01270-8`）、*Nature Genetics*（**STEP** `10.1038/s41588-026-02846-x`）、*Nature Biomedical Engineering*（前列腺数字病理临床决策模型 `10.1038/s41551-026-01839-9`）、*Nature Protocols*（**CODAvision** `10.1038/s41596-026-01404-3`）、*Nature Communications*（6 篇，含多中心乳腺癌诊断、PARP 抑制剂预测、细胞类型空间发现、FH 缺陷肾细胞癌、宫颈 AI 细胞学与前列腺端到端/FM 对比）、*Gut*（免疫化疗疗效多模态融合预测）、*Acta Neuropathologica*、*eBioMedicine*（**MetAssist 1.0** 结直肠淋巴结转移前瞻性临床研究）。
  - **医学图像与计算机顶刊**：*Medical Image Analysis*（4 篇，含胃肠癌原型层次图网络、多模态虚拟染色综述、VIB 原型生存预测与 **PaGeNet**）、*IEEE TMI*（**TranStain** `10.1109/tmi.2026.3766947`）、*IEEE TNNLS*（`10.1109/tnnls.2026.3758426`）、*IEEE TCSVT*（多基础模型动态集成 MIL `10.1109/tcsvt.2026.3767082`）、*IEEE JBHI*（11 篇，含 **PathUniDet**、**GC³-StainNet** 与 **SCNODE**）、*Pattern Recognition*（3 篇，含 **ARSD-MIL** 与 **HG-Cervix**）、*Modern Pathology*（4 篇）、*npj Digital Medicine*（7 篇，含 **HistoSpatial**）、*npj Precision Oncology*（3 篇）、*Advanced Science*（7 篇）。
- **新增深度学习预印本（14 篇）**：
  - **arXiv（9 篇）**：`2612.46827v1`（前列腺活检扩散伪影检测）、`2612.45919v1`（神经符号可解释子宫内膜癌分期）、`2612.45223v1`（多尺度 WSI 上下文界定）、`2612.43182v1`（**OpenFuse** 零重训基础模型融合）、`2612.43165v1`（**CASAGE** 单细胞空间基因表达预测）、`2612.41721v1`（虚拟染色归因分析）、`2612.46177v1`（血液系统肿瘤多类别可解释分类）、`2612.43153v1`（病理 AI 训练切片挑选）与 `2612.43174v1`（病理空间基因表达保真度评估）。
  - **bioRxiv / medRxiv / Research Square（5 篇）**：**PAST**（bioRxiv `776577v1`）、Siamese ConvNeXt 组织切片完整性质控（bioRxiv `773798v1`）、结直肠病理 CNN 分类（bioRxiv `777037v1`）、**Stratipath Breast** 北美预后验证（medRxiv `26371343v1`）与 **spEnhance** 空间多组学超分辨重建（Research Square `rs-11765483/v1`，官网与 GitHub 确认包含 H&E 与 UNI 特征提取）。
- **关键核查排除与防回流**：
  - 核查发现 `arXiv:2612.34294v1` 已发表于 *BMC Medical Informatics and Decision Making*（中科院 2025 大类 3 区），`rs-10460501/v1` 已发表于 *Scientific Reports*（3 区），已排除并登记至 `data/excluded-journal-identities.json` 防止回流；排除生物样本库政策综述 `preprints202612.2246.v1` 并登记至 `data/excluded-topic-identities.json`；同步排除 CT 纯放射学 **CTransNet**、无图像测序 **GPSai**、光学超瞳研究、编辑亮评及读者来信等非范围论文。

## 三、检索区间与本地校验

- **arXiv Atom API**：`2026-12-24` 至 `2026-12-29 UTC` 完整（`87` 条独特记录、`56` 候选）；**arXiv HTML 补充检索**（`submitted_date`）：`2026-12-15` 至 `2026-12-29 UTC` 完整（`127` 条独特记录、`97` 候选、`0` 错误），成功检查点推进至 **`2026-12-29`**。
- **bioRxiv / medRxiv**：`2026-12-27` 至 `2026-12-29 UTC` 完整（bioRxiv `575` 记录 / `44` 候选；medRxiv `133` 记录 / `7` 候选），检查点均推进至 **`2026-12-29`**。
- **Europe PMC 扩展预印本 + 7 站点交叉检索**：`2026-12-14` 至 `2026-12-29 UTC` 完整（`2,057` 记录 / `1,103` 候选，`0` 错误），`last_retrieval_until` 推进至 **`2026-12-29`**，历史待审队列保持 `last_successful_until: null`。
- **正式期刊增量检索**：`2026-12-01` 至 `2026-12-29 UTC` 完整（Europe PMC `3,119` + Crossref 新增 `2,596` = `5,715` 独特记录、`2,918` 候选、`0` 错误），`formal_journals.last_successful_until` 推进至 **`2026-12-29`**。
- 四项本地校验全部通过：`journal_policy.py`（`journal 1637 / conference 1000 / preprint 1735 / technical_report 1`）、`deep_learning_scope.py`（`active_entries 4373 / evidence_records 4372`）、`refresh_index.py`（`4,373` 条）与 `unittest`（`58` 项全部 OK）；最大单文件 `papers/2026.md` 体积为 `364,814` 字节（< 500 KiB）。
