"""Collect peer-reviewed journal candidates from verified CAS Zone 1-2 + SCIE journals.

Queries Europe PMC (non-preprint journal articles across all allowlist ISSNs) and
Crossref (core computational pathology, medical imaging, and flagship journals by
default) to detect newly published papers and formal publications of tracked
preprints. Python 3.10+, standard library only. Never edits the bibliography or
advances checkpoints.
"""
import argparse
import datetime as dt
import hashlib
import html
import json
import re
import sys
import urllib.parse
import uuid
from pathlib import Path

import journal_policy as jp
import search_additional_preprints as sap
import search_preprints as sp

ROOT = Path(__file__).resolve().parents[1]
EPMC_ENDPOINT = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
CROSSREF_ENDPOINT = "https://api.crossref.org/works"
CROSSREF_MAILTO = "awesome-ai-pathology@users.noreply.github.com"

EPMC_CORE_PATHOLOGY_TERMS = (
    'TITLE_ABS:pathology OR TITLE_ABS:histopath* OR TITLE_ABS:histolog* '
    'OR TITLE_ABS:"whole slide" OR TITLE_ABS:"whole-slide" OR TITLE_ABS:wsi '
    'OR TITLE_ABS:cytolog* OR TITLE_ABS:pathomic* OR TITLE_ABS:"H&E" '
    'OR TITLE_ABS:immunohistochem* OR TITLE_ABS:"virtual staining" '
    'OR TITLE_ABS:"spatial transcriptomics" OR TITLE_ABS:"spatial proteomics" '
    'OR TITLE_ABS:"nuclei segmentation" OR TITLE_ABS:"cell segmentation" '
    'OR TITLE_ABS:gleason OR TITLE_ABS:"blood smear" OR TITLE_ABS:"bone marrow"'
)

CORE_CROSSREF_VENUES = {
    "ACM COMPUTING SURVEYS",
    "ARTIFICIAL INTELLIGENCE IN MEDICINE",
    "COMPUTER METHODS AND PROGRAMS IN BIOMEDICINE",
    "COMPUTERIZED MEDICAL IMAGING AND GRAPHICS",
    "HISTOPATHOLOGY",
    "IEEE JOURNAL OF BIOMEDICAL AND HEALTH INFORMATICS",
    "IEEE TRANSACTIONS ON BIOMEDICAL ENGINEERING",
    "IEEE TRANSACTIONS ON CIRCUITS AND SYSTEMS FOR VIDEO TECHNOLOGY",
    "IEEE TRANSACTIONS ON FUZZY SYSTEMS",
    "IEEE TRANSACTIONS ON IMAGE PROCESSING",
    "IEEE TRANSACTIONS ON KNOWLEDGE AND DATA ENGINEERING",
    "IEEE TRANSACTIONS ON MEDICAL IMAGING",
    "IEEE TRANSACTIONS ON MULTIMEDIA",
    "IEEE TRANSACTIONS ON PATTERN ANALYSIS AND MACHINE INTELLIGENCE",
    "IEEE TRANSACTIONS ON SYSTEMS, MAN, AND CYBERNETICS: SYSTEMS",
    "INTERNATIONAL JOURNAL OF COMPUTER VISION",
    "JOURNAL OF BIOMEDICAL INFORMATICS",
    "LABORATORY INVESTIGATION",
    "LANCET DIGITAL HEALTH",
    "MEDICAL IMAGE ANALYSIS",
    "MODERN PATHOLOGY",
    "NATURE",
    "NATURE BIOMEDICAL ENGINEERING",
    "NATURE CANCER",
    "NATURE COMMUNICATIONS",
    "NATURE COMPUTATIONAL SCIENCE",
    "NATURE MEDICINE",
    "NATURE METHODS",
    "NPJ DIGITAL MEDICINE",
    "NPJ PRECISION ONCOLOGY",
    "PATTERN RECOGNITION",
    "THE AMERICAN JOURNAL OF PATHOLOGY",
    "THE JOURNAL OF PATHOLOGY",
    "THE LANCET DIGITAL HEALTH",
    "VIRCHOWS ARCHIV",
}


