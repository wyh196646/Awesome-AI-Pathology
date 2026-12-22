# 期刊准入规则调整：扩展至中科院 2025 大类 1–2 区 + SCIE（2026-12-22）

本次更新按用户决定，将仓库全部年份正式期刊的准入标准由 **SCIE 收录 + 中科院 2025 升级版大类 1 区** 调整为 **SCIE 收录 + 中科院 2025 升级版大类 1 区或 2 区**；**大类 3 区及以下、ESCI/非 SCIE 及未核实刊物继续严格排除**，后续每周例行维护（含周一 09:00 定时任务）及专项补录均按该新标准执行。

## 1. 规则与校验器更新

- [config/journal-policy.json](../../config/journal-policy.json)：`updated` 更新为 `2026-12-22`，将 `"required_zone": 1` 调整为 `"allowed_zones": [1, 2]`，保留 `"cas_edition": 2025`、`"partition": "major"` 与 `"required_index": "SCIE"`，并沿用 `cas_2025`、`scie_2025_06` 与 `wos_2026_index_check` 三源核验。
- [scripts/journal_policy.py](../../scripts/journal_policy.py) 与 [scripts/search_preprints.py](../../scripts/search_preprints.py)：更新大类 1–2 区校验与去重排除提示。
- [tests/test_journal_policy.py](../../tests/test_journal_policy.py)：补充并更新单元测试，覆盖 Zone 1/2 放行以及 Zone 3、ESCI、非 SCIE 拒绝分支。
- 文档同步：更新 [README.md](../../README.md)、[docs/weekly-maintenance.md](../weekly-maintenance.md)、[docs/search-method.md](../search-method.md) 以及本地周一定时自动化任务提示词。

## 2. 白名单扩充（112 → 242 本）

保留全部已有 `112` 本大类 1 区 SCIE 期刊，按 `cas_row` 去重后新增 **`130`** 本同时具备中科院 2025 大类 1–2 区、`scie_2025_06` 与 `wos_2026_index_check` SCIE 证据的期刊，白名单总计增至 **`242`** 本（其中大类 1 区 `124` 本、大类 2 区 `118` 本）：

- **新增大类 1 区 SCIE（`12` 本）**：从 2026-10-08 之后例行排除记录中提取并核验的 1 区 SCIE 期刊，包括 `ACM COMPUTING SURVEYS`、`Alzheimers & Dementia`、`BIOMETRIKA`、`BRAIN`、`Cellular and Molecular Gastroenterology and Hepatology`、`DIABETOLOGIA`、`EXPERT SYSTEMS WITH APPLICATIONS`、`International Journal of Biological Sciences`、`JOURNAL OF THE AMERICAN SOCIETY OF NEPHROLOGY`、`KNOWLEDGE-BASED SYSTEMS`、`NATURE IMMUNOLOGY`、`Optica`。
- **新增大类 2 区 SCIE（`118` 本）**：
  - 由 [2026-10-08 核查记录](2026-10-08-cas-zone1.json) 转入的 `102` 本已验证大类 2 区 + SCIE 期刊（含 `Briefings in Bioinformatics`、`IEEE Journal of Biomedical and Health Informatics`、`IEEE Transactions on Biomedical Engineering`、`IEEE Transactions on Visualization and Computer Graphics`、`Computer Methods and Programs in Biomedicine`、`PLOS Computational Biology`、`Computerized Medical Imaging and Graphics`、`Artificial Intelligence in Medicine`、`Laboratory Investigation`、`Histopathology`、`The Journal of Pathology`、`Virchows Archiv`、`Scientific Data`、`International Journal of Computer Vision` 等）。
  - 额外补入 `10` 本 IEEE 大类 2 区 SCIE 信息/成像/医学信号刊：`IEEE TRANSACTIONS ON SIGNAL PROCESSING`、`IEEE Transactions on Computational Imaging`、`IEEE Transactions on Big Data`、`IEEE Transactions on Biomedical Circuits and Systems`、`IEEE Journal of Selected Topics in Signal Processing`、`IEEE SIGNAL PROCESSING MAGAZINE`、`IEEE TRANSACTIONS ON NEURAL SYSTEMS AND REHABILITATION ENGINEERING`、`IEEE Transactions on Emerging Topics in Computational Intelligence`、`IEEE Transactions on Human-Machine Systems`、`IEEE Computational Intelligence Magazine`。
  - 从 2026-10-08 之后排除记录中核验并补入的其余 `6` 本大类 2 区 SCIE 期刊：`APPLIED SOFT COMPUTING`、`BREAST CANCER RESEARCH`、`European Urology Open Science`、`INTERNATIONAL JOURNAL OF HUMAN-COMPUTER STUDIES`、`JOURNAL OF INVESTIGATIVE DERMATOLOGY`、`VETERINARY PATHOLOGY`。

## 3. 排除记录解锁与保留边界（不回填旧清单）

- **[data/excluded-journal-identities.json](../../data/excluded-journal-identities.json) 解锁**：
  - `identifiers`：`3,260` → `2,076`（解锁 **`1,184`** 条，含基线大类 2 区 `1,095` 条及 2026-10-08 之后唯一新增解锁 `89` 条）。
  - `title_sha256`：`3,194` → `2,019`（解锁 **`1,175`** 条，含基线大类 2 区 `1,124` 条及 2026-10-08 之后唯一新增解锁 `51` 条）。
- **继续保留排除的代表性期刊**：
  - **大类 3–4 区 / ESCI**：如 `Bioinformatics`（3 区）、`Scientific Reports`（3 区）、`Computational and Structural Biotechnology Journal`（3 区）、`BMC Bioinformatics`（4 区）、`Cell Genomics`（1 区 ESCI）、`Patterns`（2 区 ESCI）、`Communications Medicine`（2 区 ESCI）及 `MedComm` / `npj Imaging` 等继续保留排除。
  - **缺失 `wos_2026_index_check` SCIE 在库证明的大类 2 区期刊**：`Computers in Biology and Medicine`（2026-10-08 基线 `146` 篇）与 `Biomedicine & Pharmacotherapy`（`1` 篇）因在 2026 年 WoS SCIE 名录核验表中缺失当前在库证明，继续保留排除，待恢复当前 SCIE 证明后再行复核。
- **历史条目说明**：本次**不**直接向 `papers/*.md` 批量回填 2026-10-08 曾移除的二区旧论文（原因：该批条目早于 `2026-11-16` 全库深度学习直接相关逐条核查，且大批量回填将使 `papers/2026.md` 接近或超过 GitHub 500 KiB 渲染上限）；所有解锁期刊及对应文献将从下一次周更及后续专项补录起按深度学习准入标准陆续纳入。
