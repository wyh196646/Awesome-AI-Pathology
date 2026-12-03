# 按综述与研究方向补查病理 AI

检索截至 **2026-12-02 UTC**。新增 **96 篇**，其中 57 篇会议或工作坊论文、
26 篇期刊论文、13 篇预印本。
另将 15 条预印本迁移至正式会议版本，更正
3 条链接或归类。索引现有 **4,308 条**。

## 综述先行

查阅九份综述或评测文献，七份可提取参考文献，得到 783 条引文记录。
MIL 综述以 patch 表征、聚合和训练目标划分方法。基础模型综述区分视觉自监督、
图文对齐和生成式模型。临床综述按诊断、预后、标志物、质控与工作流的环节查论文。
Agent 综述将工具选择、控制流和外部证据分开。空间组学综述增加了配准、整合、
表达预测、检索与评价。研究方向表已纳入[维护方法](../search-method.md)。

例如，Agent 综述的参考文献链追回 Nature Cancer 的工具调用式肿瘤决策研究、
CASSIA 的单细胞注释和 Nature Communications 的肿瘤微环境图学习。随后对照近期
会议和期刊，补查综述无法覆盖的新工作。综述被用于发现候选，正式收录仍执行原准入规则。

- [数字与计算病理综述](https://www.nature.com/articles/s44222-023-00096-8)
- [MIL 综述](https://arxiv.org/html/2408.09476)
- [病理基础模型综述](https://www.ijcai.org/proceedings/2025/1193.pdf)
- [多模态基础模型综述](https://arxiv.org/html/2503.09091)
- [病理 Agent 综述](https://doi.org/10.1186/s12967-026-08829-0)
- [空间转录组视觉方法综述](https://doi.org/10.1093/bib/bbag255)

## 研究方向与实际补录

| 方向 | 本轮例子 |
| --- | --- |
| 全切片与 MIL | OrdPath-MIL、QLabelMIL、分布池化 MIL |
| 病理基础模型与表征 | RudolfV 2、PathPool、MerMED-FM |
| MLLM、报告与定位 | ReferralSeg、PaiXBench、Graph-Constrained Visual Grounding |
| Agent、工具调用与诊断工作流 | PathTrace、TissueLab、Nature Cancer 自主肿瘤决策 Agent |
| 空间组学与缺失模态 | QUERY-ST、FIRB、PAST、[CIPHER，原题 Scaling integrated spatial proteomics](../../papers/2026.md#medrxiv)、[Image2Count，原题 Prediction of single cell expression](../../papers/2026.md#npj-precision-oncology)、GEASO |
| 单细胞、微环境和组织结构 | CASSIA、GASTON-VI、SpaCEy |
| 核分割、染色、细胞学与成像 | MetaSSL、PointFormer、HemaHier、TriPath、GramGAN、SputNet |
| 分型、预后与治疗反应 | 结直肠癌多中心预后、MIST、卵巢癌病理化疗反应评测 |
| 可靠性、基准与临床泛化 | COSAS、肾活检罕见病灶的跨医院和跨扫描仪验证 |

本轮也补入 Lanfeng Zhong 合著的 **MetaSSL** 和 **DGHFA**，分别通过 DigestPath
组织分割实验和组织病理图像上的模型蒸馏实验核实。DGHFA 的单章出版年份为 2026，
官方会议与论文集标题均为 MICCAI 2025，按会议年份归档。
[Springer 会议与章节信息](https://link.springer.com/chapter/10.1007/978-3-032-04978-0_14)

PathMMU 改用 ECCV 正式版，
PathFinder 补 ICCV 论文链接，ACMIL 代码链接从另一篇随机采样 MIL 纠回。
COSAS 和 HyM2Surv 先在线发表，出版社已安排在 2027 年卷，依卷期归档。

## 检索与深度学习筛选

- PubMed 对 2023–2026 年分别运行九组主题查询，共 36 组，每组最多读
  30 个相关度命中，获得 890 个不同 PMID。批量取摘要时存在请求与响应
  PMID 不一致，缩小批次重试后有 325 个匹配元数据记录，另有
  565 个请求标识待恢复。补录逐篇通过 Crossref、
  出版社或官方原文核对身份和实验。
- Europe PMC 运行 37 组，其中 22 组返回、15 组因限流或
  连接错误未完成。同期补充查询返回 49 个近期预印本索引记录，并逐篇核实
  选中稿件的 arXiv、bioRxiv、medRxiv 或 Research Square 原始版本。
- 核对 MICCAI 2026 COMPAYL、MISO、iMIMIC、REG2026 四项官方活动的 95 篇论文摘要，
  分辨工作坊和主会，已在库的预印本核对作者后迁移，保留原链接。
- 正式期刊执行 SCIE 与中科院 2025 升级版大类一区条件。普通显微镜改装、仅用于
  常规预处理的神经分割、Gamma 归一化及纯最近邻集成均有排除实例。混合方法须能
  指出实际参与研究的神经模块。模型评测、数据集和综述须明确直接支持深度学习。
- PubMed 和 Europe PMC 合计保存 751 个独立来源标识的候选和已匹配记录。
  569 条索引记录仍待范围和出版身份逐条审阅；
  引用记录也仅作为查找线索。本轮是按研究方向补查，周更平台检查点及既有待审队列
  继续沿用当前状态。

[查询和综述种子](2026-12-03-topic-backfill-queries.json) · [逐篇决定](2026-12-03-topic-backfill-decisions.json) ·
[检索记录和综述引文](2026-12-03-topic-backfill-candidates.json) · [统计](2026-12-03-topic-backfill.json)