def normalize_issn(value):
    cleaned = re.sub(r"[^0-9Xx]", "", (value or "").upper())
    if len(cleaned) == 8:
        return cleaned[:4] + "-" + cleaned[4:]
    return ""


def existing_display_headings(root=ROOT):
    headings = {}
    for path in sorted((root / "papers").glob("*.md")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("## "):
                name = line[3:].strip()
                headings.setdefault(jp.venue_key(name), name)
    return headings


def build_allowlist_index(policy, root=ROOT):
    """Map normalized ISSNs and venue keys to eligible CAS Zone 1-2 + SCIE metadata."""
    display_map = existing_display_headings(root)
    issn_map = {}
    journals = []
    for item in policy.get("journals", []):
        candidates = [item["title"], *item.get("aliases", [])]
        display = next((display_map[jp.venue_key(n)] for n in candidates if jp.venue_key(n) in display_map), None)
        if not display:
            display = item["aliases"][0] if item.get("aliases") else item["title"]
        if jp.venue_type(display, policy) != "journal":
            continue
        issns = []
        for raw_issn in (item.get("issn"), item.get("eissn")):
            norm = normalize_issn(raw_issn)
            if norm and norm not in issns:
                issns.append(norm)
        info = {
            "venue": display,
            "policy_title": item["title"],
            "cas_major_zone": item["cas_major_zone"],
            "wos_index": item.get("wos_index", ""),
            "issns": issns,
            "names": {n.upper() for n in candidates},
        }
        journals.append(info)
        for norm in issns:
            issn_map.setdefault(norm, info)
    return issn_map, journals


def match_allowlist_journal(issns, issn_map):
    for raw in issns or []:
        norm = normalize_issn(raw)
        if norm in issn_map:
            return issn_map[norm]
    return None


def epmc_journal_queries(issns, since, until, date_field, batch_size=40):
    field = {"first": "FIRST_PDATE", "updated": "UPDATE_DATE"}[date_field]
    unique_issns = sorted({normalize_issn(x) for x in issns if normalize_issn(x)})
    for batch, start in enumerate(range(0, len(unique_issns), batch_size)):
        chunk = unique_issns[start:start + batch_size]
        issn_clause = " OR ".join(f'ISSN:"{issn}"' for issn in chunk)
        query = (
            f"NOT SRC:PPR AND ({issn_clause}) AND {field}:[{since} TO {until}] "
            f"AND ({EPMC_CORE_PATHOLOGY_TERMS})"
        )
        yield batch, query


def parse_epmc_journal_record(row, url, issn_map):
    j_info = (row.get("journalInfo") or {}).get("journal") or {}
    row_issns = [j_info.get("issn"), j_info.get("essn")]
    for entry in (row.get("journalInfo") or {}).get("journalIssue", []) if isinstance((row.get("journalInfo") or {}).get("journalIssue"), list) else []:
        row_issns.append(entry.get("issn"))
    matched = match_allowlist_journal(row_issns, issn_map)
    if not matched:
        return None
    doi = (row.get("doi") or "").strip().lower()
    pmid = (row.get("pmid") or "").strip()
    pmcid = (row.get("pmcid") or "").strip()
    types = [v.lower() for v in (row.get("pubTypeList") or {}).get("pubType", [])]
    title = html.unescape(row.get("title") or "").strip().rstrip(".")
    abstract = " ".join(" ".join(sap.AbstractText(row.get("abstractText") or "").parts).split())
    pub_date = row.get("firstPublicationDate") or ""
    year = int(pub_date[:4]) if len(pub_date) >= 4 and pub_date[:4].isdigit() else int(row.get("pubYear") or 0) or None
    paper_url = (
        f"https://doi.org/{doi}" if doi
        else (f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid
              else f"https://europepmc.org/article/{row.get('source', 'MED')}/{row.get('id', '')}")
    )
    return {
        "source": "europepmc_journal",
        "sources": ["europepmc"],
        "id": doi or f"{row.get('source', 'MED')}:{row.get('id', '')}",
        "doi": doi,
        "pmid": pmid or None,
        "pmcid": pmcid or None,
        "allowlist_venue": matched["venue"],
        "cas_major_zone": matched["cas_major_zone"],
        "journal_raw": j_info.get("title") or "",
        "title": title,
        "abstract": abstract,
        "authors": row.get("authorString", ""),
        "published_date": pub_date or None,
        "year": year,
        "publication_types": types,
        "withdrawn_or_removed": (
            any("retract" in t or "withdraw" in t for t in types)
            or title.lower().startswith(("retracted:", "withdrawn:", "retraction:"))
        ),
        "paper_url": paper_url,
        "retrieval_urls": [url],
    }


def extract_crossref_date(date_obj):
    if not isinstance(date_obj, dict):
        return None
    parts = (date_obj.get("date-parts") or [[]])[0]
    if not parts:
        return None
    if len(parts) >= 3:
        return f"{int(parts[0]):04d}-{int(parts[1]):02d}-{int(parts[2]):02d}"
    if len(parts) == 2:
        return f"{int(parts[0]):04d}-{int(parts[1]):02d}"
    return f"{int(parts[0]):04d}"


def parse_crossref_record(item, url, issn_map):
    matched = match_allowlist_journal(item.get("ISSN", []), issn_map)
    if not matched:
        return None
    doi = (item.get("DOI") or "").strip().lower()
    if not doi:
        return None
    titles = item.get("title") or []
    title = " ".join(html.unescape(titles[0]).split()) if titles else ""
    if not title:
        return None
    abstract = " ".join(" ".join(sap.AbstractText(item.get("abstract") or "").parts).split())
    pub_online = extract_crossref_date(item.get("published-online"))
    pub_any = extract_crossref_date(item.get("published"))
    created = extract_crossref_date(item.get("created"))
    best_date = pub_online or pub_any or created
    year = int(best_date[:4]) if best_date and best_date[:4].isdigit() else None
    authors = ", ".join(
        " ".join(x for x in (a.get("given", ""), a.get("family", "")) if x)
        for a in (item.get("author") or [])
    )
    container = (item.get("container-title") or [""])[0]
    return {
        "source": "crossref_journal",
        "sources": ["crossref"],
        "id": doi,
        "doi": doi,
        "pmid": None,
        "pmcid": None,
        "allowlist_venue": matched["venue"],
        "cas_major_zone": matched["cas_major_zone"],
        "journal_raw": container,
        "title": title,
        "abstract": abstract,
        "authors": authors,
        "published_date": best_date,
        "published_online": pub_online,
        "created_date": created,
        "year": year,
        "publication_types": [item.get("type", "journal-article")],
        "withdrawn_or_removed": title.lower().startswith(("retracted:", "withdrawn:", "retraction:")),
        "paper_url": f"https://doi.org/{doi}",
        "retrieval_urls": [url],
    }


def validate_crossref_page(raw):
    data = json.loads(raw)
    if not isinstance(data, dict) or data.get("status") != "ok":
        raise ValueError("Crossref response status is not ok")
    msg = data.get("message")
    if not isinstance(msg, dict) or "total-results" not in msg or not isinstance(msg.get("items"), list):
        raise ValueError("Crossref response lacks total-results/items")
    return data


def collect_europepmc(issn_map, since, until, date_field, cache, log, records, max_pages=200, refresh_cache=False):
    for batch, query in epmc_journal_queries(issn_map.keys(), since, until, date_field):
        cursor = "*"
        retrieved = 0
        for page in range(max_pages):
            params = {
                "query": query,
                "format": "json",
                "resultType": "core",
                "pageSize": 1000,
                "cursorMark": cursor,
            }
            url = EPMC_ENDPOINT + "?" + urllib.parse.urlencode(params)
            data = sap.validate_index_page(
                sp.request(url, cache, "europepmc", validator=sap.validate_index_page, refresh=refresh_cache)
            )
            total = int(data["hitCount"])
            rows = data["resultList"].get("result", [])
            if not rows and retrieved < total:
                raise ValueError("Europe PMC returned an empty page before its advertised total")
            retrieved += len(rows)
            log.append({"source": "europepmc", "batch": batch, "page": page, "total": total,
                        "retrieved": len(rows), "date_field": date_field, "url": url})
            for row in rows:
                parsed = parse_epmc_journal_record(row, url, issn_map)
                if parsed:
                    merge_journal_record(records, parsed)
            if retrieved >= total:
                break
            next_cursor = data.get("nextCursorMark")
            if not next_cursor or next_cursor == cursor:
                raise ValueError("Europe PMC cursor stopped before all results were retrieved")
            cursor = next_cursor
        else:
            raise RuntimeError(f"Europe PMC journal pagination cap reached for batch {batch}")
        print(f"europepmc batch {batch}: retrieved {retrieved} / {total}", flush=True)


def crossref_target_issns(journals, scope):
    issns = []
    for info in journals:
        if scope == "all" or info["names"] & CORE_CROSSREF_VENUES:
            for x in info["issns"]:
                if x not in issns:
                    issns.append(x)
    return issns


def collect_crossref(issn_map, journals, scope, since, until, date_field, cache, log, records, max_pages=200, refresh_cache=False):
    target_issns = crossref_target_issns(journals, scope)
    date_prefix = "created" if date_field == "updated" else "pub"
    select_fields = "DOI,title,container-title,ISSN,author,created,published-online,published,abstract,URL,type"
    for batch, start in enumerate(range(0, len(target_issns), 5)):
        chunk = target_issns[start:start + 5]
        flt = ",".join([f"issn:{x}" for x in chunk] + [
            f"from-{date_prefix}-date:{since}",
            f"until-{date_prefix}-date:{until}",
            "type:journal-article",
        ])
        cursor = "*"
        retrieved = 0
        for page in range(max_pages):
            params = {
                "filter": flt,
                "rows": 200,
                "cursor": cursor,
                "select": select_fields,
                "mailto": CROSSREF_MAILTO,
            }
            url = CROSSREF_ENDPOINT + "?" + urllib.parse.urlencode(params)
            data = validate_crossref_page(
                sp.request(url, cache, "crossref", validator=validate_crossref_page, refresh=refresh_cache)
            )
            msg = data["message"]
            total = int(msg["total-results"])
            items = msg.get("items", [])
            if not items and retrieved < total:
                raise ValueError("Crossref returned an empty page before its advertised total")
            retrieved += len(items)
            log.append({"source": "crossref", "batch": batch, "page": page, "total": total,
                        "retrieved": len(items), "issns": chunk, "url": url})
            for item in items:
                parsed = parse_crossref_record(item, url, issn_map)
                if parsed:
                    merge_journal_record(records, parsed)
            if retrieved >= total or not items:
                break
            next_cursor = msg.get("next-cursor")
            if not next_cursor or next_cursor == cursor:
                raise ValueError("Crossref cursor stopped before all results were retrieved")
            cursor = next_cursor
        else:
            raise RuntimeError(f"Crossref pagination cap reached for batch {batch}")
        print(f"crossref batch {batch} ({','.join(chunk)}): retrieved {retrieved} / {total}", flush=True)


def merge_journal_record(records, incoming):
    identity = sp.paper_identity(incoming.get("doi") or incoming["id"])
    key = identity if identity else ("raw", incoming["id"])
    old = records.get(key)
    if old is None:
        records[key] = incoming
        return
    for src in incoming.get("sources", []):
        if src not in old["sources"]:
            old["sources"].append(src)
    for url in incoming.get("retrieval_urls", []):
        if url not in old["retrieval_urls"]:
            old["retrieval_urls"].append(url)
    if not old.get("abstract") and incoming.get("abstract"):
        old["abstract"] = incoming["abstract"]
    if not old.get("pmid") and incoming.get("pmid"):
        old["pmid"] = incoming["pmid"]
    if not old.get("pmcid") and incoming.get("pmcid"):
        old["pmcid"] = incoming["pmcid"]
    if not old.get("published_online") and incoming.get("published_online"):
        old["published_online"] = incoming["published_online"]
    if not old.get("created_date") and incoming.get("created_date"):
        old["created_date"] = incoming["created_date"]
    if not old.get("authors") and incoming.get("authors"):
        old["authors"] = incoming["authors"]
    # Prefer Crossref earliest online publication date if available
    if incoming.get("published_online"):
        old["published_date"] = incoming["published_online"]
        if incoming.get("year"):
            old["year"] = incoming["year"]
    old["withdrawn_or_removed"] = bool(old.get("withdrawn_or_removed") or incoming.get("withdrawn_or_removed"))


def title_matches_topic(title, config):
    text = sp.searchable(title or "")
    matched = {}
    for group, terms in config["topic_groups"].items():
        hits = [t for t in terms if sp.term_matches(t, text)]
        if hits:
            matched[group] = hits
    methods = [t for t in config.get("method_terms", []) if sp.term_matches(t, text)]
    return bool(matched), matched, methods


ERRATA_PREFIXES = (
    "correction:",
    "correction to:",
    "author correction:",
    "corrigendum",
    "erratum",
    "publisher correction:",
    "[corrigendum]",
)


def is_noise_journal_record(record):
    title_low = (record.get("title") or "").strip().lower()
    if title_low.startswith(ERRATA_PREFIXES):
        return True
    pub_types = {str(t).strip().lower() for t in (record.get("publication_types") or [])}
    if "abstract" in pub_types or "meeting abstract" in pub_types:
        return True
    if not record.get("doi") and not record.get("abstract"):
        return True
    return False


def screen_record(record, config):
    if is_noise_journal_record(record):
        return False, {}, [], "filtered_noise", False
    if record.get("abstract"):
        eligible, topics, methods = sp.topic_matches(record, config)
        return eligible, topics, methods, "title_and_abstract", False
    eligible, topics, methods = title_matches_topic(record.get("title", ""), config)
    return eligible, topics, methods, "title_only_abstract_missing", True


def default_since(state, config):
    source = state.get("additional_sources", {}).get("formal_journals", {})
    checkpoint = source.get("last_successful_until")
    if checkpoint:
        return (dt.date.fromisoformat(checkpoint) - dt.timedelta(days=config.get("lookback_overlap_days", 14))).isoformat()
    return source.get("bootstrap_since", "2026-12-01")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since", help="Defaults to formal_journals checkpoint minus overlap, or 2026-12-01")
    parser.add_argument("--until", default=(dt.datetime.now(dt.timezone.utc).date() - dt.timedelta(days=1)).isoformat())
    parser.add_argument("--sources", nargs="+", choices=["europepmc", "crossref"], default=["europepmc", "crossref"])
    parser.add_argument("--date-field", choices=["updated", "first"], default="updated")
    parser.add_argument("--crossref-scope", choices=["core", "all"], default="core")
    parser.add_argument("--cache-dir")
    parser.add_argument("--refresh-cache", action="store_true")
    parser.add_argument("--output")
    parser.add_argument("--max-pages", type=int, default=200)
    args = parser.parse_args()

    config = json.loads((ROOT / "config/literature-keywords.json").read_text(encoding="utf-8"))
    policy = json.loads((ROOT / "config/journal-policy.json").read_text(encoding="utf-8"))
    state = json.loads((ROOT / "data/weekly-update-state.json").read_text(encoding="utf-8"))
    since = args.since or default_since(state, config)
    if dt.date.fromisoformat(since) > dt.date.fromisoformat(args.until) or args.max_pages < 1:
        parser.error("Invalid date range or page limit")
    if dt.date.fromisoformat(args.until) >= dt.datetime.now(dt.timezone.utc).date():
        parser.error("--until must be a completed UTC day")

    attempt_id = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + "-" + uuid.uuid4().hex
    cache = Path(args.cache_dir) if args.cache_dir else ROOT / ".cache/formal-journals" / attempt_id
    cache.mkdir(parents=True, exist_ok=True)

    issn_map, journals = build_allowlist_index(policy, ROOT)
    records = {}
    log = []
    source_status = {}

    for src in args.sources:
        errors = []
        before_count = len(records)
        try:
            if src == "europepmc":
                collect_europepmc(issn_map, since, args.until, args.date_field, cache, log, records, args.max_pages, args.refresh_cache)
            else:
                collect_crossref(issn_map, journals, args.crossref_scope, since, args.until, args.date_field, cache, log, records, args.max_pages, args.refresh_cache)
        except Exception as err:
            errors.append(f"{type(err).__name__}: {err}")
            print(f"{src}: FAILED: {err}", flush=True)
        source_status[src] = {
            "status": "failed" if errors else "complete",
            "since": since,
            "until": args.until,
            "date_field": args.date_field,
            "records_total_after": len(records),
            "new_records_added": len(records) - before_count,
            "errors": errors,
        }

    previous = sp.existing_entries()
    by_title = {}
    by_identity = {}
    for entry in previous:
        by_title.setdefault(entry["key"], []).append(entry)
        for url in entry["identity_urls"]:
            ident = sp.paper_identity(url)
            if ident:
                by_identity.setdefault(ident, []).append(entry)

    exclusions = json.loads((ROOT / "data/excluded-journal-identities.json").read_text(encoding="utf-8"))
    method_exclusions = json.loads((ROOT / "data/excluded-method-identities.json").read_text(encoding="utf-8"))
    topic_excl_path = ROOT / "data/excluded-topic-identities.json"
    topic_exclusions = json.loads(topic_excl_path.read_text(encoding="utf-8")) if topic_excl_path.exists() else {}
    withdrawal_path = ROOT / "data/withdrawn-preprints.json"
    withdrawals = json.loads(withdrawal_path.read_text(encoding="utf-8")) if withdrawal_path.exists() else {}

    candidates = []
    for record in records.values():
        eligible, topics, methods, basis, abs_missing = screen_record(record, config)
        if not eligible:
            continue
        matches = by_title.get(sp.normalized(record["title"]), [])
        for ident in sp.record_identities(record):
            matches = matches + by_identity.get(ident, [])
        unique_matches = list({(e["path"], e["line"]): e for e in matches}.values())
        record.update(
            matched_topics=topics,
            matched_methods=methods,
            screening_basis=basis,
            abstract_missing=abs_missing,
            existing_matches=sp.matching_existing(record, unique_matches),
            journal_policy_exclusion=sp.journal_policy_exclusion(record, exclusions),
            method_scope_exclusion=sp.method_scope_exclusion(record, method_exclusions),
            topic_scope_exclusion=sp.topic_scope_exclusion(record, topic_exclusions),
            withdrawal_status_exclusion=sp.withdrawal_status_exclusion(record, withdrawals),
        )
        candidates.append(record)

    payload = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "allowlist_journals_count": len(journals),
        "allowlist_issns_count": len(issn_map),
        "source_status": source_status,
        "retrievals": log,
        "records": list(records.values()),
        "candidates": candidates,
        "keyword_config": "config/literature-keywords.json",
        "keyword_sha256": hashlib.sha256((ROOT / "config/literature-keywords.json").read_bytes()).hexdigest(),
    }
    destination = Path(args.output) if args.output else cache / f"journal-candidates-{since}-{args.until}-{attempt_id}.json"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"source_status": source_status, "candidates": len(candidates)}, ensure_ascii=False), flush=True)
    print("Saved formal journal candidate packet", destination, flush=True)
    return 1 if any(s["status"] != "complete" for s in source_status.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
