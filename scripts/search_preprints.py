"""Collect review candidates from official APIs; never edit the bibliography or checkpoint.

Python 3.10+, standard library only. See docs/weekly-maintenance.md.
"""
import argparse
import datetime as dt
import functools
import hashlib
import html
import http.client
import json
import os
import re
import ssl
import sys
import time
import types
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NS = {"a": "http://www.w3.org/2005/Atom", "o": "http://a9.com/-/spec/opensearch/1.1/",
      "x": "http://arxiv.org/schemas/atom"}
LAST_REQUEST = {}


def normalized(text):
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", html.unescape(text)).lower())


def searchable(text):
    return re.sub(r"[^a-z0-9*]+", " ", unicodedata.normalize("NFKD", html.unescape(text)).lower()).strip()


@functools.lru_cache(maxsize=None)
def term_pattern(term):
    words = searchable(term).split()
    return re.compile(r"\b" + r"\s+".join(re.escape(w).replace(r"\*", r"[a-z0-9]*") for w in words) + r"\b")


@functools.lru_cache(maxsize=None)
def term_selector(term):
    prefix = searchable(term).split()[0].split("*", 1)[0]
    return prefix, term_pattern(term)


def term_matches(term, text):
    prefix, pattern = term_selector(term)
    return prefix in text and pattern.search(text)


def topic_matches(record, config):
    text = searchable(record["title"] + " " + record.get("abstract", ""))
    image_requiring = set(config.get("image_requiring_groups", []))
    image_terms = config.get("image_modality_terms", [])
    has_image_modality = (not image_terms) or any(term_matches(t, text) for t in image_terms)
    groups = {}
    for g, terms in config["topic_groups"].items():
        if g in image_requiring and not has_image_modality:
            groups[g] = []
        else:
            groups[g] = [t for t in terms if term_matches(t, text)]
    methods = [t for t in config["method_terms"] if term_matches(t, text)]
    biological = any(term_matches(t, text) for t in config["biological_context_terms"])
    # These rules are candidate retrieval, not final inclusion decisions.
    # Method words prioritize review; their absence must not silently discard a
    # relevant clinical workflow or less conventionally titled pathology method.
    eligible = biological and any(groups.values())
    return eligible, {g: values for g, values in groups.items() if values}, methods


def existing_entries():
    entries = []
    for path in [ROOT / "README.md", *sorted((ROOT / "papers").glob("*.md"))]:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.startswith("- ") or "[[paper]" not in line:
                continue
            title = line[2:].split("[[paper]", 1)[0].strip()
            match = re.search(r"\[\[paper\]\((.*?)\)\]", line)
            url = urllib.parse.unquote(match.group(1)) if match else ""
            identity_urls = [urllib.parse.unquote(u) for u in re.findall(
                r"\[\[(?:paper|preprint|arxiv|biorxiv|medrxiv)\]\((.*?)\)\]", line, re.I)]
            entries.append({"title": title, "key": normalized(title), "paper_url": url,
                            "identity_urls": identity_urls,
                            "path": str(path.relative_to(ROOT)).replace("\\", "/"), "line": number})
    return entries


