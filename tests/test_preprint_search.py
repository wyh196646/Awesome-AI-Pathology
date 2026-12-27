"""Guard against silent omissions, duplicate revisions and lexical false positives."""
import importlib.util
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("preprints", ROOT / "scripts/search_preprints.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class PreprintSearchTests(unittest.TestCase):
    def test_publisher_doi_identity_survives_preprint_title_changes(self):
        for url, doi in [
            ("https://www.nature.com/articles/s41591-024-02857-3.pdf?download=1",
             "10.1038/s41591-024-02857-3"),
            ("https://link.springer.com/article/10.1007/s10115-024-00123-4",
             "10.1007/s10115-024-00123-4"),
        ]:
            self.assertEqual(module.paper_identity(url), ("doi", doi))
            existing = [{"title": "Retitled formal article", "key": "retitledformalarticle",
                         "paper_url": url, "identity_urls": [url]}]
            record = {"title": "Original preprint title", "id": "2308.12345", "doi": doi}
            self.assertEqual(module.matching_existing(record, existing), existing)
        self.assertIsNone(module.paper_identity("https://www.nature.com/collections/example"))
        self.assertIsNone(module.paper_identity("https://www.nature.com/articles/palcomms20155"))

    def test_plain_pathology_workflow_reaches_search_and_screening(self):
        config = json.loads((ROOT / "config/literature-keywords.json").read_text())
        record = {
            "title": "PathCowork: Learning from real-world pathology practice to build AI copilots",
            "abstract": "Doctors' spoken examinations and gaze provide supervision for diagnostic agents.",
        }
        self.assertTrue(module.topic_matches(record, config)[0])
        queries = list(module.arxiv_queries(config))
        self.assertTrue(any("ti:pathology OR abs:pathology" in q for _, _, q in queries))
        self.assertGreater(len(queries), len(config["topic_groups"]))
        self.assertTrue(all(q.count("ti:") <= 12 for _, _, q in queries))

    def test_cell_tissue_analysis_does_not_require_a_method_buzzword(self):
        config = json.loads((ROOT / "config/literature-keywords.json").read_text())
        for positive in [
            {"title": "Histological grading of renal biopsy slides", "abstract": "Inter-observer scoring across whole-slide sections."},
            {"title": "Cell segmentation in H&E tissue sections", "abstract": "Annotated nuclear boundaries in surgical specimens."},
        ]:
            self.assertTrue(module.topic_matches(positive, config)[0])
        for negative in [
            {"title": "Single-nucleus states in the kidney", "abstract": "Renal populations differ in transcriptomic clustering."},
            {"title": "Elysium: Simulation-Free Unbalanced Schrödinger Bridges", "abstract": "Single-cell trajectory inference on scRNA-seq measurements."},
        ]:
            self.assertFalse(module.topic_matches(negative, config)[0])

    def test_promoted_paper_with_changed_title_matches_retained_preprint_id(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "papers").mkdir()
            (root / "README.md").write_text("# Papers\n", encoding="utf-8")
            (root / "papers/2026.md").write_text(
                "## NeurIPS 2026\n\n"
                "- PathNavigate: Whole-Slide VQA [[paper](https://neurips.cc/virtual/2026/poster/154224)]"
                "[[preprint](https://arxiv.org/abs/2605.23559v1)]\n"
                "- An unrelated WSI model [[paper](https://arxiv.org/abs/2605.23558)]\n", encoding="utf-8")
            with patch.object(module, "ROOT", root):
                previous = module.existing_entries()
        record = {"id": "2605.23559v3", "title": "PathNavigate: Whole-Slide Image VQA"}
        self.assertNotEqual(previous[0]["key"], module.normalized(record["title"]))
        self.assertEqual(module.matching_existing(record, previous), [previous[0]])

    def test_identity_prefix_does_not_match_an_unrelated_paper(self):
        url = "https://www.biorxiv.org/content/10.1101/example2v3.full.pdf?download=1"
        previous = [{"title": "Different paper", "key": module.normalized("Different paper"),
                     "paper_url": url, "identity_urls": [url]}]
        self.assertEqual(module.matching_existing({"id": "10.1101/example", "title": "New paper"}, previous), [])
        self.assertEqual(module.matching_existing({"id": "10.1101/example2", "title": "Changed title"}, previous), previous)
        previous[0]["paper_url"] = "https://arxiv.org/abs/1405.12345v2"
        previous[0]["identity_urls"] = [previous[0]["paper_url"]]
        self.assertEqual(module.matching_existing({"id": "1405.1234", "title": "New paper"}, previous), [])

    def test_histology_and_spatial_methods_do_not_need_pathology_in_title(self):
        config = json.loads((ROOT / "config/literature-keywords.json").read_text())
        for record in [
            {"title": "Improving Representation Learning with Cluster Constraints",
             "abstract": "We learn representations from histopathologic tissue images."},
            {"title": "Spatial transcriptomics domain clustering with H&E histology",
             "abstract": "We fuse spot gene expression with whole-slide H&E histology images."},
            {"title": "Pivot: Pathology Vision Ontology Text Alignment",
             "abstract": "Pathology images contain richer ontological structure than captions typically express."},
        ]:
            self.assertTrue(module.topic_matches(record, config)[0])
        for excluded in [
            {"title": "Spatial transcriptomics domain clustering with graphs", "abstract": "No images are required."},
            {"title": "Cross-modal cell annotation", "abstract": "Integration of single-cell RNA and ATAC data."},
        ]:
            self.assertFalse(module.topic_matches(excluded, config)[0])

    def test_arxiv_queries_sanitize_wildcards_and_quotes_and_pivot_matches(self):
        config = json.loads((ROOT / "config/literature-keywords.json").read_text())
        queries = list(module.arxiv_queries(config))
        self.assertTrue(queries)
        for _group, _batch, query in queries:
            self.assertNotIn("*", query)
            self.assertNotIn("ti:H&E OR", query)
            self.assertLessEqual(query.count("ti:"), 12)
        pivot = {"title": "Pivot: Pathology Vision Ontology Text Alignment",
                 "abstract": "Pathology images contain richer ontological structure."}
        eligible, groups, _methods = module.topic_matches(pivot, config)
        self.assertTrue(eligible)
        self.assertIn("histology_cytology", groups)

    def test_arxiv_records_dual_sort_recovers_weekend_submissions(self):
        config = {"topic_groups": {"histology": ["pathology"]}, "arxiv_page_size": 5, "arxiv_max_pages_per_group": 2}
        weekend_feed = b"""<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom" xmlns:opensearch="http://a9.com/-/spec/opensearch/1.1/">
  <opensearch:totalResults>1</opensearch:totalResults>
  <entry>
    <id>http://arxiv.org/abs/2612.31811v1</id>
    <updated>2026-12-21T01:08:27Z</updated>
    <published>2026-12-19T01:08:27Z</published>
    <title>Pivot: Pathology Vision Ontology Text Alignment</title>
    <summary>Pathology images with ontology alignment.</summary>
  </entry>
</feed>"""
        seen_sorts = []
        def fake_request(url, cache, source, **kwargs):
            qs = dict(part.split("=", 1) for part in url.split("?", 1)[1].split("&"))
            seen_sorts.append(qs.get("sortBy"))
            if qs.get("sortBy") == "submittedDate":
                return weekend_feed
            return b"""<?xml version="1.0" encoding="UTF-8"?><feed xmlns="http://www.w3.org/2005/Atom" xmlns:opensearch="http://a9.com/-/spec/opensearch/1.1/"><opensearch:totalResults>0</opensearch:totalResults></feed>"""
        original = module.request
        module.request = fake_request
        try:
            with tempfile.TemporaryDirectory() as tmp:
                rows = module.arxiv_records(config, "2026-12-18", "2026-12-20", Path(tmp), [])
        finally:
            module.request = original
        self.assertEqual(seen_sorts, ["submittedDate", "lastUpdatedDate"])
        self.assertEqual([r["id"] for r in rows], ["2612.31811"])

    def test_topic_scope_exclusion_blocks_elysium(self):
        exclusions = json.loads((ROOT / "data/excluded-topic-identities.json").read_text(encoding="utf-8"))
        rec = {"id": "https://arxiv.org/abs/2611.24763v1",
               "title": "Elysium: Simulation-Free Unbalanced Schrödinger Bridges"}
        self.assertIsNotNone(module.topic_scope_exclusion(rec, exclusions))

    def test_generic_spatial_and_single_cell_meanings_are_not_candidates(self):
        config = json.loads((ROOT / "config/literature-keywords.json").read_text())
        for record in [
            {"title": "Spatial alignment for astronomical images", "abstract": "A neural network model."},
            {"title": "Search for a single cell architecture", "abstract": "Neural architecture search."},
            {"title": "The h and e expansions", "abstract": "A combinatorial algorithm for polynomials."},
        ]:
            self.assertFalse(module.topic_matches(record, config)[0])

    def test_rxiv_paginates_and_keeps_latest_revision(self):
        def item(version, doi="10.64898/example"):
            return {"doi": doi, "title": "A tissue atlas", "date": "2026-10-01", "version": version}
        responses = [
            {"messages": [{"status": "ok", "total": "3"}], "collection": [item(1), item(2)]},
            {"messages": [{"status": "ok", "total": "3"}], "collection": [item(1, "10.1101/other")]},
        ]
        log = []
        with patch.object(module, "request", side_effect=[json.dumps(x).encode() for x in responses]) as mock:
            result = module.rxiv_records("biorxiv", "2026-10-01", "2026-10-04", Path("unused"), log,
                                         category="pathology")
        self.assertEqual(mock.call_count, 2)
        self.assertIn("/2/json", mock.call_args.args[0])
        self.assertTrue(all("?category=pathology" in call.args[0]
                            for call in mock.call_args_list))
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["version"], 2)

    def test_rxiv_refuses_incomplete_page_and_api_error(self):
        for response in [
            {"messages": [{"status": "ok", "total": "5"}], "collection": []},
            {"messages": [{"status": "error"}], "collection": []},
            {"messages": [{"status": "ok"}], "collection": []},
        ]:
            with patch.object(module, "request", return_value=json.dumps(response).encode()):
                with self.assertRaises(ValueError):
                    module.rxiv_records("medrxiv", "2026-10-01", "2026-10-04", Path("unused"), [])

    def test_rxiv_refuses_out_of_window_date(self):
        response = {"messages": [{"status": "ok", "total": 1}], "collection": [
            {"doi": "10.1101/example", "title": "Atlas", "date": "2026-09-01", "version": 1}]}
        with patch.object(module, "request", return_value=json.dumps(response).encode()):
            with self.assertRaises(ValueError):
                module.rxiv_records("biorxiv", "2026-10-01", "2026-10-04", Path("unused"), [])

    def test_rxiv_refuses_changed_pagination_total(self):
        item = {"doi": "10.1101/example", "title": "Atlas", "date": "2026-10-01", "version": 1}
        responses = [
            {"messages": [{"status": "ok", "total": 2}], "collection": [item]},
            {"messages": [{"status": "ok", "total": 3}], "collection": [item]},
        ]
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(module, "request", side_effect=[json.dumps(x).encode() for x in responses]):
                with self.assertRaisesRegex(ValueError, "pagination total changed"):
                    module.rxiv_records("biorxiv", "2026-10-01", "2026-10-04", Path(directory), [])

    def test_rxiv_partial_records_survive_and_retry_refreshes_stale_interval(self):
        def item(name):
            return {"doi": "10.1101/" + name, "title": "Human histology " + name,
                    "date": "2026-10-01", "version": 1}
        def page(total, names):
            return json.dumps({"messages": [{"status": "ok", "total": total}],
                               "collection": [item(n) for n in names]}).encode()
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory)
            partial = {}
            with patch.object(module, "request", side_effect=[page(2, ["a"]), page(3, ["b"])]):
                with self.assertRaisesRegex(ValueError, "pagination total changed"):
                    module.rxiv_records("biorxiv", "2026-10-01", "2026-10-04", cache, [],
                                         partial_records=partial)
            self.assertEqual(set(partial), {"10.1101/a", "10.1101/b"})
            self.assertEqual(len(list(cache.glob("*.required"))), 1)
            with patch.object(module, "request", side_effect=[page(3, ["a", "b"]), page(3, ["c"])]) as request:
                rows = module.rxiv_records("biorxiv", "2026-10-01", "2026-10-04", cache, [])
            self.assertEqual(len(rows), 3)
            self.assertTrue(all(call.kwargs["refresh"] for call in request.call_args_list))
            self.assertEqual(list(cache.glob("*.required")), [])

    def test_explicit_refresh_bypasses_cached_response(self):
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory)
            url = "https://api.biorxiv.org/test"
            path = cache / (hashlib.sha256(url.encode()).hexdigest() + ".response")
            path.write_bytes(b"old")
            with patch.object(module.urllib.request, "urlopen", return_value=io.BytesIO(b"new")) as fetch:
                with patch.object(module.time, "sleep"):
                    self.assertEqual(module.request(url, cache, "biorxiv"), b"old")
                    fetch.assert_not_called()
                    self.assertEqual(module.request(url, cache, "biorxiv", refresh=True), b"new")
            self.assertEqual(path.read_bytes(), b"new")

    def test_shrinking_total_also_marks_the_interval_for_refresh(self):
        item = {"doi": "10.1101/example", "title": "Atlas", "date": "2026-10-01", "version": 1}
        responses = [
            {"messages": [{"status": "ok", "total": 3}], "collection": [item, item]},
            {"messages": [{"status": "ok", "total": 1}], "collection": [item]},
        ]
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory)
            with patch.object(module, "request", side_effect=[json.dumps(x).encode() for x in responses]):
                with self.assertRaises(ValueError):
                    module.rxiv_records("biorxiv", "2026-10-01", "2026-10-04", cache, [])
            self.assertEqual(len(list(cache.glob("*.required"))), 1)

    def test_failed_main_packet_keeps_partial_candidates(self):
        def interrupted(source, since, until, cache, log, category, refresh, partial):
            partial["10.1101/partial"] = {"id": "10.1101/partial", "source": source,
                "title": "Human histopathology representation learning", "abstract": "Deep learning on tissue images.",
                "version": 1, "paper_url": "https://www.biorxiv.org/content/10.1101/partialv1"}
            raise ValueError("pagination total changed")
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "candidates.json"
            args = ["search_preprints.py", "--sources", "biorxiv", "--since", "2026-10-01",
                    "--until", "2026-10-04", "--cache-dir", str(Path(directory) / "cache"),
                    "--output", str(output)]
            with patch.object(module.sys, "argv", args), patch.object(module, "existing_entries", return_value=[]):
                with patch.object(module, "rxiv_records", side_effect=interrupted):
                    self.assertEqual(module.main(), 1)
            packet = json.loads(output.read_text())
            self.assertEqual(packet["source_status"]["biorxiv"]["status"], "failed")
            self.assertTrue(packet["source_status"]["biorxiv"]["partial_candidates_preserved"])
            self.assertEqual([r["id"] for r in packet["candidates"]], ["10.1101/partial"])

    def test_arxiv_revised_old_paper_retains_first_posted_year(self):
        feed = b'''<feed xmlns="http://www.w3.org/2005/Atom"
          xmlns:o="http://a9.com/-/spec/opensearch/1.1/">
          <o:totalResults>1</o:totalResults><entry><id>http://arxiv.org/abs/2301.01234v3</id>
          <title>Spatial transcriptomics model</title><summary>Graph learning.</summary>
          <published>2023-01-03T00:00:00Z</published><updated>2026-10-01T00:00:00Z</updated>
          </entry></feed>'''
        config = {"topic_groups": {"spatial": ["spatial transcriptomics"]}, "arxiv_page_size": 2,
                  "arxiv_max_pages_per_group": 2}
        with patch.object(module, "request", return_value=feed):
            result = module.arxiv_records(config, "2026-09-21", "2026-10-04", Path("unused"), [])
        self.assertEqual(result[0]["year"], 2023)
        self.assertEqual(result[0]["id"], "2301.01234")
        self.assertEqual(result[0]["version"], 3)

    def test_arxiv_pagination_cap_is_failure(self):
        feed = b'''<feed xmlns="http://www.w3.org/2005/Atom"
          xmlns:o="http://a9.com/-/spec/opensearch/1.1/"><o:totalResults>100</o:totalResults>
          <entry><id>http://arxiv.org/abs/2610.01234v1</id><title>Atlas</title>
          <published>2026-10-01T00:00:00Z</published><updated>2026-10-01T00:00:00Z</updated></entry></feed>'''
        config = {"topic_groups": {"spatial": ["atlas"]}, "arxiv_page_size": 1,
                  "arxiv_max_pages_per_group": 1}
        with patch.object(module, "request", return_value=feed):
            with self.assertRaises(RuntimeError):
                module.arxiv_records(config, "2026-09-21", "2026-10-04", Path("unused"), [])


if __name__ == "__main__":
    unittest.main()
