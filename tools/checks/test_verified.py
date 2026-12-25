"""Exercise the verified metadata boundary without touching the working catalog."""
import unittest

from .backfill_audit import research
from .common import ROOT, json_file
from .verified import verify


class VerifiedMetadataTest(unittest.TestCase):
    def setUp(self):
        self.catalog = json_file(ROOT / "data/catalog.json")
        self.rows = {row["id"]: row for row in self.catalog["items"]}
        self.entries = research()

    def reject(self, message):
        outcome = verify(self.catalog, self.entries)
        self.assertEqual(outcome.status, "FAIL")
        self.assertIn(message, outcome.problems)

    def test_approved_catalog(self):
        self.assertEqual(verify(self.catalog, self.entries).status, "PASS")

    def test_unverified_item(self):
        self.assertEqual(self.entries["batch2-013"]["status"], "probable")
        self.rows["batch2-013"]["year"] = 2000
        self.reject("batch2-013.year: unexpected change")

    def test_unrelated_name(self):
        self.rows["toys-086"]["name"] += "!"
        self.reject("toys-086.name: unexpected change")

    def test_missing_approved_value(self):
        del self.rows["toys-086"]["size"]
        self.reject("toys-086.size: unexpected change")

    def test_changed_value_even_with_matching_sidecar(self):
        self.rows["toys-086"]["year"] = self.entries["toys-086"]["year"] + 1
        self.entries["toys-086"]["year"] = self.rows["toys-086"]["year"]
        self.reject("toys-086: verified fills differ from approved baseline")

    def test_missing_evidence(self):
        self.entries["toys-086"]["evidence"]["year"] = []
        self.reject("toys-086.year: missing field evidence")