@functools.lru_cache(maxsize=16384)
def paper_identity(value):
    value = urllib.parse.unquote(html.unescape(value)).strip().lower()
    parsed = urllib.parse.urlparse(value)
    if parsed.scheme in ("http", "https"):
        host = parsed.hostname or ""
        path = parsed.path.lstrip("/")
        if host in ("arxiv.org", "www.arxiv.org", "export.arxiv.org"):
            if not path.startswith(("abs/", "pdf/")):
                return None
            value = path.split("/", 1)[1].removesuffix(".pdf")
        elif host in ("doi.org", "dx.doi.org", "www.doi.org"):
            value = path
        elif host in ("nature.com", "www.nature.com") and path.startswith("articles/"):
            suffix = path[len("articles/"):].removesuffix(".pdf")
            if not re.fullmatch(r"s\d{5}-\d{3,4}-[a-z0-9-]+", suffix):
                return None
            value = "10.1038/" + suffix
        elif host == "link.springer.com" and path.startswith(("article/10.", "chapter/10.")):
            value = path.split("/", 1)[1]
        elif host in ("researchsquare.com", "www.researchsquare.com"):
            match = re.fullmatch(r"article/rs-(\d+)(?:/v\d+)?", path.rstrip("/"))
            if not match:
                return None
            value = "10.21203/rs.3.rs-" + match[1]
        elif host in ("preprints.org", "www.preprints.org"):
            match = re.fullmatch(r"manuscript/(\d{6}\.\d+)(?:/v\d+)?", path.rstrip("/"))
            if not match:
                return None
            value = "10.20944/preprints" + match[1]
        elif host in ("ssrn.com", "www.ssrn.com", "papers.ssrn.com"):
            query = urllib.parse.parse_qs(parsed.query)
            identifier = query.get("abstract_id", query.get("abstractid", [""]))[0]
            short = re.fullmatch(r"abstract=(\d+)", path.rstrip("/"))
            if short:
                identifier = short[1]
            if not re.fullmatch(r"\d+", identifier):
                return None
            value = "10.2139/ssrn." + identifier
        elif host in ("biorxiv.org", "www.biorxiv.org", "medrxiv.org", "www.medrxiv.org"):
            if not path.startswith("content/"):
                return None
            value = path[len("content/"):]
            value = re.sub(r"(?:\.full(?:\.pdf)?|\.abstract|/pdf)$", "", value)
            value = re.sub(r"v\d+$", "", value)
        else:
            return None
    value = re.sub(r"^(?:arxiv|doi):\s*", "", value)
    if re.fullmatch(r"(?:\d{4}\.\d{4,5}|[a-z][a-z0-9.\-]*/\d{7})(?:v\d+)?", value):
        return "arxiv", re.sub(r"v\d+$", "", value)
    if re.fullmatch(r"10\.\d{4,9}/\S+", value):
        if value.startswith("10.21203/rs."):
            value = re.sub(r"/v\d+$", "", value)
        if value.startswith("10.22541/au."):
            value = re.sub(r"/v\d+$", "", value)
        if value.startswith("10.20944/preprints"):
            value = re.sub(r"\.v\d+$", "", value)
        if value.startswith("10.14293/pr"):
            value = re.sub(r"\.v\d+$", "", value)
        return "doi", value
    return None


def record_identities(record):
    values = [record["id"], record.get("doi"), record.get("published_doi"),
              *record.get("linked_publication_dois", [])]
    identifiers = {paper_identity(str(value)) for value in values
                   if value not in (None, "", "NA")}
    identifiers.discard(None)
    return identifiers


def matching_existing(record, previous):
    key = normalized(record["title"])
    identifiers = record_identities(record)
    return [entry for entry in previous if entry["key"] == key or
            any(paper_identity(url) in identifiers
                for url in entry.get("identity_urls", [entry["paper_url"]]))]


@functools.lru_cache(maxsize=16)
def exclusion_identity_keys(identifiers):
    keys = set(identifiers)
    for identifier in identifiers:
        value = identifier.partition(":")[2]
        identity = paper_identity(value)
        if identity:
            keys.add(":".join(identity))
    return frozenset(keys)


def matches_exclusion_identities(record, exclusions):
    """Match a reviewed identity while retaining every retrieval candidate."""
    title_hash = hashlib.sha256(normalized(record["title"]).encode()).hexdigest()
    identifiers = record_identities(record)
    return (title_hash in exclusions["title_sha256"] or
            any(f"{kind}:{value}" in exclusion_identity_keys(frozenset(exclusions["identifiers"]))
                for kind, value in identifiers))


