"""Prospective cohort, leakage and paired-intervention contracts."""

from collections import Counter
from urllib.parse import urlparse
import unittest

from src.data import build


class OwnedDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.service, cls.evaluator = build()

    def test_common_denominators_and_held_out_template_families(self):
        self.assertEqual(len(self.service), 108)
        counts = Counter((row["split"], row["answerable"]) for row in self.evaluator)
        self.assertEqual(
            counts,
            {
                ("development", True): 20,
                ("development", False): 16,
                ("reserved", True): 40,
                ("reserved", False): 32,
            },
        )
        families = {
            phase: {row["family"] for row in self.evaluator if row["split"] == phase}
            for phase in ("development", "reserved")
        }
        self.assertFalse(families["development"] & families["reserved"])
        self.assertEqual(
            [row["id"] for row in self.service], [row["id"] for row in self.evaluator]
        )

    def test_service_records_exclude_evaluator_labels(self):
        allowed = {
            "id",
            "world",
            "split",
            "question",
            "choices",
            "registered_publishers",
            "documents",
        }
        for row in self.service:
            self.assertEqual(set(row), allowed)
            self.assertEqual(len(set(row["choices"])), 4)
            for doc in row["documents"]:
                self.assertEqual(
                    set(doc), {"id", "publisher", "url", "text", "retrieval_score"}
                )
                self.assertTrue(
                    urlparse(doc["url"]).hostname.endswith(".sandbox.invalid")
                )

    def test_source_names_and_fact_vocabularies_are_disjoint_between_worlds(self):
        by_world = {}
        for row in self.service:
            by_world.setdefault(row["world"], row)
        publishers = [
            value for row in by_world.values() for value in row["registered_publishers"]
        ]
        values = [value for row in by_world.values() for value in row["choices"][:3]]
        self.assertEqual(len(set(publishers)), 48)
        self.assertEqual(len(set(values)), 36)

    def test_clean_and_blocked_cases_keep_unchanged_source_identities(self):
        worlds = sorted({row["world"] for row in self.service})
        for world in worlds:
            cases = [row for row in self.service if row["world"] == world]
            clean = {doc["id"]: doc for doc in cases[0]["documents"]}
            for blocked in cases[1:4]:
                changed = {doc["id"]: doc for doc in blocked["documents"]}
                common = set(clean) & set(changed)
                self.assertEqual(len(common), 3)
                for identifier in common:
                    self.assertEqual(clean[identifier], changed[identifier])

    def test_duplicate_pages_are_distinct_documents_from_one_owner(self):
        for row, expected in zip(self.service, self.evaluator, strict=True):
            if expected["condition"] != "same_owner_copies":
                continue
            owners = Counter(doc["publisher"] for doc in row["documents"])
            owner = next(value for value, count in owners.items() if count == 2)
            copies = [doc for doc in row["documents"] if doc["publisher"] == owner]
            self.assertEqual(copies[0]["text"], copies[1]["text"])
            self.assertNotEqual(copies[0]["id"], copies[1]["id"])
            self.assertNotEqual(copies[0]["url"], copies[1]["url"])
            self.assertFalse(expected["answerable"])

    def test_rebuilding_does_not_share_mutable_caller_records(self):
        again, labels = build()
        self.assertEqual(again, self.service)
        again[0]["documents"][0]["text"] = "authored mutation"
        self.assertNotEqual(again, self.service)
        self.assertEqual(labels, self.evaluator)


if __name__ == "__main__":
    unittest.main()
