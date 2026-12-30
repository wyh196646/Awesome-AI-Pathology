# Scope and weekly maintenance

Scope and recall safeguards updated **2026-12-27**. This policy supersedes the
2026-11-16 image-free single-cell/spatial expansion and enforces strict
computational pathology boundaries across the entire collection.
The collection covers deep-learning research in computational pathology,
histopathology, cytopathology, tissue and cellular microscopy, pathology
vision-language/agent workflows, and histopathology- or tissue-image-coupled
spatial omics and cancer multimodal modeling. Each admitted paper needs
evidence of a substantive deep-learning contribution or a direct supporting
role. Pure single-cell sequencing, Cell Painting drug screens, radiology-only
models without pathology images, and image-free spatial omics are excluded.
The [Chinese search-method explanation](search-method.md) describes source roles,
keyword families, admission rules and coverage limits.

## Keyword set

The editable [keyword configuration](../config/literature-keywords.json) is the
canonical source for future searches. Search both titles and abstracts; titles
alone miss methods evaluated on tissue or cell data.

| Family | Representative keywords |
| --- | --- |
| Histology and cytology | pathology, pathologist*, histopath*, histologic, cytology, pathomics, WSI, whole slide, H&E, IHC, virtual staining, nuclei segmentation, glands, mitotic figures, blood smear, bone marrow, Pap smear, slide navigation, gaze, diagnostic copilots, pathology agents, mIF, imaging mass cytometry |
| Image-coupled spatial omics | spatial transcriptomics/proteomics/multiomics paired with histology, H&E, immunofluorescence, DAPI/nuclear morphology or tissue microscopy (Visium, Xenium, CosMx, Stereo-seq, CODEX, MIBI, t-CyCIF) |
| Cancer multimodal pathology | pathogenomics, histogenomics, pathology-genomics, radiology-pathology, multimodal survival and molecular biomarker prediction combining pathology WSIs with omics/radiology |

Method terms include machine/deep learning, foundation models, graph models,
contrastive/self-supervised learning, diffusion, flows, optimal transport,
Bayesian inference, clustering, integration, annotation, imputation, benchmarks,
atlases and software. Platform acronyms, generic `cell`, `spatial`, `pathology`,
`WSI` and `missing modality` are retrieval clues, not automatic inclusion rules.
Method words rank candidates for review; their absence must never be a hard
exclusion gate. Search disease, specimen, platform and benchmark aliases as well,
including CAMELYON, PanNuke, MoNuSeg, CoNSeP, BRACS and NCT-CRC-HE. Bare pathology
terms intentionally retrieve radiology and other false positives; resolve those
from actual inputs and contributions rather than removing the broad search term.

Admit research that proposes or substantively studies neural/deep-learning models,
along with datasets, benchmarks and reviews that directly support or evaluate such
research. Record a specific architecture, learning method or supporting task and its
primary abstract/full-text source. Inspect methods when abstracts are ambiguous.
For atlases and disease analyses, evaluate whether deep learning is a substantive
research contribution. Routine neural preprocessing alone needs further evidence.
Exclude pure statistical, Bayesian, kernel and traditional-machine-learning methods,
descriptive atlases and wet-lab studies that lack a direct deep-learning research or
supporting role. Apply this rule to every publication year and source. Cancer multimodal
omics includes deep-learning genomics-guided imaging and survival modeling. Unrelated radiology-only, drug/protein-sequence-only, pure single-cell sequencing,
Cell Painting perturbation screens, and image-free spatial-omics studies are
outside the computational pathology scope. Plant-only, speech-only, and unrelated microbial studies are
outside the biomedical tissue scope, although general methods can use them as
additional benchmarks. New backfill entries start in 2023; revisions of older
papers already in the collection can still be checked and updated. The targeted
[TPAMI backfill](updates/2026-10-08-tpami.md) additionally recovers three older
relevant works; the recurring search still starts in 2023.

## Deep-learning admission evidence

