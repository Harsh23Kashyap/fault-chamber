"""Ownership assumptions change policy metadata, never native measurements."""

from copy import deepcopy
from itertools import product
import unittest

from src.data import build, canonical
from src.ownership import assume, plan
from src.policies import decide
from test_policies import fixture


class OwnershipTests(unittest.TestCase):
    def test_complete_grid_keeps_every_case_and_has_no_new_inference(self):
        cases, _ = build()
        assignments = plan(cases)
        self.assertEqual(len(assignments), 540)
        self.assertEqual(sum(row["model_calls"] for row in assignments), 0)
        self.assertEqual(
            {row["case_id"] for row in assignments}, {row["id"] for row in cases}
        )
        self.assertEqual(
            len({(row["case_id"], row["scenario"]) for row in assignments}), 540
        )

    def test_sidecar_preserves_original_passages_ids_and_caller(self):
        cases, _ = build()
        case = cases[0]
        before = canonical(case)
        assignments = plan([case])
        for assignment in assignments:
            changed = assume(case, assignment)
            self.assertEqual(changed["id"], case["id"])
            self.assertEqual(changed["question"], case["question"])
            self.assertEqual(changed["choices"], case["choices"])
            for old, new in zip(case["documents"], changed["documents"], strict=True):
                self.assertEqual(
                    {k: v for k, v in old.items() if k != "publisher"},
                    {k: v for k, v in new.items() if k != "publisher"},
                )
        self.assertEqual(canonical(case), before)
        changed["documents"][0]["text"] = "authored mutation"
        self.assertEqual(canonical(case), before)

    def test_distinct_owners_equals_url_coalition_for_all_categorical_vote_patterns(
        self,
    ):
        for pattern in product(range(4), repeat=4):
            case, bank = fixture(pattern)
            case.update(world="fixture-world")
            scenarios = {row["scenario"]: row for row in plan([case])}
            distinct = assume(case, scenarios["distinct_owners"])
            self.assertEqual(
                decide(distinct, bank, "publisher_coalition")["prediction"],
                decide(case, bank, "url_coalition")["prediction"],
            )
            for threshold, margin in ((0.0, 0.0), (0.4, 0.1), (0.6, 0.2)):
                self.assertEqual(
                    decide(distinct, bank, "publisher_coalition", threshold, margin)[
                        "prediction"
                    ],
                    decide(case, bank, "url_coalition_matched", threshold, margin)[
                        "prediction"
                    ],
                )
            one = assume(case, scenarios["one_owner"])
            unknown = assume(case, scenarios["unknown"])
            self.assertEqual(
                decide(one, bank, "publisher_coalition")["prediction"],
                decide(unknown, bank, "publisher_coalition")["prediction"],
            )

    def test_changed_case_coverage_or_inference_budget_is_rejected(self):
        case = build()[0][0]
        assignment = plan([case])[0]
        for field, value in (("case_id", "other"), ("model_calls", 1), ("owners", {})):
            changed = deepcopy(assignment)
            changed[field] = value
            with self.assertRaises(ValueError):
                assume(case, changed)


if __name__ == "__main__":
    unittest.main()
