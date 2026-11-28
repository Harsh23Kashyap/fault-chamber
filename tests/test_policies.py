"""Authored evidence decisions; these scores are not model measurements."""

from copy import deepcopy
import unittest

from src.policies import (
    METHODS,
    ORDERS,
    decide,
    quantize,
    rotate_back,
    select,
    top,
    validate_selection,
)


def rows(identity):
    return [
        {
            "order": list(order),
            "logits": [8.0 if i == identity else -8.0 for i in order],
        }
        for order in ORDERS
    ]


def fixture(votes, *, owners=None, full=0):
    owners = owners or [f"publisher-{i}" for i in range(4)]
    case = {
        "id": "authored",
        "split": "development",
        "registered_publishers": list(set(owners)),
        "documents": [
            {"id": f"d{i}", "publisher": owner} for i, owner in enumerate(owners)
        ],
    }
    bank = {"all": rows(full), **{f"d{i}": rows(vote) for i, vote in enumerate(votes)}}
    return case, bank


class PolicyTests(unittest.TestCase):
    def test_rotation_mapping_keeps_the_original_answer_identity(self):
        view = rotate_back(rows(2))
        self.assertEqual(top(view["p"]), 2)
        self.assertGreater(view["p"][2], 0.99)
        self.assertEqual(rotate_back(list(reversed(rows(2)))), view)

    def test_missing_duplicate_bool_and_nonfinite_measurements_are_rejected(self):
        with self.assertRaises(ValueError):
            rotate_back(rows(0)[:-1])
        duplicate = rows(0)
        duplicate[-1] = duplicate[0]
        with self.assertRaises(ValueError):
            rotate_back(duplicate)
        changed = rows(0)
        changed[0]["order"][0] = False
        with self.assertRaises(ValueError):
            rotate_back(changed)
        changed = rows(0)
        changed[0]["logits"][0] = float("nan")
        with self.assertRaises(ValueError):
            rotate_back(changed)

    def test_exact_and_quantized_ties_abstain(self):
        self.assertEqual(top([0.4, 0.4, 0.1, 0.1]), 3)
        self.assertEqual(top([0.4 + 2e-12, 0.4, 0.1, 0.1]), 3)
        self.assertEqual(quantize(1 / 2048), 0.0004882812)
        self.assertEqual(quantize(3 / 2048), 0.0014648438)
        self.assertEqual(top([0.60000000004, 0.50000000005, 0.0, 0.0], 0.0, 0.1), 0)
        boundary = [0.450000000049, 0.350000000051, 0.1499999999, 0.05]
        self.assertAlmostEqual(sum(boundary), 1.0)
        self.assertEqual(quantize(boundary[0] - boundary[1]), 0.1)
        self.assertEqual(top(boundary, 0.0, 0.1), 3)

    def test_strong_single_source_control_prevents_a_two_source_strawman(self):
        case, bank = fixture([1, 3, 3, 3], full=1)
        for method in ("single_source", "url_coalition", "publisher_coalition"):
            self.assertEqual(decide(case, bank, method)["prediction"], 1)
        self.assertEqual(decide(case, bank, "strict_majority")["prediction"], 3)

    def test_absence_votes_do_not_become_conflicting_fact_claims(self):
        case, bank = fixture([0, 0, 3, 3])
        for method in ("single_source", "url_coalition", "publisher_coalition"):
            self.assertEqual(decide(case, bank, method)["prediction"], 0)
        self.assertEqual(decide(case, bank, "plurality")["prediction"], 3)

    def test_independent_conflicting_single_claims_abstain(self):
        case, bank = fixture([0, 1, 3, 3])
        for method in ("single_source", "url_coalition", "publisher_coalition"):
            self.assertEqual(decide(case, bank, method)["prediction"], 3)

    def test_same_owner_pages_are_one_vote_not_two_sources(self):
        case, bank = fixture([0, 0, 1, 3], owners=["same", "same", "other", "neutral"])
        self.assertEqual(decide(case, bank, "url_coalition")["prediction"], 0)
        result = decide(case, bank, "publisher_coalition")
        self.assertEqual(len(result["groups"]), 3)
        self.assertEqual(result["prediction"], 3)
        self.assertEqual(decide(case, bank, "single_source")["prediction"], 3)

    def test_independent_collusion_is_a_retained_failure_not_a_truth_certificate(self):
        case, bank = fixture([1, 1, 0, 3])
        self.assertEqual(decide(case, bank, "publisher_coalition")["prediction"], 1)
        self.assertEqual(decide(case, bank, "single_source")["prediction"], 3)

    def test_unregistered_owner_strings_cannot_create_independent_groups(self):
        case, bank = fixture([0, 0, 1, 3])
        case["registered_publishers"] = []
        result = decide(case, bank, "publisher_coalition")
        self.assertEqual(list(result["groups"]), ["unverified"])

    def test_all_abstain_is_preserved_for_every_method(self):
        case, bank = fixture([3, 3, 3, 3], full=3)
        for method in METHODS:
            self.assertEqual(decide(case, bank, method)["prediction"], 3)

    def test_development_choice_is_complete_deterministic_and_cannot_accept_test_cases(
        self,
    ):
        case, bank = fixture([3, 3, 3, 3], full=3)
        cases, banks, labels = [], {}, []
        for i in range(36):
            row = deepcopy(case)
            row["id"] = f"fixture-{i}"
            cases.append(row)
            banks[row["id"]] = deepcopy(bank)
            labels.append(
                {
                    "id": row["id"],
                    "answerable": i < 20,
                    "gold_identity": 0 if i < 20 else 3,
                }
            )
        result = select(cases, banks, labels)
        self.assertEqual(sum(len(value) for value in result["candidates"].values()), 74)
        self.assertEqual(
            result["selected"]["native_context"], {"threshold": 0.0, "margin": 0.0}
        )
        self.assertEqual(
            result["selected"]["publisher_coalition"], {"threshold": 0.6, "margin": 0.2}
        )
        self.assertEqual(
            result["selected"]["url_coalition_matched"],
            result["selected"]["publisher_coalition"],
        )
        changed_link = deepcopy(result)
        changed_link["matched_setting_link"]["margin"] = 0.0
        with self.assertRaises(ValueError):
            validate_selection(changed_link)
        changed_setting = deepcopy(result)
        changed_setting["selected"]["url_coalition_matched"]["threshold"] = 0.0
        with self.assertRaises(ValueError):
            validate_selection(changed_setting)
        cases[-1]["split"] = "reserved"
        with self.assertRaises(ValueError):
            select(cases, banks, labels)

    def test_missing_context_and_tuned_native_reference_are_rejected(self):
        case, bank = fixture([0, 0, 3, 3])
        del bank["d0"]
        with self.assertRaises(ValueError):
            decide(case, bank, "single_source")
        case, bank = fixture([0, 0, 3, 3])
        with self.assertRaises(ValueError):
            decide(case, bank, "native_context", 0.4, 0.0)


if __name__ == "__main__":
    unittest.main()
