# 全库发表年份多源重核与重统计审计（2026-12-24）

针对用户指出的 `Pathway-Aware Multimodal Transformer (PAMT)`（`https://doi.org/10.1109/tpami.2025.3611531`）跨年归类偏差，本次对全库 **`5,251` 条**活跃记录执行多源发表日期交叉核验（覆盖本地 PubMed/Crossref 缓存与实时 OpenAlex、Europe PMC、PubMed XML、Crossref），并将正式期刊归年规则统一修订为**首次正式发表年份（Online-First / Early Access / Epub 年份优先于滞后印刷卷期封面年）**，共迁校 **`311` 篇**正式期刊论文，全库总条目数严格保持 **`5,251`** 不变。

## 1. 问题定位与典型样例核验

- **PAMT 核验结果**：`10.1109/tpami.2025.3611531` 于 **`2025-09-18`** 在 IEEE Xplore 正式 Early Access 在线发表（Crossref `created`、OpenAlex `publication_date` 与 PubMed `entrez`/`pubmed` 均记录为 `2025-09-18`，MEDLINE 标引为 `2025-12-03`），此后才配发至 `Vol. 48, Issue 1 (2026 Jan)`。按旧规则以印刷卷期封面年归入 [papers/2026.md](../../papers/2026.md)，现已迁回 [papers/2025.md](../../papers/2025.md)。
- **`papers/2027.md` 清零并退役**：原 `2027` 年目录下 `4` 篇期刊论文实际均已于 `2026-10` 至 `2026-11` 正式在线发表（`Medical Image Analysis` 3 篇 `ep_epub` 分别为 `2026-10-06`、`2026-10-10`、`2026-11-09`；`IEEE TPAMI` `10.1109/TPAMI.2026.3743436` IEEE Early Access 为 `2026-10-13`，仅印刷卷期为 `2027 Jan`），现已全部迁回 [papers/2026.md](../../papers/2026.md)，并移除空的 `papers/2027.md` 与 `data/deep-learning-evidence/2027.json`。

## 2. 新版归年标准与边界防护

本次已同步更新 [docs/weekly-maintenance.md](../weekly-maintenance.md)、[docs/search-method.md](../search-method.md) 与每周定时维护任务配置：

1. **首次正式在线发表年优先**：期刊论文以经过交叉印证的首次正式发表日期（`Crossref published-online`、`Europe PMC electronicPublicationDate`、`PubMed ArticleDate[Electronic]`，或 IEEE/Elsevier 核实的 Early Access / 在线发表年）为准，不再因后续滞后配发的印刷卷期封面年而推迟归年。
2. **禁止仅凭 DOI 字符串年份定年**：例如 `10.1038/s41467-025-67965-1`（首次在线发表 `2026-01-09`）、`10.1001/jamaoncol.2025.6430`（`2026-02-12`）、`10.1007/s11263-025-02587-0`（`2026-01-07`）等系 `2025` 年录用赋号、实际于 `2026` 年首次发表，核验后全部保留在 [papers/2026.md](../../papers/2026.md)。
3. **Oxford University Press 连续出版卷期起始日防护**：`Briefings in Bioinformatics` 等采用连续卷期的 OUP 期刊会将卷期开卷日（如 `2024-11-22`）写入 `published-print`/`PubDate`，早于多篇文章的录用时间（`2024-12` 至 `2025-02`）。本次识别并修正 `7` 篇前移修复（`5` 篇 `2024 → 2025`，`2` 篇 `2023 → 2024`），并保留 `10.1093/bib/bbae719` 在 `2025` 年。
4. **预印本日期外泄防护**：绝不单独依据 OpenAlex `publication_date` 或 Europe PMC `firstPublicationDate` 迁移条目；例如 `10.1038/s41698-026-01581-0`（`ep_first=2025-11-18`，实为预印本时间，Crossref 在线 `2026-09-10`）与 `10.1053/j.gastro.2026.05.023`（OpenAlex `2025-03-27`，实于 `2026-06-10` 正式发表）均保留在 [papers/2026.md](../../papers/2026.md)。

## 3. 全库各类别核查结果

| 文献类别 | 活跃条目数 | 本次迁校 | 核查说明 |
| --- | ---: | ---: | --- |
| 正式期刊（`journal`） | `2,043` | **`311`** | 多源核对 `Online-First / Early Access / Epub` 与印刷卷期年份 |
| 学术会议（`conference`） | `1,189` | `0` | 全部条目的会议名称年份、官方 URL 年份与归档年份一致 |
| 核心与扩展预印本（`preprint`） | `2,018` | `0` | `arXiv:2602.22216`/`2601.11540` 核实首次提交为 `2025-11/12`；`10.64898/2025.12.31.25343151` 首次公开为 `2026-01-02`；其余扩展平台 `0` 偏差 |
| 技术报告（`technical_report`） | `1` | `0` | 年份无误 |
| **全库合计** | **`5,251`** | **`311`** | **无重复条目，总规模精确守恒** |