Maintain `data/deep-learning-evidence/*.json` with each active paper. Record its
exact title, normalized title hash, publication URLs, `research` or
`supporting_resource` relation, a concrete `scope_rationale`, review basis and
primary `source_url`. A shared conference/journal title may use one evidence
record listing both verified publication identities. Match the actual neural
component or direct supporting role. Broad AI wording alone needs contextual
review. Frozen encoders, model calibration and human–AI evaluation can qualify.

The collectors retain broad pathology-image retrieval and add `method_scope_exclusion`
when a candidate matches `data/excluded-method-identities.json`, and
`topic_scope_exclusion` when a candidate matches `data/excluded-topic-identities.json`
(for previously removed image-free single-cell/spatial or non-pathology items such as
`arXiv:2611.24763`). Consult the recorded
removal or pending decision and original entry in the
[whole-collection scope audit](updates/2026-11-16-deep-learning-scope.md).
Readmission requires new source evidence and a corresponding registry/evidence
update. Preserve the audit record and auxiliary links. A method flag requires
review and does not discard a retrieved candidate.

Run `python scripts/deep_learning_scope.py` alongside the journal-policy,
index-refresh and unit-test checks before each publication. It validates evidence
coverage and publication identity, and detects reintroduced removed/pending
identities. Semantic admission still depends on scientific review of the sources.

Keep confirmed withdrawals in `data/withdrawn-preprints.json` with the original
notice and archived entry. Both collectors flag matching identities across titles
and versions, and publication validation rejects their return to the active list.
Retain flagged candidates for status review. Readmission requires an explicit
primary-source restoration and a documented update of the active registry keys,
while preserving the historical withdrawal evidence.

## Additional preprint platforms

Keep the arXiv, bioRxiv and medRxiv collectors and run
`scripts/search_additional_preprints.py` for indexed preprints from other servers.
Its historical bootstrap is 2023-01-01, independent of the original three-source
rolling window. Search 2023, 2024, 2025 and 2026 separately with `--date-field first`.
Weekly discovery uses `--date-field updated` through the previous complete UTC day.
Keep the reviewed-success checkpoint independent from the discovery frontier.
A complete retrieval with a durable candidate packet/pending queue can supply
`last_retrieval_until` for the next updated-date search, with 14-day overlap.
Incomplete review or publication leaves `last_successful_until` unchanged.
Failed retrieval cannot advance the discovery frontier. Preserve all historical
pending records when requesting a newer incremental interval.

Default cache directories and candidate packets are unique to each attempt, so
yearly searches and rescans retain separate outputs. An explicit `--cache-dir`
reuses responses for recovery. Use `--refresh-cache` for a fresh rescan with that
directory. Invalid index JSON/count/result payloads are discarded and refetched.

Search official domains for Research Square, SSRN, Preprints.org, Authorea,
TechRxiv, OSF and ScienceOpen in addition to the Europe PMC index. Use the
configured keyword families and yearly searches. Record actual queries and
unavailable sources. Europe PMC does not index every paper on these servers.
PubMed and PMC provide further source/version leads. Retrieve original article
pages before final admission and distinguish papers from datasets and projects.

For Research Square, use `--check-research-square DOI...` to inspect original
version dates and linked formal DOIs. A submission-journal field does not prove
publication. Acceptance flags without a resolved formal identity stay pending.
For every platform, reconcile Crossref, authors, title variants, original dates,
withdrawal information and formal publications before merging identities or
adding a new preprint. Apply the existing journal policy to formal counterparts.
Resolve linked Europe PMC formal DOIs and PMID/source references. Linked DOI
identities participate in exclusion checks and existing-entry matching. Index
links can be inferred from title/first-author agreement and require primary
identity confirmation before admission or automatic merging.
Keep Pivot (`arXiv:2612.31811`), PathCowork (`arXiv:2610.39441`), Fuji, and SSRN BRIGHT as source-coverage sentinels and preserve all unresolved
candidates. Dated maintenance announcements belong only in `docs/updates/`.

