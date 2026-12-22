# IEEE TIP 补录与 IEEE Transactions 中科院 2025 大类 1 区全库核查（2026-12-22）

本次专项核查与增补同时解决两项问题：一是在主页 [README.md](../../README.md) 期刊目录与历史年份清单中补齐并系统回溯 **IEEE Transactions on Image Processing（IEEE TIP）** 论文；二是对中科院 2025 升级版期刊分区表与 SCIE 名录中的全部 **IEEE Transactions** 及关联综述期刊进行全库核对，补入此前遗漏但符合 **SCIE 收录 + 中科院 2025 升级版大类 1 区** 双门槛的 **10 本 IEEE 期刊**及相应深度学习病理/空间组学/单细胞论文。

全库活跃索引由 `4,537` 条增至 **4,596** 条（净增 **59 篇** 正式期刊论文，另完成 **4 篇** 既有 arXiv 预印本向正式期刊的迁档升级，其中含从 [data/excluded-journal-identities.json](../../data/excluded-journal-identities.json) 恢复的 **5 篇** 原先因白名单缺失而被误拒的 IEEE 大类 1 区论文）。

## 1. IEEE TIP 目录修复与系统补录（6 → 31 篇）

- **目录与重复标题修复**：`config/journal-policy.json` 原已登记 `IEEE TRANSACTIONS ON IMAGE PROCESSING`（CAS #8588、SCIE #3948、WoS 2026 JCR 第 11 页），但未列入 [README.md](../../README.md) 可见期刊清单，且 [papers/2026.md](../../papers/2026.md) 中 `10.1109/tip.2026.3700912`（HiraST）曾被挂在未映射别名 `Ieee Transactions On Image Processing : A Publication Of The Ieee Signal Processing Society` 下。本次已补充标准别名、归并重复小节，并在 [README.md](../../README.md) 顶层介绍、Highlights、Zone-1 列表及 2018–2022 历史栏目补全条目。
- **检索与逐条审阅**：无过滤拉取 PubMed 2023–2027 全量 IEEE TIP（`2,470` 篇）并叠加 OpenAlex 2018–2027 补充检索（额外 `+177` 篇，合并去重 `2,647` 篇），初筛后逐条审阅 `63` 篇完整摘要并核验 Crossref 卷期与代码链接：
  - **新增 23 篇**：2026 年 `7` 篇、2025 年 `4` 篇、2024 年 `2` 篇、2023 年 `1` 篇、2022 年 `2` 篇、2021 年 `1` 篇、2020 年 `4` 篇、2019 年 `1` 篇、2018 年 `1` 篇（如 ZSPMLG、LoHo、NSB-H2GAN、ConCLR、UFPF、CPP-Net、Big-Hypergraph Survival Neural Network、Her2Net 等；纯数学稀疏/张量低秩、随机森林、非深度学习变分反卷积及无病理/细胞数据集的常规分割均已排除）。
  - **预印本迁档 2 篇**：`arXiv:2507.05843`（USIGAN `10.1109/tip.2026.3679993`）与 `arXiv:2411.11262`（Cross-Patient Pseudo Bags `10.1109/tip.2026.3654402`）迁移至 `2026 IEEE Transactions on Image Processing` 并保留预印本徽章。

## 2. 全部 IEEE Transactions 核查结论（白名单 101 → 111 本）

逐行核验 [cas2025-hebtu.xls](../../config/journal-policy.json) 与 SCIE/WoS 2026 表，中科院 2025 大类 1 区且 SCIE 收录的 IEEE Transactions 共 **30 本**（另有 7 本非 Transactions 的 Zone-1 期刊）。

### 已在白名单（4 本）
| 期刊 | ISSN / eISSN | CAS 2025 / SCIE 行 | 状态说明 |
| --- | --- | --- | --- |
| IEEE Transactions on Medical Imaging | `0278-0062` / `1558-254X` | #8600 / #3960 | 原已重点维护 |
| IEEE Transactions on Pattern Analysis and Machine Intelligence | `0162-8828` / `1939-3539` | #8614 / #3973 | 原已专项补录 |
| IEEE Transactions on Image Processing | `1057-7149` / `1941-0042` | #8588 / #3948 | 本次修复别名、目录展示与系统补录（6 → 31） |
| IEEE Transactions on Neural Networks and Learning Systems | `2162-237X` / `2162-2388` | #8610 / #3969 | 现有 6 篇；OpenAlex 2023–2027 存在 59 条候选线索，可后续专项补录 |