## 4. 重统计前后逐年数量对比

| 年份 | 调整前 | 调整后 | 净变化 | 所在位置 |
| --- | ---: | ---: | ---: | --- |
| `2027` | `4` | `0` | `-4` | （已移除空文件） |
| `2026` | `2,431` | `2,335` | `-96` | [papers/2026.md](../../papers/2026.md) |
| `2025` | `1,228` | `1,250` | `+22` | [papers/2025.md](../../papers/2025.md) |
| `2024` | `886` | `903` | `+17` | [papers/2024.md](../../papers/2024.md) |
| `2023` | `580` | `600` | `+20` | [papers/2023.md](../../papers/2023.md) |
| `2022` | `44` | `78` | `+34` | [README.md](../../README.md) |
| `2021` | `36` | `37` | `+1` | [README.md](../../README.md) |
| `2020` | `19` | `23` | `+4` | [README.md](../../README.md) |
| `2019` | `15` | `17` | `+2` | [README.md](../../README.md) |
| `2018` | `5` | `5` | `+0` | [README.md](../../README.md) |
| `2017` | `3` | `2` | `-1` | [README.md](../../README.md) |
| `2016` | `0` | `1` | `+1` | [README.md](../../README.md) |
| **合计** | **`5,251`** | **`5,251`** | **`0`** | — |

## 5. 年份迁移矩阵与主要期刊分布

### 按迁移方向统计
| 原归档年 | 修正后年份 | 篇数 | 说明 |
| --- | --- | ---: | --- |
| `2027` | `2026` | `4` | 2026 年 10–11 月正式在线发表，印刷卷期为 2027 年初 |
| `2026` | `2025` | `100` | 含 PAMT 等 2025 年 Online-First / Early Access 论文 |
| `2025` | `2024` | `83` | 2024 年 Online-First / Early Access 论文（2025 年配发印刷卷期） |
| `2024` | `2025` | `5` | OUP 连续卷期起始日偏差前移修正 |
| `2024` | `2023` | `60` | 2023 年 Online-First / Early Access 论文 |
| `2024` | `2022` | `3` | IEEE Early Access 为 2022 年底，印刷卷期至 2024 年 |
| `2023` | `2024` | `2` | OUP 连续卷期起始日偏差前移修正 |
| `2023` | `2022` | `38` | 2022 年 Online-First / Early Access 论文 |
| `2022` | `2021` | `6` | 早期在线/Early Access 发表早于印刷卷期年 |
| `2022` | `2020` | `1` | 早期在线/Early Access 发表早于印刷卷期年 |
| `2021` | `2020` | `4` | 早期在线/Early Access 发表早于印刷卷期年 |
| `2021` | `2019` | `1` | 早期在线/Early Access 发表早于印刷卷期年 |
| `2020` | `2019` | `2` | 早期在线/Early Access 发表早于印刷卷期年 |
| `2019` | `2020` | `1` | `10.1038/s41591-019-0715-9` 首次发表于 `2020-01-06` |
| `2017` | `2016` | `1` | `10.1016/j.media.2016.08.008`（GlaS）在线发表于 `2016-09-03` |

### 主要涉及期刊（前 15）
| 期刊 | 迁校篇数 |
| --- | ---: |
| Medical Image Analysis | `51` |
| IEEE Transactions on Medical Imaging | `44` |
| IEEE Journal of Biomedical and Health Informatics | `30` |
| Modern Pathology | `20` |
| Briefings in Bioinformatics | `11` |
| Computer Methods and Programs in Biomedicine | `11` |
| Pattern Recognition | `11` |
| IEEE Transactions on Pattern Analysis and Machine Intelligence | `10` |
| Histopathology | `8` |
| Advanced Science | `8` |
| Nature Biomedical Engineering | `7` |
| Nature Methods | `6` |
| IEEE Transactions on Circuits and Systems for Video Technology | `6` |
| Laboratory Investigation | `6` |
| The Journal of Pathology | `5` |

完整 `311` 篇迁校清单及多源日期依据见 [2026-12-24-publication-year-reaudit.json](2026-12-24-publication-year-reaudit.json)。

## 6. 证据同步与本地校验

- 已同步迁移 `data/deep-learning-evidence/{2017..2026}.json` 并新增 [2016.json](../../data/deep-learning-evidence/2016.json)、移除空文件 `2027.json`。
- `py scripts/journal_policy.py`、`py scripts/deep_learning_scope.py`、`py scripts/refresh_index.py` 与 `py -m unittest discover -s tests` 全部校验通过。