def journal_policy_exclusion(record, exclusions):
    """Flag known excluded formal publications for screening; do not delete candidates."""
    if matches_exclusion_identities(record, exclusions):
        return "Known formal journal publication removed by the CAS major-zones-1-2/SCIE policy"
    return None


def method_scope_exclusion(record, exclusions):
    """Route a prior scope removal/pending item back to its recorded method review."""
    if matches_exclusion_identities(record, exclusions):
        return "Prior deep-learning-scope removal or pending review; consult the scope archive and verify substantive neural-model evidence before admission"
    return None


def withdrawal_status_exclusion(record, exclusions):
    """Keep a prior withdrawal visible across titles, platforms and revisions."""
    if exclusions and matches_exclusion_identities(record, exclusions):
        return "Previously confirmed withdrawn preprint; verify an explicit primary-source restoration before admission"
    return None


def topic_scope_exclusion(record, exclusions):
    """Flag known removed non-pathology scope identities (e.g. pure single-cell or image-free omics)."""
    if exclusions and matches_exclusion_identities(record, exclusions):
        return "Previously removed non-pathology scope entry; verify explicit pathology or tissue-imaging evidence before admission"
    return None


def _ssl_context():
    ctx = ssl.create_default_context()
    ctx.options |= getattr(ssl, "OP_IGNORE_UNEXPECTED_EOF", 0)
    return ctx