### 本次新增纳入的 10 本 CAS 2025 大类 1 区 + SCIE 期刊
| 期刊 | ISSN / eISSN | CAS / SCIE / JCR 页 | 本次新增 / 迁档 / 恢复 |
| --- | --- | --- | --- |
| IEEE Transactions on Circuits and Systems for Video Technology | `1051-8215` / `1558-2205` | #8555 / #3914 / p.20 | +11 篇（含恢复 `10.1109/tcsvt.2024.3400876`） |
| IEEE Transactions on Multimedia | `1520-9210` / `1941-0077` | #8605 / #3963 / p.24 | +7 篇（均为 2026 年） |
| IEEE Transactions on Knowledge and Data Engineering | `1041-4347` / `1558-2191` | #8597 / #3957 / p.18 | +5 篇（空间转录组/单细胞多组学聚类与 GNN） |
| IEEE Transactions on Fuzzy Systems | `1063-6706` / `1941-0034` | #8582 / #3942 / p.23 | +6 篇（含恢复 `FMDNN`） |
| IEEE Transactions on Cybernetics | `2168-2267` / `2168-2275` | #8570 / #3930 / p.18 | +1 篇（恢复 `FedDBL`） |
| IEEE Transactions on Systems, Man, and Cybernetics: Systems | `2168-2216` / `2168-2232` | #8631 / #3988 / p.32 | +1 篇新增 + 1 篇迁档（`arXiv:2501.15520`） |
| IEEE Transactions on Evolutionary Computation | `1089-778X` / `1941-0026` | #8581 / #3941 / p.10 | +1 篇（恢复 `10.1109/tevc.2022.3178299`） |
| IEEE Transactions on Industrial Informatics | `1551-3203` / `1941-0050` | #8590 / #3950 / p.24 | +1 篇 |
| IEEE Transactions on Information Forensics and Security | `1556-6013` / `1556-6021` | #8592 / #3952 / p.30 | 已入白名单（OpenAlex 2023–2027 未见病理/组学命中，排除生物特征安全类） |
| IEEE Reviews in Biomedical Engineering | `1937-3333` / `1941-1189` | #8530 / #3892 / p.10 | +3 篇新增（含恢复 `10.1109/rbme.2024.3425769`）+ 1 篇迁档（`arXiv:2505.10993`） |

### 其他不符合或非本领域的 IEEE 期刊说明
- **其余 17 本中科院 1 区 + SCIE IEEE Transactions**：涵盖天线传播、电力电子、电力系统、无线通信、微波、移动计算、智能电网、可再生能源、软件工程、机器人、机电一体化、遥感等非生物医学病理领域，暂不列入白名单以保持目录聚焦。
- **仍不符合大类 1 区门槛的常见生物医学/信号 IEEE 期刊（保持排除）**：
  - **大类 2 区**：`IEEE Journal of Biomedical and Health Informatics`（CAS #8484，虽为 TOP 期刊但大类 2 区）、`IEEE Transactions on Biomedical Engineering`（#8553）、`IEEE Transactions on Visualization and Computer Graphics`（#8637，2 区 TOP）、`IEEE Transactions on Signal Processing`（#8626，2 区 TOP）、`IEEE Transactions on Computational Imaging`（#8563）、`IEEE Transactions on Big Data`（#8551）、`IEEE Transactions on Biomedical Circuits and Systems`（#8552）、`IEEE Transactions on Radiation and Plasma Medical Sciences`（#8620，非 SCIE）。
  - **大类 3 区**：`IEEE-ACM Transactions on Computational Biology and Bioinformatics`（#8643，大类 3 区且非 SCIE）、`IEEE Transactions on NanoBioscience`（#8606）、`IEEE Transactions on Medical Robotics and Bionics`（#8601，非 SCIE）。

## 3. 本地校验结果
- `py scripts/journal_policy.py`、`py scripts/deep_learning_scope.py`、`py scripts/refresh_index.py` 与 `py -m unittest discover -s tests` 全部通过（`46` 项单元测试 `OK`，活跃索引总计 `4,596` 条，全部年度文件均低于 `500 KiB` 渲染上限）。
