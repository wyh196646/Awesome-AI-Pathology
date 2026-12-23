# IJCV（International Journal of Computer Vision）计算病理专题恢复与补录（2026-12-23）

依据已生效的 **SCIE 收录 + 中科院 2025 升级版大类 1–2 区**（`IJCV` 为大类 2 区，CAS #9415 / SCIE #4316 / WoS 2026 SCIE）与**全库深度学习直接相关**准入规则，本次对 **International Journal of Computer Vision（IJCV）** 进行了全库恢复与专项补录：恢复 `2026-10-08` 分区收紧时移出的全部 **6 篇** IJCV 计算病理核心论文，并额外核验新增 **3 篇** 此前未收录的深度学习计算病理论文，共纳入 **9 篇** 经 Springer 官方页面与摘要逐条核实的论文（全库活跃条目由 `4,596` 增至 **`4,605`**）。

## 1. 检索范围与审查方法

- **本地全量元数据初筛**：全量扫描 `crossref_0920-5691.json` 中 `2022–2026` 年共 **`1,496`** 条 IJCV 记录。
- **官方检索补查**：在 Springer Link（`facet-journal-id=11263`，`content-type=Article`）检索 `histopathology`（10 篇）、`pathology`（17 篇）及扩展词组，叠加 `2026-10-08` 历史移除列表（6 篇）与早期文献检索。
- **逐篇官方页与代码核验**：合并去重后对 **`39`** 个独立 IJCV DOI 逐一抓取 Springer 官方文章页面核验标题、正式卷期与出版年、完整摘要与 GitHub 代码链接（并抽检源码仓库确认评测数据集是否包含病理/组织显微图像）。

## 2. 本次纳入的 9 篇 IJCV 论文（全部通过深度学习直接相关准入）

| 年份 | 类型 | 题目 | DOI / 代码 |
| --- | --- | --- | --- |
| 2026 | 恢复 | Achieving High-Fidelity and Consistent Super-Resolution in Pathological Images using a Novel Consistency-Restricted Diffusion Framework | [10.1007/s11263-026-02972-3](https://doi.org/10.1007/s11263-026-02972-3) / [CorPiR](https://github.com/ZHT150798/CorPiR) |
| 2026 | 恢复 | FourierMIL: Fourier Filtering-based Multiple Instance Learning for Whole Slide Image Analysis | [10.1007/s11263-025-02679-x](https://doi.org/10.1007/s11263-025-02679-x) / [ijcv2025](https://github.com/vkola-lab/ijcv2025) |
| 2026 | 恢复 | Multiple Instance Learning Framework with Masked Hard Instance Mining for Gigapixel Histopathology Image Analysis | [10.1007/s11263-025-02587-0](https://doi.org/10.1007/s11263-025-02587-0) / [MHIM-MIL](https://github.com/DearCaat/MHIM-MIL) |
| 2026 | 恢复 | Semantic Segmentation for Histopathology using Learned Regularization based on Global Proportions | [10.1007/s11263-026-02856-6](https://doi.org/10.1007/s11263-026-02856-6) / [VSLP](https://github.com/xiaoliangpi/VSLP) |
| 2025 | 新增 | FlowSDF: Flow Matching for Medical Image Segmentation Using Distance Transforms（MoNuSeg 细胞核 & GlaS 腺体分割） | [10.1007/s11263-025-02373-y](https://doi.org/10.1007/s11263-025-02373-y) / [FlowSDF](https://github.com/leabogensperger/FlowSDF) |
| 2025 | 恢复 | RepSNet: A Nucleus Instance Segmentation Model Based on Boundary Regression and Structural Re-Parameterization | [10.1007/s11263-024-02332-z](https://doi.org/10.1007/s11263-024-02332-z)（注：摘要所附 GitHub 链接返回 404，已按校验规范省略） |
| 2024 | 新增 | Domain Generalization with Small Data（多中心乳腺组织病理 NKI/VGH/IHC 上皮-间质分类） | [10.1007/s11263-024-02028-4](https://doi.org/10.1007/s11263-024-02028-4) |
| 2024 | 恢复 | Learning to Generalize over Subpartitions for Heterogeneity-Aware Domain Adaptive Nuclei Segmentation | [10.1007/s11263-024-02004-y](https://doi.org/10.1007/s11263-024-02004-y) |
| 2021 | 新增 | A Comprehensive Analysis of Weakly-Supervised Semantic Segmentation in Different Image Domains（含组织病理学弱监督语义分割系统评测） | [10.1007/s11263-020-01373-4](https://doi.org/10.1007/s11263-020-01373-4) / [wsss-analysis](https://github.com/lyndonchan/wsss-analysis) |

- **去重说明**：`papers/2023.md` 中的 `ICCV 2023` 版 `MHIM-MIL`（`arXiv:2307.15254`）按独立的已核实会议版本予以保留；IJCV 2026 版为题名与实验范围均不同的扩展期刊版（12 项基准评测），保留期刊正式记录并更新证据。

## 3. 主要排除项说明（其余 30 个筛选 DOI）

- **放射影像 / 眼科 / 内镜 / CT-MRI / 冷冻电镜等非病理范围**：如 `APEX`（胸片 X 光凝视估计 `10.1007/s11263-026-03127-0`）、`MRM++`（眼科眼底及 UK Biobank 遗传预训练 `10.1007/s11263-026-02938-5`）、`A Survey of Medical Vision-and-Language Applications`（主体为放射多模态综述 `10.1007/s11263-026-02973-2`）、`MammoDG`（乳腺 X 线摄影）、`GEM-3D`（脑 MRI/腹部 CT）、`DFQ-SAM`（AbdomenCT1K）、`Vox-UDA`（冷冻电镜断层扫描）、`InfProto`（肠息肉/手术器械）、`PICK`（CT/MRI 器官分割）、`Deep Attention Learning...`（CT 胰腺癌淋巴结转移）、`CCL-Seg`、`Neural ODEs`（脑 MRI/斑马鱼鳍）、`Adversarial Confidence Learning` 等。
- **非深度学习早期工作**：`Stacked Predictive Sparse Decomposition for Classification of Histology Sections`（IJCV `2015`, `10.1007/s11263-014-0790-9`）采用字典学习 + 空间金字塔匹配 + 线性 SVM，无实质深度学习模型贡献，按全库深度学习准入规则排除。
- **通用场景分割 / 领域泛化方法**：如 `NoisyWSSOS`（`10.1007/s11263-026-03067-9` 仅将“pathological objects”作为复杂场景举例）等未在病理/组织切片图像上评测。
