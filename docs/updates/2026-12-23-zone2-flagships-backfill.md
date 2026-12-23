# 知名中科院大类 2 区 SCIE 期刊计算病理论文系统恢复与补录（2026-12-23）

在扩展期刊门槛至 **SCIE 收录 + 中科院 2025 升级版大类 1–2 区** 后，本次面向 **22 本**高影响力计算病理、医学人工智能、经典病理学会会刊、基准数据集及空间/单细胞方法二区 SCIE 期刊开展逐篇深度学习准入复核，共从 `2026-10-08` 清理基线与后续解锁队列中恢复并补录 **`647` 篇**正式期刊论文（涉及 **`20` 本**实际有合格成果的期刊，另将 `1` 篇既有 arXiv 预印本迁档至正式期刊，净增 **`646` 条**），全库活跃条目由 `4,605` 增至 **`5,251`** 条。

## 1. 逐篇审查与准入统计

本次对基线归档中的 **`816` 篇**候选（其中 `771` 篇具备完整本地摘要）与 **`14` 篇** `2026-10-08` 之后新解锁的高影响力二区论文进行了逐类核查：

| 审查类别 | 数量 | 结论说明 |
| --- | ---: | --- |
| 基线明确深度学习论文（`clean_dl`） | `501` | 纳入（排除误匹配 `UNI` 的 *PBMCpedia* 数据库 1 篇） |
| 基线交叉模态/边界核验论文（`risky_dl`） | `17` | 纳入（排除非病理细胞系药物反应 `DeepFusionCDR` 1 篇） |
| 基线无本地摘要高价值条目（`no_abs`） | `39` | 纳入（包含 BRACS/NuCLS/HunCRC 等数据集与经典方法；排除 2011 综述、纯 OT 图推断等 6 篇） |
| 基线无显式深度学习词条目逐篇复核（`ambig`） | `79` | 纳入（仅保留明确神经网络方法、DL 支撑数据集与临床 AI 评估综述；排除 85 篇纯统计/NMF/R 包/湿实验研究） |
| 明确非深度学习条目（`non_dl`） | `-87` | 全部保持排除 |
| `2026-10-08` 后新解锁二区重点论文（去重后） | `11` | 纳入（`14` 篇中 `DeSpaST`、`FmH2ST`、`Spatially guided translation...` 3 篇已在基线队列覆盖） |
| 既有预印本迁档升级 | `1` | `papers/2025.md` 中 `arXiv:2504.01202` 迁档至 `2026 IEEE JBHI`（`10.1109/jbhi.2026.3703343`）并保留 `[[preprint]]` |
| **合计** | **+647 正式 / 净增 +646** | **全库活跃条目 `4,605 → 5,251`（`Nature Protocols` 2 篇与 `Neural Networks` 1 篇经复核未纳入）** |

## 2. 分期刊与分年份增量明细

### 按期刊统计（共 20 本）
| 期刊（SCIE + CAS 2025 大类 2 区） | 纳入篇数 |
| --- | ---: |
| Briefings in Bioinformatics | `161` |
| IEEE Journal of Biomedical and Health Informatics | `91` |
| Computer Methods and Programs in Biomedicine | `84` |
| Computerized Medical Imaging and Graphics | `43` |
| Scientific Data | `41` |
| Laboratory Investigation | `39` |
| PLOS Computational Biology | `36` |
| Histopathology | `31` |
| Virchows Archiv | `29` |
| Artificial Intelligence in Medicine | `23` |
| The Journal of Pathology | `23` |
| Nucleic Acids Research | `10` |
| Journal of Biomedical Informatics | `8` |
| Genomics, Proteomics & Bioinformatics | `7` |
| Biomedical Signal Processing and Control | `6` |
| GigaScience | `5` |
| The American Journal of Pathology | `5` |
| IEEE Transactions on Biomedical Engineering | `2` |
| Neurocomputing | `2` |
| Journal of the American Medical Informatics Association | `1` |

### 按年份统计
- `2026`：`205` 篇（[papers/2026.md](../../papers/2026.md) 当前 **`451.1 KiB`**，低于 GitHub `500 KiB` 渲染上限）
- `2025`：`181` 篇（[papers/2025.md](../../papers/2025.md) 当前 `216.1 KiB`，另迁出 `arXiv:2504.01202` `1` 篇）
- `2024`：`133` 篇（[papers/2024.md](../../papers/2024.md) 当前 `158.4 KiB`）
- `2023`：`113` 篇（[papers/2023.md](../../papers/2023.md) 当前 `107.6 KiB`）
- 历史年份（[README.md](../../README.md)）：`2022` 年 `9` 篇、`2021` 年 `3` 篇、`2020` 年 `1` 篇、`2019` 年 `1` 篇、`2017` 年 `1` 篇

## 3. 本地校验与证据同步
- 同步维护 `data/deep-learning-evidence/{2017..2026}.json` 与 [README.md](../../README.md) 顶部 Highlights；
- `py scripts/journal_policy.py`、`py scripts/deep_learning_scope.py`、`py scripts/refresh_index.py` 与 `py -m unittest discover -s tests`（`47` 项单元测试）全部通过。
