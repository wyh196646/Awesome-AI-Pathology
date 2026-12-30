import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import journal_policy as jp
import search_journals as sj
import search_preprints as sp


class JournalSearchTests(unittest.TestCase):
    def test_allowlist_issns_resolve_to_valid_journal_venues(self):
        policy = json.loads((ROOT / "config/journal-policy.json").read_text(encoding="utf-8"))
        issn_map, journals = sj.build_allowlist_index(policy, ROOT)
        self.assertGreater(len(journals), 200)
        self.assertIn("1361-8415", issn_map)
        self.assertEqual(issn_map["1361-8415"]["venue"], "Medical Image Analysis")
        for info in journals:
            self.assertEqual(jp.venue_type(info["venue"], policy), "journal")

    def test_non_allowlist_issn_is_ignored(self):
        issn_map = {"1361-8415": {"venue": "Medical Image Analysis", "cas_major_zone": 1}}
        row = {
            "id": "123", "source": "MED", "doi": "10.1234/ineligible",
            "title": "Histopathology benchmark", "abstractText": "Whole-slide pathology images.",
            "journalInfo": {"journal": {"issn": "9999-9999", "title": "Random Journal"}},
        }
        self.assertIsNone(sj.parse_epmc_journal_record(row, "https://epmc.example", issn_map))
        cr_item = {"DOI": "10.1234/ineligible", "title": ["Histopathology benchmark"], "ISSN": ["9999-9999"]}
        self.assertIsNone(sj.parse_crossref_record(cr_item, "https://cr.example", issn_map))

    def test_merge_epmc_abstract_with_crossref_online_date(self):
        issn_map = {"0278-0062": {"venue": "IEEE Transactions on Medical Imaging", "cas_major_zone": 1}}
        epmc_rec = sj.parse_epmc_journal_record({
            "id": "456", "source": "MED", "doi": "10.1109/TMI.2026.9999999",
            "pmid": "999999", "title": "TranStain: Stain Normalization",
            "abstractText": "<p>Histopathology whole-slide image model.</p>",
            "firstPublicationDate": "2026-12-22",
            "journalInfo": {"journal": {"issn": "0278-0062", "title": "IEEE TMI"}},
        }, "https://epmc.example", issn_map)
        cr_rec = sj.parse_crossref_record({
            "DOI": "10.1109/tmi.2026.9999999",
            "title": ["TranStain: Stain Normalization"],
            "ISSN": ["0278-0062"],
            "published-online": {"date-parts": [[2026, 12, 18]]},
            "container-title": ["IEEE Transactions on Medical Imaging"],
        }, "https://cr.example", issn_map)
        records = {}
        sj.merge_journal_record(records, epmc_rec)
        sj.merge_journal_record(records, cr_rec)
        self.assertEqual(len(records), 1)
        merged = next(iter(records.values()))
        self.assertEqual(merged["sources"], ["europepmc", "crossref"])
        self.assertEqual(merged["abstract"], "Histopathology whole-slide image model.")
        self.assertEqual(merged["published_date"], "2026-12-18")
        self.assertEqual(merged["pmid"], "999999")

    def test_abstract_missing_title_screening_retains_pathology_titles(self):
        config = json.loads((ROOT / "config/literature-keywords.json").read_text(encoding="utf-8"))
        pos = {"doi": "10.1109/tmi.2026.9999999", "title": "Weakly Supervised Histopathology Whole-Slide Image Classification", "abstract": ""}
        eligible, topics, _methods, basis, abs_missing = sj.screen_record(pos, config)
        self.assertTrue(eligible)
        self.assertTrue(abs_missing)
        self.assertEqual(basis, "title_only_abstract_missing")
        self.assertIn("histology_cytology", topics)

        neg = {"title": "Fast Convex Optimization for Sparse Sensor Networks", "abstract": ""}
        eligible_neg, _, _, _, _ = sj.screen_record(neg, config)
        self.assertFalse(eligible_neg)

    def test_errata_and_empty_doi_abstractless_records_filtered(self):
        config = json.loads((ROOT / "config/literature-keywords.json").read_text(encoding="utf-8"))
        erratum = {
            "doi": "10.1093/bib/bbag356",
            "title": "Correction to: DANet: spatial gene expression prediction from H&E histology images",
            "abstract": "",
        }
        eligible_err, _, _, basis_err, _ = sj.screen_record(erratum, config)
        self.assertFalse(eligible_err)
        self.assertEqual(basis_err, "filtered_noise")

        conf_supp = {
            "doi": "",
            "title": "A Convolutional Neural Network Classifier For Low-resolution Whole Slide Images",
            "abstract": "",
        }
        eligible_supp, _, _, basis_supp, _ = sj.screen_record(conf_supp, config)
        self.assertFalse(eligible_supp)
        self.assertEqual(basis_supp, "filtered_noise")

    def test_failure_preserves_partial_records_and_returns_nonzero(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "config").mkdir()
            (root / "data").mkdir()
            (root / "papers").mkdir()
            (root / "README.md").write_text("# Papers\n", encoding="utf-8")
            config = json.loads((ROOT / "config/literature-keywords.json").read_text(encoding="utf-8"))
            (root / "config/literature-keywords.json").write_text(json.dumps(config), encoding="utf-8")
            policy = {
                "schema_version": 1, "partition": "major", "allowed_zones": [1, 2], "required_index": "SCIE",
                "sources": {"cas_2025": {}, "wos_2026_index_check": {}},
                "conferences": [], "preprint_servers": [], "technical_reports": [],
                "journals": [{
                    "title": "Medical Image Analysis", "aliases": ["Medical Image Analysis"],
                    "cas_major_zone": 1, "issn": "1361-8415", "eissn": "1361-8423",
                    "wos_index": "SCIE", "cas_source": "cas_2025", "current_index_source": "wos_2026_index_check",
                }],
            }
            (root / "config/journal-policy.json").write_text(json.dumps(policy), encoding="utf-8")
            (root / "data/weekly-update-state.json").write_text("{}", encoding="utf-8")
            (root / "data/excluded-journal-identities.json").write_text(json.dumps({"identifiers": [], "title_sha256": []}))
            (root / "data/excluded-method-identities.json").write_text(json.dumps({"identifiers": [], "title_sha256": []}))
            out_path = root / "out.json"

            def partial_epmc(issn_map, since, until, date_field, cache, log, records, max_pages, refresh):
                rec = sj.parse_epmc_journal_record({
                    "id": "789", "source": "MED", "doi": "10.1016/j.media.2026.999999",
                    "title": "Pathology WSI Foundation Model",
                    "abstractText": "Whole slide histopathology images.",
                    "firstPublicationDate": "2026-12-15",
                    "journalInfo": {"journal": {"issn": "1361-8415", "title": "Medical Image Analysis"}},
                }, "https://epmc.example", issn_map)
                sj.merge_journal_record(records, rec)
                raise RuntimeError("Simulated EPMC timeout")

            with patch.object(sj, "ROOT", root), \
                    patch.object(sp, "existing_entries", return_value=[]), \
                    patch.object(sj, "collect_europepmc", side_effect=partial_epmc), \
                    patch.object(sys, "argv", ["search_journals.py", "--sources", "europepmc", "--since", "2026-12-01", "--until", "2026-12-29", "--output", str(out_path)]), \
                    contextlib.redirect_stdout(io.StringIO()):
                code = sj.main()
            data = json.loads(out_path.read_text(encoding="utf-8"))
        self.assertEqual(code, 1)
        self.assertEqual(data["source_status"]["europepmc"]["status"], "failed")
        self.assertEqual(len(data["candidates"]), 1)


if __name__ == "__main__":
    unittest.main()