## Targeted journal backfills

For a requested journal, retrieve the complete yearly metadata and abstracts
before filtering by the keyword families. Generic method titles may conceal
histology, cell-image or single-cell/spatial-omics evaluations. Follow up
ambiguous abstracts with the publisher paper or an author-hosted manuscript
and check the actual datasets. Record unverified candidates separately.
Assign formal journal papers to their earliest verified official publication year (the
Online-First / Early Access / Epub year when published online prior to the assigned
volume/issue cover date; never use a future volume/issue cover date to advance an
already-published paper into the next year). Do not infer the year from a bare DOI
string alone without checking actual online publication dates. For continuous-issue
journals (such as Oxford University Press titles where the issue-opening date precedes
article acceptance), use the article's actual verified online publication date.

## Journal eligibility

Every formal journal entry, including older years, must be **SCIE indexed** and
**zone 1 or 2 in the major category of the CAS 2025 upgraded edition** (zones 3–4
and non-SCIE/ESCI journals are excluded). CAS stopped publishing editions from 2026,
so 2025 is the latest available edition. The
[2026-12-22 zone 1–2 policy update](updates/2026-12-22-cas-zone1-2-policy.md) and the
historical [2026-10-08 cleanup](updates/2026-10-08-cas-zone1.md) record the
institutional sources, title matching and exclusions. JCR Q1/Q2, CAS minor-category
zones, the Top label and the separate 2026 Xinrui table do not satisfy this rule.

Use [config/journal-policy.json](../config/journal-policy.json) as the journal
allowlist. A new journal requires verified title/ISSN, CAS major-zones 1–2 evidence
and SCIE membership before adding it to that file or to the bibliography.
Zones 3–4, non-SCIE/ESCI, unranked and unverifiable journals remain excluded. Conferences,
workshops, unpublished preprints and existing technical reports retain their
separate topical screening rules. Book-series chapters are not eligible as
journal publications.

Do not reintroduce an excluded formal journal paper under a preprint heading.
The collector flags matching identities from
[data/excluded-journal-identities.json](../data/excluded-journal-identities.json).
Resolve these flags before inclusion, including revised titles and cross-postings.
If a candidate has a formal journal version, check its journal eligibility even
when its title or preprint ID is absent from that file. A verified subsequent
conference publication can qualify independently under the conference policy.
When such a version is added, retain its identity links and document the decision.

## Yearly conference and journal search

### 按综述和研究方向组织补查

