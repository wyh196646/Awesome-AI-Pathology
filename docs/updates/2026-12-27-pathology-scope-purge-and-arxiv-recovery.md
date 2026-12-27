# 2026-12-27 全库计算病理边界清理与 arXiv 漏检恢复记录

- **执行日期**: `2026-12-27`（检索截止完整 UTC 日：`2026-12-26`）
- **全库条目变化**: `5251` → 清理非病理 `1085` → 补录病理 `84` → 现有 **`4250`**

## 一、全库非病理范围清理（共移除 1,085 篇）

- **纯单细胞测序与无病理图像流式/单细胞分析（`PURGE_PURE_SINGLE_CELL`）**: `392` 篇（含明确核实移出的 `Elysium: Simulation-Free Unbalanced Schrödinger Bridges`，`arXiv:2611.24763v1`，并已永久写入 `data/excluded-topic-identities.json`）。
- **无病理/组织学图像的空间组学测序方法（`PURGE_IMAGE_FREE_SPATIAL`）**: `351` 篇（如仅使用表达矩阵与空间坐标的图网络/插补方法）。
- **非病理成像模态与通用算法（`PURGE_NON_PATHOLOGY_MODALITY_OR_GENERIC`）**: `342` 篇（如无病理图像输入的放射学/超声/MRI/CT 模型、Cell Painting 药物扰动筛选、光学点扩散函数与通用机器学习基准）。

| 文件 | 移出数量 |
| --- | ---: |
| `README.md` | 11 |
| `papers/2023.md` | 82 |
| `papers/2024.md` | 136 |
| `papers/2025.md` | 237 |
| `papers/2026.md` | 619 |

## 二、arXiv 漏检根因诊断与 84 篇病理 AI 补录

1. **周末公告时差漏检**：周六提交（如 `2026-12-19 01:08 UTC` 发布的 `Pivot: Pathology Vision Ontology Text Alignment`、`arXiv:2612.31811v1` 与 `LACONIC`、`arXiv:2612.31818v1`）于周一 UTC 01:00 公告时尚未同步至 Atom API。本次将定时运行由周一 `09:00 Asia/Shanghai` 调整为 **`14:00 Asia/Shanghai`**（`06:00 UTC`），并在 `scripts/search_preprints.py` 改为同时检索 `submittedDate` 与 `lastUpdatedDate`，配合 `scripts/search_arxiv_html.py` 官方网页交叉核查。
2. **arXiv 检索语法修复**：清理 `arxiv_queries()` 中引号内通配符 `*` 与未转义 `&`（如安全引用 `"H&E"`），保持每批不超过 12 个 `ti:` 词组。
3. **队列清理与全量补录**：结合 2026 全年 arXiv 检出与 `docs/updates/2026-12-21-pending.json` / `2026-12-21-additional-pending.json` 积压待审、bioRxiv/medRxiv/Europe PMC 截至 `2026-12-26` 增量，共通过严格计算病理+深度学习双重审查新增 **`84`** 篇（另去重跳过库内已有 `2` 篇；`2612.34294` 因已于非白名单期刊 *BMC Medical Informatics and Decision Making* 正式发表，按期刊门槛拒绝并登记至 `data/excluded-journal-identities.json`）。

### 代表性恢复条目

- `Pivot: Pathology Vision Ontology Text Alignment` (`arXiv:2612.31811v1`, `2026-12-19`)
- `LACONIC: Scaling Up Pathology Visual-Language Pretraining Data with Numerous Images and Limited Captions` (`arXiv:2612.31818v1`, `2026-12-19`)
- `HistoGym: Benchmarking Whole-Slide Navigation Agents Against Pathologists under an Observation Budget` (`arXiv:2612.18471v1`, `2026-12-11`)
- `FociAgent: A Vision-Language Agent that Answers Whole-Slide Requests with Pixel-Grounded Programs` (`arXiv:2612.14475v1`, `2026-12-09`)
- `Ixtli: Thumbnail-Guided Tile Selection for Efficient Whole-Slide Image Classification` (`arXiv:2612.19332v1`, `2026-12-11`)
- `Registers Are More Valuable Than You Think: Out-of-Distribution Robustness in Pathology Foundation Models` (`arXiv:2612.19635v1`, `2026-12-12`)
- `PathMambaVLM`, `RADAR-Fuse`, `CoFUSE-MIL`, `BridgeJEV`, `PathGrow`, `Blind at Gigapixel Scale`, `Trust, but Countersign`, `MIMIR`, `H&E Meets IHC`, `DinoMORPH`, `OsteoVision`。

## 三、全套防御与规范同步

- 同步更新 `config/literature-keywords.json`、`scripts/search_preprints.py`、`scripts/deep_learning_scope.py`、`scripts/search_additional_preprints.py`、`README.md`、`docs/weekly-maintenance.md`、`docs/search-method.md` 与单元测试，永久阻断纯单细胞测序与无图像空间组学回流。