def _has_proxy_env():
    return any(os.environ.get(k) for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"))


def request(url, cache, source, allow_html=False, validator=None, refresh=False):
    destination = cache / (hashlib.sha256(url.encode()).hexdigest() + ".response")
    if destination.exists() and not refresh:
        data = destination.read_bytes()
        try:
            if not allow_html and data.lstrip().lower().startswith((b"<!doctype html", b"<html")):
                raise ValueError("Cached API response is HTML rather than bibliographic metadata")
            if validator:
                validator(data)
            return data
        except (ValueError, TypeError):
            if validator is None:
                raise
            destination.unlink()
    delay = 3.1 if source == "arxiv" else 0.4
    use_direct = False
    max_attempts = 6
    for attempt in range(max_attempts):
        time.sleep(max(0, delay - (time.monotonic() - LAST_REQUEST.get(source, 0))))
        LAST_REQUEST[source] = time.monotonic()
        try:
            agent = "Mozilla/5.0" if allow_html else "AwesomeAIPathology-LiteratureMaintenance/1.0"
            req = urllib.request.Request(url, headers={"User-Agent": agent})
            if isinstance(urllib.request.urlopen, types.FunctionType):
                handlers = [urllib.request.HTTPSHandler(context=_ssl_context())]
                if use_direct:
                    handlers.insert(0, urllib.request.ProxyHandler({}))
                opener = urllib.request.build_opener(*handlers)
                with opener.open(req, timeout=50) as response:
                    data = response.read()
            else:
                with urllib.request.urlopen(req, timeout=50) as response:
                    data = response.read()
            # Refuse cached HTML error pages masquerading as successful metadata.
            if not allow_html and data.lstrip().lower().startswith((b"<!doctype html", b"<html")):
                raise ValueError("API returned HTML rather than bibliographic metadata")
            if validator:
                validator(data)
            destination.write_bytes(data)
            return data
        except (ssl.SSLError, urllib.error.URLError, TimeoutError, ConnectionError, http.client.HTTPException):
            if attempt == max_attempts - 1:
                raise
            if _has_proxy_env():
                use_direct = not use_direct
            time.sleep(min(12, 2 ** attempt * 2))
        except Exception:
            if attempt == max_attempts - 1:
                raise
            time.sleep(min(12, 2 ** attempt * 2))


def arxiv_queries(config):
    batch_size = config.get("retrieval_policy", {}).get("arxiv_query_terms_per_batch", 12)
    if not isinstance(batch_size, int) or batch_size < 1:
        raise ValueError("arxiv_query_terms_per_batch must be a positive integer")
    for group, terms in config["topic_groups"].items():
        clean_terms = []
        for term in terms:
            cleaned = " ".join(term.replace("*", "").split())
            if cleaned and cleaned not in clean_terms:
                clean_terms.append(cleaned)
        for batch, start in enumerate(range(0, len(clean_terms), batch_size)):
            clauses = []
            for term in clean_terms[start:start + batch_size]:
                value = '"' + term + '"' if (" " in term or "&" in term) else term
                clauses.append(f"ti:{value} OR abs:{value}")
            yield group, batch, "(" + " OR ".join(clauses) + ")"


def arxiv_records(config, since, until, cache, log, refresh_cache=False, partial_records=None):
    records = {} if partial_records is None else partial_records
    page_size = config["arxiv_page_size"]
    for group, batch, query in arxiv_queries(config):
        for sort_by in ("submittedDate", "lastUpdatedDate"):
            complete = False
            for page in range(config["arxiv_max_pages_per_group"]):
                params = {"search_query": query, "start": page * page_size, "max_results": page_size,
                          "sortBy": sort_by, "sortOrder": "descending"}
                url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(params)
                feed = ET.fromstring(request(url, cache, "arxiv", refresh=refresh_cache))
                total_node = feed.find("o:totalResults", NS)
                if total_node is None:
                    raise ValueError("arXiv response missing totalResults")
                total = int(total_node.text)
                entries = feed.findall("a:entry", NS)
                if total > page * page_size and not entries:
                    raise ValueError("arXiv returned an empty page before the advertised total")
                log.append({"source": "arxiv", "group": group, "batch": batch, "sort_by": sort_by,
                            "url": url, "total": total, "page": page, "retrieved": len(entries)})
                reached_since = False
                for node in entries:
                    value = lambda name: " ".join((node.findtext(name, "", NS) or "").split())
                    identifier = value("a:id").rsplit("/abs/", 1)[-1]
                    if identifier.endswith("errors") or identifier.startswith("http"):
                        raise ValueError("arXiv returned an error entry")
                    updated = value("a:updated")[:10]
                    published = value("a:published")[:10]
                    if not updated or not published:
                        raise ValueError("arXiv entry has no publication/update date")
                    target_date = published if sort_by == "submittedDate" else updated
                    if target_date < since:
                        reached_since = True
                        continue
                    if target_date > until:
                        continue
                    base_id = re.sub(r"v\d+$", "", identifier)
                    version = re.search(r"v(\d+)$", identifier)
                    record = {"source": "arxiv", "id": base_id, "version": int(version.group(1)) if version else 1,
                              "title": value("a:title"), "abstract": value("a:summary"),
                              "authors": [" ".join((n.text or "").split()) for n in node.findall("a:author/a:name", NS)],
                              "first_posted": published, "updated": updated, "year": int(published[:4]),
                              "paper_url": "https://arxiv.org/abs/" + base_id, "doi": value("x:doi"),
                              "journal_ref": value("x:journal_ref"), "comment": value("x:comment"),
                              "categories": [n.get("term") for n in node.findall("a:category", NS)], "retrieval_url": url}
                    old = records.get(base_id)
                    if old is None or (record["version"], updated) > (old["version"], old["updated"]):
                        records[base_id] = record
                if reached_since or (page + 1) * page_size >= total:
                    complete = True
                    break
            if not complete:
                raise RuntimeError(f"arXiv pagination cap reached for {group} batch {batch} ({sort_by}); split query/window and rerun")
    return list(records.values())


def rxiv_records(source, since, until, cache, log, category=None, refresh_cache=False,
                 partial_records=None):
    records = {} if partial_records is None else partial_records
    cursor = 0
    expected_total = None
    interval_key = json.dumps([source, since, until, category]).encode()
    refresh_marker = cache / ("rxiv-refresh-" + hashlib.sha256(interval_key).hexdigest() + ".required")
    refresh_cache = refresh_cache or refresh_marker.exists()
    while True:
        url = f"https://api.biorxiv.org/details/{source}/{since}/{until}/{cursor}/json"
        if category:
            url += "?" + urllib.parse.urlencode({"category": category})
        data = json.loads(request(url, cache, source, refresh=refresh_cache))
        messages = data.get("messages") or []
        if not messages:
            raise ValueError(f"{source}: missing API status")
        message = messages[0]
        status = str(message.get("status", "")).lower()
        if status not in ("ok", "no papers found"):
            raise ValueError(f"{source}: API status {status!r}")
        collection = data.get("collection", [])
        if status == "ok" and "total" not in message:
            raise ValueError(f"{source}: missing total; interval completeness is unknown")
        total = int(message.get("total", 0))
        total_changed = expected_total is not None and total != expected_total
        if expected_total is None:
            expected_total = total
        if total_changed:
            refresh_marker.write_text(json.dumps({"expected_total": expected_total,
                                                  "observed_total": total}), encoding="utf-8")
        if total < 0 or cursor + len(collection) > total:
            raise ValueError(f"{source}: inconsistent pagination total")
        if not collection and cursor < total:
            raise ValueError(f"{source}: empty page before advertised total")
        log.append({"source": source, "url": url, "cursor": cursor, "total": total,
                    "retrieved": len(collection), "cache_refresh": refresh_cache,
                    "pagination_total_changed": total_changed})
        for item in collection:
            doi = item.get("doi", "").lower()
            posted = item.get("date", "")
            if not doi or not posted or not item.get("title"):
                raise ValueError(f"{source}: incomplete bibliographic record")
            if not since <= posted <= until:
                raise ValueError(f"{source}: returned date outside requested interval: {posted}")
            version = int(item.get("version", 1))
            record = {"source": source, "id": doi, "doi": doi, "version": version,
                      "title": html.unescape(item["title"]), "abstract": html.unescape(item.get("abstract", "")),
                      "authors": item.get("authors", ""), "posted": posted, "updated": posted,
                      "year": int(posted[:4]), "paper_url": f"https://www.{source}.org/content/{doi}v{version}",
                      "published_doi": item.get("published", ""), "category": item.get("category", ""),
                      "retrieval_url": url}
            if doi not in records or version > records[doi]["version"]:
                records[doi] = record
        if total_changed:
            # Keep both the candidates and the stale evidence. The next attempt
            # bypasses every cached page for this interval instead of replaying it.
            raise ValueError(f"{source}: pagination total changed from {expected_total} to {total}; "
                             "interval completeness is unknown, next retry refreshes the interval")
        cursor += len(collection)
        if cursor >= total:
            break
        if not collection:
            raise ValueError(f"{source}: pagination made no progress")
    refresh_marker.unlink(missing_ok=True)
    return list(records.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since", help="Override all source start dates (YYYY-MM-DD)")
    parser.add_argument("--until", default=(dt.datetime.now(dt.timezone.utc).date() - dt.timedelta(days=1)).isoformat())
    parser.add_argument("--sources", nargs="+", choices=["arxiv", "biorxiv", "medrxiv"])
    parser.add_argument("--output", default=str(ROOT / ".cache" / "preprint-candidates.json"))
    parser.add_argument("--cache-dir", help="Separate cache directory for an independent recall audit")
    parser.add_argument("--refresh-cache", action="store_true",
                        help="Refetch API pages even when the selected cache already exists")
    parser.add_argument("--category", help="Rxiv subject-category backfill; not an admission decision")
    args = parser.parse_args()
    config = json.loads((ROOT / "config/literature-keywords.json").read_text(encoding="utf-8"))
    state = json.loads((ROOT / "data/weekly-update-state.json").read_text(encoding="utf-8"))
    until_date = dt.date.fromisoformat(args.until)
    if until_date > dt.datetime.now(dt.timezone.utc).date():
        parser.error("--until cannot be in the future")
    cache = Path(args.cache_dir) if args.cache_dir else ROOT / ".cache" / "preprint-api" / args.until
    cache.mkdir(parents=True, exist_ok=True)
    previous = existing_entries()
    exclusions = json.loads((ROOT / "data/excluded-journal-identities.json").read_text(encoding="utf-8"))
    exclusions = {"title_sha256": set(exclusions["title_sha256"]),
                  "identifiers": set(exclusions["identifiers"])}
    method_exclusions = json.loads((ROOT / "data/excluded-method-identities.json").read_text(encoding="utf-8"))
    topic_excl_path = ROOT / "data/excluded-topic-identities.json"
    topic_exclusions = json.loads(topic_excl_path.read_text(encoding="utf-8")) if topic_excl_path.exists() else {}
    withdrawal_path = ROOT / "data/withdrawn-preprints.json"
    withdrawals = json.loads(withdrawal_path.read_text(encoding="utf-8")) if withdrawal_path.exists() else {}
    candidates, retrievals, source_status = [], [], {}
    for source in args.sources or config["sources"]:
        checkpoint = state["sources"][source]["last_successful_until"]
        since = args.since or ((dt.date.fromisoformat(checkpoint) -
                                dt.timedelta(days=config["lookback_overlap_days"])).isoformat()
                               if checkpoint else state["bootstrap_since"])
        if dt.date.fromisoformat(since) > until_date:
            parser.error(f"{source}: --since must be no later than --until")
        print(f"Searching {source}: {since} to {args.until}", flush=True)
        partial_records = {}
        failure = None
        try:
            records = (arxiv_records(config, since, args.until, cache, retrievals,
                                     args.refresh_cache, partial_records) if source == "arxiv"
                       else rxiv_records(source, since, args.until, cache, retrievals, args.category,
                                         args.refresh_cache, partial_records))
        except Exception as error:
            failure = f"{type(error).__name__}: {error}"
            records = list(partial_records.values())
            print(f"{source}: FAILED: {error}", flush=True)
        count = 0
        for record in records:
            eligible, groups, methods = topic_matches(record, config)
            category = record.get("category", "").lower()
            category_fallback = category in config.get("retrieval_policy", {}).get(
                "subject_categories", {}).get(source, [])
            category_requested = bool(args.category and source != "arxiv")
            if not (eligible or category_fallback or category_requested):
                continue
            record["matched_topics"], record["matched_methods"] = groups, methods
            record["retrieval_basis"] = "keywords_and_category" if groups and category_fallback else (
                "subject_category" if category_fallback or category_requested else "keywords")
            record["existing_matches"] = matching_existing(record, previous)
            record["journal_policy_exclusion"] = journal_policy_exclusion(record, exclusions)
            record["method_scope_exclusion"] = method_scope_exclusion(record, method_exclusions)
            record["topic_scope_exclusion"] = topic_scope_exclusion(record, topic_exclusions)
            record["withdrawal_status_exclusion"] = withdrawal_status_exclusion(record, withdrawals)
            candidates.append(record)
            count += 1
        source_status[source] = {"status": "failed" if failure else "complete", "since": since,
                                 "until": args.until, "retrieved_unique": len(records), "candidates": count}
        if failure:
            source_status[source]["error"] = failure
            source_status[source]["partial_candidates_preserved"] = True
        print(f"{source}: {len(records)} unique records, {count} candidates", flush=True)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({"generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
                                 "keyword_config": "config/literature-keywords.json",
                                 "keyword_sha256": hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest(),
                                 "keyword_config_snapshot": config, "source_status": source_status,
                                 "retrievals": retrievals, "candidates": candidates}, ensure_ascii=False, indent=2),
                      encoding="utf-8")
    print(f"Wrote {len(candidates)} candidates to {output}", flush=True)
    return 1 if any(s["status"] != "complete" for s in source_status.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
