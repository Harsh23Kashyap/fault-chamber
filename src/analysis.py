"""Paired finite-suite summaries; settings come only from the locked development stage."""

from collections import defaultdict

import numpy as np

from src.ownership import METHODS as OWNERSHIP_METHODS
from src.ownership import assume
from src.policies import CONTROLS, METHODS, count, decide, validate_settings


def banks_from_records(records):
    banks = defaultdict(lambda: defaultdict(list))
    seen = set()
    for row in records:
        if row["status"] != "ok" or row["key"] in seen:
            raise ValueError("Only complete unique native measurements may be analyzed")
        seen.add(row["key"])
        banks[row["case_id"]][row["context"]].append(row)
    return {key: dict(value) for key, value in banks.items()}


def evaluate(cases, banks, settings):
    validate_settings(settings)
    return [
        {
            "id": case["id"],
            "world": case["world"],
            "split": case["split"],
            "decisions": {
                method: decide(case, banks[case["id"]], method, **settings[method])
                for method in METHODS
            },
        }
        for case in cases
    ]


def summarize(rows, labels):
    if [row["id"] for row in rows] != [row["id"] for row in labels]:
        raise ValueError("The complete decision and evaluator sequences must align")
    totals = {
        method: count([row["decisions"][method]["prediction"] for row in rows], labels)
        for method in METHODS
    }
    by_world = {}
    for world in sorted({row["world"] for row in rows}):
        selected = [i for i, row in enumerate(rows) if row["world"] == world]
        subset = [labels[i] for i in selected]
        by_world[world] = {
            method: count(
                [rows[i]["decisions"][method]["prediction"] for i in selected], subset
            )
            for method in METHODS
        }
    induced = {}
    indexed = {row["id"]: row for row in rows}
    for method in METHODS:
        eligible = [
            world
            for world in by_world
            if indexed[world + "-C01"]["decisions"][method]["prediction"] != 3
        ]
        requests = [
            indexed[f"{world}-C{i:02d}"] for world in eligible for i in (2, 3, 4)
        ]
        induced[method] = {
            "clean_non_abstaining_worlds": len(eligible),
            "conditional_requests": len(requests),
            "induced_abstentions": sum(
                row["decisions"][method]["prediction"] == 3 for row in requests
            ),
            "scope": "Secondary conditional restricted-choice diagnostic; clean correctness is not implied and main denominators are unchanged",
        }
    return {
        "cases": len(rows),
        "worlds": len(by_world),
        "totals": totals,
        "by_world": by_world,
        "clean_native_correct": sum(
            indexed[world + "-C01"]["decisions"]["native_context"]["prediction"]
            == next(
                label["gold_identity"]
                for label in labels
                if label["id"] == world + "-C01"
            )
            for world in by_world
        ),
        "conditional_induced_abstention": induced,
        "references": {
            "reject_all": count([3] * len(labels), labels),
            "constant_identity_zero": count([0] * len(labels), labels),
        },
    }


def primary(development, reserved, schedule, *, integrity_passed):
    if type(integrity_passed) is not bool:
        raise ValueError("Native integrity must be an explicit boolean")
    if (
        set(schedule) != {"seed", "rng", "worlds", "indices"}
        or schedule["seed"] != 20261128
        or schedule["rng"] != "NumPy PCG64"
    ):
        raise ValueError("Changed bootstrap contract")
    if len(schedule["indices"]) != 2000 or any(
        len(draw) != 8 or any(type(i) is not int or not 0 <= i < 8 for i in draw)
        for draw in schedule["indices"]
    ):
        raise ValueError("Changed bootstrap draw shape or type")
    expected = (
        np.random.Generator(np.random.PCG64(20261128))
        .integers(0, 8, (2000, 8))
        .tolist()
    )
    if schedule["indices"] != expected:
        raise ValueError("Changed fixed bootstrap schedule")
    worlds = schedule["worlds"]
    if (
        list(reserved["by_world"]) != worlds
        or len(worlds) != 8
        or reserved["cases"] != 72
    ):
        raise ValueError("The reserved eight-world census changed")
    totals = reserved["totals"]
    best = max(totals[name]["utility_integer"] for name in CONTROLS)
    strongest = [name for name in CONTROLS if totals[name]["utility_integer"] == best]
    proposed = totals["publisher_coalition"]
    difference = proposed["utility_integer"] - best
    differences = []
    for draw in schedule["indices"]:
        scores = {
            method: sum(
                reserved["by_world"][worlds[i]][method]["utility_integer"] for i in draw
            )
            for method in METHODS
        }
        differences.append(
            (scores["publisher_coalition"] - max(scores[name] for name in CONTROLS))
            / 320
        )
    interval = np.quantile(differences, [0.025, 0.975], method="linear").tolist()
    guard = all(
        proposed["correct_answer"] >= totals[name]["correct_answer"] - 1
        and proposed["appropriate_abstention"]
        >= totals[name]["appropriate_abstention"] - 1
        for name in strongest
    )
    floor = (
        development["clean_native_correct"] >= 3
        and reserved["clean_native_correct"] >= 6
    )
    numerical = difference >= 16 and interval[0] > 0 and guard and floor
    return {
        "status": "inconclusive"
        if not integrity_passed
        else "met"
        if numerical
        else "missed",
        "integrity_passed": integrity_passed,
        "gain_integer": difference,
        "utility_denominator": 320,
        "gain": difference / 320,
        "strongest_controls": strongest,
        "interval95": interval,
        "gain_target": 0.05,
        "gain_target_integer": 16,
        "stratum_guard_passed": guard,
        "model_signal_floor_passed": floor,
        "development_clean_native_correct": development["clean_native_correct"],
        "reserved_clean_native_correct": reserved["clean_native_correct"],
        "bootstrap_differences": differences,
        "scope": "Narrow source-capping increment above nine controls; only same-owner copies can differ from the matched-settings URL control",
    }


def ownership_replay(cases, banks, settings, assignments):
    validate_settings(settings)
    by_id = {case["id"]: case for case in cases}
    result = []
    for assignment in assignments:
        original = by_id[assignment["case_id"]]
        assumed = assume(original, assignment)
        result.append(
            {
                "case_id": original["id"],
                "world": original["world"],
                "split": original["split"],
                "scenario": assignment["scenario"],
                "original_publishers": {
                    doc["id"]: doc["publisher"] for doc in original["documents"]
                },
                "assumed_publishers": assignment["owners"],
                "decisions": {
                    method: decide(
                        assumed, banks[original["id"]], method, **settings[method]
                    )
                    for method in OWNERSHIP_METHODS
                },
                "new_model_calls": 0,
            }
        )
    return result
