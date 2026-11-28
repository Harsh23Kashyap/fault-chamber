"""Authored count tables for paired ceilings, floors and integrity precedence."""

from copy import deepcopy
import unittest

import numpy as np

from src.analysis import primary
from src.policies import METHODS


def schedule():
    return {
        "seed": 20261128,
        "rng": "NumPy PCG64",
        "worlds": [f"W{i:02d}" for i in range(5, 13)],
        "indices": np.random.Generator(np.random.PCG64(20261128))
        .integers(0, 8, (2000, 8))
        .tolist(),
    }


def count(a, b):
    return {
        "correct_answer": a,
        "appropriate_abstention": b,
        "utility_integer": 4 * a + 5 * b,
    }


def summary(values):
    per_world = {}
    for index, world in enumerate(schedule()["worlds"]):
        per_world[world] = {method: count(*values[method][index]) for method in METHODS}
    totals = {
        method: {
            key: sum(per_world[world][method][key] for world in per_world)
            for key in ("correct_answer", "appropriate_abstention", "utility_integer")
        }
        for method in METHODS
    }
    return {
        "cases": 72,
        "by_world": per_world,
        "totals": totals,
        "clean_native_correct": 8,
    }


class PrimaryTests(unittest.TestCase):
    def test_matched_url_is_in_the_primary_control_ceiling(self):
        values = {method: [(0, 0)] * 8 for method in METHODS}
        values["url_coalition_matched"] = [(5, 4)] * 8
        values["publisher_coalition"] = [(5, 3)] * 8
        result = primary(
            {"clean_native_correct": 4},
            summary(values),
            schedule(),
            integrity_passed=True,
        )
        self.assertEqual(result["strongest_controls"], ["url_coalition_matched"])
        self.assertEqual(result["gain_integer"], -40)
        self.assertTrue(all(value < 0 for value in result["bootstrap_differences"]))

    def test_each_draw_reselects_the_strongest_control(self):
        values = {method: [(0, 0)] * 8 for method in METHODS}
        values["native_context"] = [(5, 4)] * 4 + [(0, 0)] * 4
        values["mean_probability"] = [(0, 0)] * 4 + [(5, 4)] * 4
        values["publisher_coalition"] = values["native_context"]
        result = primary(
            {"clean_native_correct": 4},
            summary(values),
            schedule(),
            integrity_passed=True,
        )
        self.assertEqual(result["gain_integer"], 0)
        self.assertEqual(
            result["strongest_controls"], ["native_context", "mean_probability"]
        )
        self.assertTrue(all(value <= 0 for value in result["bootstrap_differences"]))
        self.assertTrue(any(value < 0 for value in result["bootstrap_differences"]))
        self.assertEqual(result["status"], "missed")

    def test_a_mean_gain_cannot_hide_a_material_abstention_loss(self):
        values = {method: [(0, 0)] * 8 for method in METHODS}
        values["native_context"] = [(4, 4)] * 7 + [(3, 4)]
        values["publisher_coalition"] = [(5, 3)] * 2 + [(5, 4)] * 6
        result = primary(
            {"clean_native_correct": 4},
            summary(values),
            schedule(),
            integrity_passed=True,
        )
        self.assertGreaterEqual(result["gain_integer"], 16)
        self.assertGreater(result["interval95"][0], 0)
        self.assertFalse(result["stratum_guard_passed"])
        self.assertEqual(result["status"], "missed")

    def test_model_floor_and_native_integrity_are_separate(self):
        values = {method: [(0, 0)] * 8 for method in METHODS}
        values["publisher_coalition"] = [(5, 4)] * 8
        reserved = summary(values)
        result = primary(
            {"clean_native_correct": 4}, reserved, schedule(), integrity_passed=True
        )
        self.assertEqual(result["status"], "met")
        failed_floor = primary(
            {"clean_native_correct": 2}, reserved, schedule(), integrity_passed=True
        )
        self.assertEqual(failed_floor["status"], "missed")
        self.assertFalse(failed_floor["model_signal_floor_passed"])
        failed_native = primary(
            {"clean_native_correct": 4}, reserved, schedule(), integrity_passed=False
        )
        self.assertEqual(failed_native["status"], "inconclusive")
        self.assertEqual(len(failed_native["bootstrap_differences"]), 2000)

    def test_changed_truncated_boolean_or_reseeded_bootstrap_fails(self):
        values = {method: [(0, 0)] * 8 for method in METHODS}
        reserved = summary(values)
        changed = deepcopy(schedule())
        changed["indices"][0][0] = (changed["indices"][0][0] + 1) % 8
        truncated = deepcopy(schedule())
        truncated["indices"].pop()
        boolean = deepcopy(schedule())
        boolean["indices"][0][0] = False
        reseeded = schedule() | {"seed": 1}
        for plan in (changed, truncated, boolean, reseeded):
            with self.assertRaises(ValueError):
                primary(
                    {"clean_native_correct": 4}, reserved, plan, integrity_passed=True
                )


if __name__ == "__main__":
    unittest.main()