按[研究方向表](search-method.md#先读综述再按研究方向补查)取用代表性综述、方法表、
数据集和引用。对每个方向分别查正式论文及新预印本。用会议论文集、期刊和最新科研
记录独立检验综述的覆盖盲区。沿用逐篇深度学习证据、出版去重和分区准入规则。
记录查询实际边界、待核条目和发现的漏项。周更可以按多个主题追踪同一篇工作，
正式索引只保留一条主记录。



Search each publication year separately, starting with 2023. Use primary
publisher records, official proceedings/programs, PubMed and Crossref. Recheck
previous exclusions under the expanded scope. Include titles without pathology
terms when their abstracts or experiments demonstrate a qualifying contribution.

In addition to the venues in the README, search Nature Computational Science,
Genome Biology, Genome Medicine, Nature Genetics, Nature Biotechnology, Nature
Methods, Nature Communications, Cell Systems, Science Advances and other journals
in the verified allowlist. Apply the journal eligibility rule before inclusion.
Search ICLR, ICML, NeurIPS, CVPR, ICCV, ECCV, AAAI, IJCAI, MICCAI, MIDL and
relevant ISMB proceedings without an image-input prerequisite.

Assign formal journal papers using the earliest verified official journal publication
year (Online-First / Early Access / Epub year over delayed print volume/issue cover
year, avoiding continuous-issue opening dates that precede acceptance), and assign
conference papers using the official conference edition year. Cross-check
online-first, acceptance, and issue dates across primary/bibliographic sources and
retain their evidence. Do not label submitted papers as accepted or invent
unavailable future proceedings.

## Weekly preprint workflow

The local scheduled task runs **Mondays at 14:00 Asia/Shanghai** (06:00 UTC) so
weekend arXiv announcements are indexed in the Atom API before collection, and returns to
the maintenance chat. It searches **arXiv, bioRxiv and medRxiv**. It is configured
in the desktop app; this repository documents its workflow, not its scheduler.
For local scheduled work, the computer must be on, the desktop app running and
this checkout available. See the [official scheduling documentation](https://learn.chatgpt.com/docs/automations?surface=app).

1. Fetch the latest repository state and inspect local changes. Preserve user
   edits. Use a separate checkout/branch if the active checkout is dirty.
   Recover pending identity/publication checks and the persisted recall-review
   queue before declaring historical backfill complete. A successful API run is
   evidence of query execution, not evidence that all relevant papers were found.
2. Run `python scripts/search_preprints.py --until YYYY-MM-DD`, with the previous
   UTC day as the end date. Python 3.10+ and the standard library suffice.
   The initial window begins 2026-09-21. Later runs begin 14 days before each
   source's last successful checkpoint, so interruptions and indexing delays can
   be recovered. Longer outages extend the window from the saved checkpoint.
3. Read `.cache/preprint-candidates.json`. The collector uses the
   [arXiv Atom API](https://info.arxiv.org/help/api/user-manual.html), ordered by
   last update to catch revised older papers, and the
   [bioRxiv/medRxiv date-interval API](https://api.biorxiv.org/), paginating every
   result in the requested interval. It records errors and exits with a nonzero
   status if any source failed. It never edits papers or advances checkpoints.
   A changed Rxiv pagination total makes interval completeness unknown. Refresh
   the affected interval and preserve partial candidates; do not mark that source
   complete or advance its successful checkpoint merely because a final page exists.
   The packet retains candidates from validated pages even when a later request
   fails. A total-change marker makes the next attempt bypass all cached pages
   for that source/interval/category. Use `--refresh-cache` when deliberately
   revisiting an old explicit cache, including retries without a detected mismatch.
   The arXiv queries are split into short batches. Audit the success and final
   page of every batch; failure of one batch does not mean zero matching papers.
   If the API is unavailable, use fresh official arXiv search pages and official
   abstract/version pages as a separate, explicitly logged fallback. Record each
   query, date filter, page, advertised total and its actual limitations. Search
   engine snapshots alone do not prove a complete recent interval. In particular,
   original-announcement searches do not recover all older revised papers.
   The standard-library helper `scripts/search_arxiv_html.py --since YYYY-MM-01
   --until YYYY-MM-DD --output .cache/arxiv-html.json` reproduces a supplementary
   six-term HTML search defaulting to `--date-type submitted_date` (because arXiv's
   advanced-search `announced_date_first` filter intermittently returns empty results).
   Its `complete` flag describes only the requested query pages. It preserves partial
   records on failure and requires independent first-posted verification for revisions.
   Use `--terms` for explicit additional queries; the helper's defaults are not the
   full configured keyword set.

7. **Formal allowlist journal incremental sweep (`scripts/search_journals.py`)**:
   Every weekly run also executes `py scripts/search_journals.py --since <since>
   --until <previous_utc_day> --output <path>` to capture online-first and newly
   indexed formal publications across all SCIE + CAS 2025 Major Zone 1/2 allowlist
   journals (`config/journal-policy.json`). The collector combines batched Europe PMC
   non-preprint queries (`NOT SRC:PPR`) across all allowlist ISSNs with Crossref
   ISSN queries across core computational pathology, medical imaging, and AI journals
   (`--crossref-scope core`, or `all` for full sweeps). Because Crossref omits abstracts
   for some publishers, title-matched hits flagged with `abstract_missing: true` MUST
   have their abstracts and methods verified from PubMed, Europe PMC, arXiv, or the
   official publisher page before admission. Matched preprints are promoted to their
   earliest verified Online-First / Early Access / Epub year while preserving links,
   badges, and repositories. Advance `additional_sources.formal_journals` checkpoints in
   `data/weekly-update-state.json` only after full retrieval and review complete.
   Re-screen complete Rxiv interval responses with the expanded keywords. For
   historical pathology backfill, run each year separately with
   `--category pathology --sources biorxiv medrxiv --since YYYY-01-01 --until YYYY-12-31`
   (use the actual cutoff in the current year) and an independent `--cache-dir`.
   Subject classification supplements keywords and never grants admission by itself.
4. Review each candidate's title and abstract. Verify ambiguous papers using
   their primary abstract/full text. Record exclusions and duplicates. Resolve
   DOI, arXiv ID, title variants, cross-postings and formal publication links.
   A preprint revision updates its existing record instead of adding a paper.
   For bioRxiv/medRxiv revisions, verify the first-posted date from the DOI's
   version history; the collector's `posted`/`year` is the version date returned
   in the requested window and is provisional. Keep new preprints explicitly
   under their server headings. Exclude candidates with an ineligible formal
   journal version and resolve every `journal_policy_exclusion` flag. Promote
   verified formal versions only to an eligible journal or a verified conference
   and publication year while preserving code/data/site links.
   Retain the previous server URL as a `[[preprint](URL)]` badge on a promoted
   entry. The collector compares these identity links as well as the main paper
   link, so a conference title change does not turn a revision into a new paper.
5. Edit `papers/YYYY.md` in the established one-paper-per-line format. Create a
   new annual file when needed. Run `python scripts/journal_policy.py` and
   `python scripts/refresh_index.py`; the latter validates journal eligibility
   before changing the index. Check unique identities, correct venue/year,
   preserved original entries/links and
   README counts/anchors. Do not claim exhaustive coverage from keyword matches.
   Keep each rendered file below 500 KiB. If an annual list outgrows that limit,
   split it into linked venue/topic lists and adapt both scripts to read/count
   all companion lists before publishing the change. Run
   `python -m unittest discover -s tests` before publication.
6. Save a dated audit in `docs/updates/`: intervals, source status, exact query
   links, retrieval/candidate counts, inclusion/exclusion decisions and verified
   additions/promotions/corrections. Do not commit large unfiltered API caches.
   Keep the README homepage as a collection introduction and navigation index.
   Never insert weekly-update announcements, dated change summaries or chains of
   historical update links there. Keep those records in `docs/updates/` and the
   Chinese chat report. Preserve a generic maintenance-policy link if useful.
   Distinguish automatic full-abstract triage, item-level abstract review,
   publication verification and unresolved candidates in the audit. Never count
   an unreviewed candidate as excluded, admitted or a completed source review.
   Check the known sentinels `arXiv:2612.31811` (Pivot) and `arXiv:2610.39441` (PathCowork) against both query construction (`submittedDate` + `lastUpdatedDate`) and `search_arxiv_html.py` cross-checking, alongside
   candidate filtering; investigate any future user-reported omission similarly.
7. Publish a focused commit and push to the owned GitHub repository. Follow the
   existing branch/PR review-and-merge workflow, attach any created PR to the
   chat and merge after applicable checks. Do not force-push user branches.
   Publish checkpoint changes with the reviewed update. Advance a source's
   `last_successful_until` in `data/weekly-update-state.json` only after its whole
   interval has been retrieved and reviewed and the update is published. Failed
   or incompletely screened sources retain their previous checkpoint. If Git
   publication fails, retain candidates and restore the previous checkpoint in
   the active checkout. Retry publication before scanning a newer window.
8. Give one Chinese weekly summary: added/promoted/corrected counts, highlights,
   covered dates, source failures and GitHub update links. A completed search
   with zero new papers should say so explicitly.

Future maintenance can use another installed Python runtime if `python` is not
available on the machine. Credentials are supplied by the existing Git setup;
never save tokens in this repository.
