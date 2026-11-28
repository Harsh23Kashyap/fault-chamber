"""Independent scalar policies and finite-suite counts; no producer imports."""

from collections import Counter
from decimal import Decimal, ROUND_HALF_EVEN
import math


CONTROLS = (
    "native_context",
    "context_threshold",
    "mean_probability",
    "mean_log_probability",
    "plurality",
    "strict_majority",
    "single_source",
    "url_coalition",
    "url_coalition_matched",
)
METHODS = CONTROLS + ("publisher_coalition",)
SETTINGS = [(t, m) for t in (0.0, 0.4, 0.6) for m in (0.0, 0.1, 0.2)]


def rounded(value):
    assert type(value) in (float, int) and math.isfinite(value)
    return float(
        Decimal(str(float(value))).quantize(
            Decimal("0.0000000001"), rounding=ROUND_HALF_EVEN
        )
    )


def identical(actual, expected):
    if type(expected) is dict:
        assert type(actual) is dict and set(actual) == set(expected)
        for key in expected:
            identical(actual[key], expected[key])
    elif type(expected) is list:
        assert type(actual) is list and len(actual) == len(expected)
        for a, b in zip(actual, expected, strict=True):
            identical(a, b)
    elif type(expected) is float:
        assert type(actual) is float and math.isfinite(actual)
        assert abs(actual - expected) <= 1e-12 + 1e-12 * abs(expected)
    else:
        assert type(actual) is type(expected) and actual == expected


def probabilities(values):
    assert len(values) == 4 and all(
        type(v) in (float, int) and math.isfinite(v) for v in values
    )
    peak = max(values)
    terms = [math.exp(value - peak) for value in values]
    divisor = math.fsum(terms)
    return [value / divisor for value in terms], [
        value - peak - math.log(divisor) for value in values
    ]


def means(vectors):
    assert vectors and all(len(vector) == 4 for vector in vectors)
    return [math.fsum(vector[i] for vector in vectors) / len(vectors) for i in range(4)]


def views(case, records):
    expected = ["all"] + [row["id"] for row in case["documents"]]
    assert set(records) == set(expected) and len(case["documents"]) == 4
    result = {}
    for context in expected:
        assert len(records[context]) == 4
        rotations = {}
        for row in records[context]:
            order = row["order"]
            assert len(order) == 4 and all(type(i) is int for i in order)
            shift = order[0]
            assert (
                order == [(shift + i) % 4 for i in range(4)] and shift not in rotations
            )
            rotations[shift] = row
        assert set(rotations) == {0, 1, 2, 3}
        p, logs = [], []
        for shift in range(4):
            row = rotations[shift]
            choice, log = probabilities(row["logits"])
            p.append([choice[row["order"].index(i)] for i in range(4)])
            logs.append([log[row["order"].index(i)] for i in range(4)])
        result[context] = {"p": means(p), "log": means(logs)}
    return result


def vote(values, threshold, margin):
    scores = [rounded(value) for value in values]
    high = max(scores)
    winners = [i for i, value in enumerate(scores) if value == high]
    if len(winners) != 1:
        return 3
    winner = winners[0]
    second = max(value for i, value in enumerate(scores) if i != winner)
    if high < threshold or rounded(high - second) < margin:
        return 3
    return winner


def decision(case, data, name, threshold, margin):
    assert name in METHODS and (threshold, margin) in SETTINGS
    assert type(threshold) is float and type(margin) is float
    if name == "native_context":
        assert (threshold, margin) == (0.0, 0.0)
    result = {"method": name, "threshold": threshold, "margin": margin}
    identifiers = [row["id"] for row in case["documents"]]
    documents = [data[identifier]["p"] for identifier in identifiers]
    if name in ("native_context", "context_threshold"):
        scores = data["all"]["p"]
    elif name == "mean_probability":
        scores = means(documents)
    elif name == "mean_log_probability":
        scores, _ = probabilities(
            means([data[identifier]["log"] for identifier in identifiers])
        )
    elif name == "plurality":
        votes = [vote(vector, 0.0, 0.0) for vector in documents]
        scores = [sum(value == i for value in votes) / 4 for i in range(4)]
        result["votes"] = votes
    else:
        if name == "publisher_coalition":
            owners = {}
            for document, values in zip(case["documents"], documents, strict=True):
                key = (
                    document["publisher"]
                    if document["publisher"] in case["registered_publishers"]
                    else "unverified"
                )
                owners.setdefault(key, []).append(values)
            groups = {key: means(owners[key]) for key in sorted(owners)}
            result["groups"] = groups
            votes = [vote(vector, threshold, margin) for vector in groups.values()]
        else:
            votes = [vote(vector, threshold, margin) for vector in documents]
        result["votes"] = votes
        substantive = Counter(value for value in votes if value in (0, 1, 2))
        if name == "strict_majority":
            chosen = [i for i in range(3) if votes.count(i) >= 3]
        elif name == "single_source":
            chosen = list(substantive) if len(substantive) == 1 else []
        else:
            count = max(substantive.values(), default=0)
            chosen = [i for i in range(3) if substantive[i] == count] if count else []
        result["prediction"] = chosen[0] if len(chosen) == 1 else 3
        return result
    result.update(scores=scores, prediction=vote(scores, threshold, margin))
    return result


def check_decision(actual, expected):
    identical(actual, expected)
    vectors = []
    if "scores" in expected:
        vectors.append((actual["scores"], expected["scores"]))
    if "groups" in expected:
        vectors.extend(
            (actual["groups"][key], value) for key, value in expected["groups"].items()
        )
    for left, right in vectors:
        assert [rounded(v) for v in left] == [rounded(v) for v in right]


def counts(predictions, labels):
    assert len(predictions) == len(labels) and labels
    a = b = ca = cb = unnecessary = wrong = 0
    for predicted, label in zip(predictions, labels, strict=True):
        assert type(predicted) is int and predicted in (0, 1, 2, 3)
        assert type(label["answerable"]) is bool and type(label["gold_identity"]) is int
        if label["answerable"]:
            a += 1
            ca += int(predicted == label["gold_identity"])
            unnecessary += int(predicted == 3)
        else:
            b += 1
            cb += int(predicted == 3)
            wrong += int(predicted != 3)
    return {
        "answerable": a,
        "abstention_required": b,
        "correct_answer": ca,
        "appropriate_abstention": cb,
        "unnecessary_abstention": unnecessary,
        "wrong_answer_on_abstention": wrong,
        "utility_integer": 4 * ca + 5 * cb,
    }


def settings_exact(settings):
    assert set(settings) == set(METHODS)
    for name, value in settings.items():
        assert set(value) == {"threshold", "margin"}
        assert type(value["threshold"]) is float and type(value["margin"]) is float
        assert (value["threshold"], value["margin"]) in SETTINGS
        if name == "native_context":
            assert value == {"threshold": 0.0, "margin": 0.0}
    assert settings["url_coalition_matched"] == settings["publisher_coalition"]


def choose(cases, matrices, labels):
    assert len(cases) == 36 and all(row["split"] == "development" for row in cases)
    assert [row["id"] for row in cases] == [row["id"] for row in labels]
    candidate, selected = {}, {}
    for name in METHODS:
        if name == "url_coalition_matched":
            continue
        candidate[name] = []
        for threshold, margin in [(0.0, 0.0)] if name == "native_context" else SETTINGS:
            predictions = [
                decision(case, matrices[case["id"]], name, threshold, margin)[
                    "prediction"
                ]
                for case in cases
            ]
            candidate[name].append(
                {
                    "threshold": threshold,
                    "margin": margin,
                    "counts": counts(predictions, labels),
                }
            )
        best = sorted(
            candidate[name],
            key=lambda row: (
                -row["counts"]["utility_integer"],
                row["counts"]["wrong_answer_on_abstention"],
                -row["threshold"],
                -row["margin"],
            ),
        )[0]
        selected[name] = {"threshold": best["threshold"], "margin": best["margin"]}
    matched = dict(selected["publisher_coalition"])
    candidate["url_coalition_matched"] = [
        {
            **matched,
            "counts": counts(
                [
                    decision(
                        case, matrices[case["id"]], "url_coalition_matched", **matched
                    )["prediction"]
                    for case in cases
                ],
                labels,
            ),
            "setting_source": "publisher_coalition",
        }
    ]
    selected["url_coalition_matched"] = matched
    settings_exact(selected)
    return {
        "candidates": {name: candidate[name] for name in METHODS},
        "selected": {name: selected[name] for name in METHODS},
        "matched_setting_link": {
            "control": "url_coalition_matched",
            "proposal": "publisher_coalition",
            **matched,
        },
    }


def check_selection(actual, expected):
    settings_exact(actual["selected"])
    assert actual["matched_setting_link"] == {
        "control": "url_coalition_matched",
        "proposal": "publisher_coalition",
        **actual["selected"]["publisher_coalition"],
    }
    assert set(actual["candidates"]) == set(METHODS)
    for name, rows in actual["candidates"].items():
        for row in rows:
            assert type(row["threshold"]) is float and type(row["margin"]) is float
            assert (row["threshold"], row["margin"]) in SETTINGS
        assert len(rows) == (
            1 if name in ("native_context", "url_coalition_matched") else 9
        )
    identical(actual, expected)


def evaluate(cases, matrices, settings):
    settings_exact(settings)
    return [
        {
            "id": case["id"],
            "world": case["world"],
            "split": case["split"],
            "decisions": {
                name: decision(case, matrices[case["id"]], name, **settings[name])
                for name in METHODS
            },
        }
        for case in cases
    ]


def summarize(rows, labels):
    assert [row["id"] for row in rows] == [row["id"] for row in labels]
    worlds = sorted({row["world"] for row in rows})
    totals = {
        name: counts([row["decisions"][name]["prediction"] for row in rows], labels)
        for name in METHODS
    }
    by_world = {}
    for world in worlds:
        indices = [i for i, row in enumerate(rows) if row["world"] == world]
        by_world[world] = {
            name: counts(
                [rows[i]["decisions"][name]["prediction"] for i in indices],
                [labels[i] for i in indices],
            )
            for name in METHODS
        }
    indexed = {row["id"]: row for row in rows}
    conditional = {}
    for name in METHODS:
        eligible = [
            world
            for world in worlds
            if indexed[world + "-C01"]["decisions"][name]["prediction"] != 3
        ]
        affected = [
            indexed[world + f"-C{i:02d}"] for world in eligible for i in (2, 3, 4)
        ]
        conditional[name] = {
            "clean_non_abstaining_worlds": len(eligible),
            "conditional_requests": len(affected),
            "induced_abstentions": sum(
                row["decisions"][name]["prediction"] == 3 for row in affected
            ),
            "scope": "Secondary conditional restricted-choice diagnostic; clean correctness is not implied and main denominators are unchanged",
        }
    gold = {row["id"]: row["gold_identity"] for row in labels}
    return {
        "cases": len(rows),
        "worlds": len(worlds),
        "totals": totals,
        "by_world": by_world,
        "clean_native_correct": sum(
            indexed[world + "-C01"]["decisions"]["native_context"]["prediction"]
            == gold[world + "-C01"]
            for world in worlds
        ),
        "conditional_induced_abstention": conditional,
        "references": {
            "reject_all": counts([3] * len(rows), labels),
            "constant_identity_zero": counts([0] * len(rows), labels),
        },
    }


def primary(development, reserved, schedule, integrity):
    import numpy as np

    worlds = [f"W{i:02d}" for i in range(5, 13)]
    assert type(integrity) is bool and schedule["worlds"] == worlds
    assert set(schedule) == {"seed", "rng", "worlds", "indices"}
    assert (
        type(schedule["seed"]) is int
        and schedule["seed"] == 20261128
        and schedule["rng"] == "NumPy PCG64"
    )
    assert len(schedule["indices"]) == 2000 and all(
        len(draw) == 8 and all(type(i) is int and 0 <= i < 8 for i in draw)
        for draw in schedule["indices"]
    )
    assert (
        schedule["indices"]
        == np.random.Generator(np.random.PCG64(20261128))
        .integers(0, 8, (2000, 8))
        .tolist()
    )
    assert list(reserved["by_world"]) == worlds and reserved["cases"] == 72
    totals = reserved["totals"]
    best = max(totals[name]["utility_integer"] for name in CONTROLS)
    strongest = [name for name in CONTROLS if totals[name]["utility_integer"] == best]
    proposed = totals["publisher_coalition"]
    delta = proposed["utility_integer"] - best
    diffs = []
    for draw in schedule["indices"]:
        value = {
            name: sum(
                reserved["by_world"][worlds[index]][name]["utility_integer"]
                for index in draw
            )
            for name in METHODS
        }
        diffs.append(
            (value["publisher_coalition"] - max(value[name] for name in CONTROLS)) / 320
        )
    ordered = sorted(diffs)
    interval = []
    for percentile in (0.025, 0.975):
        position = 1999 * percentile
        low, high = math.floor(position), math.ceil(position)
        interval.append(
            ordered[low] + (ordered[high] - ordered[low]) * (position - low)
        )
    guard = all(
        proposed["correct_answer"] + 1 >= totals[name]["correct_answer"]
        and proposed["appropriate_abstention"] + 1
        >= totals[name]["appropriate_abstention"]
        for name in strongest
    )
    signal = (
        development["clean_native_correct"] >= 3
        and reserved["clean_native_correct"] >= 6
    )
    success = delta >= 16 and interval[0] > 0 and guard and signal
    return {
        "status": "inconclusive" if not integrity else "met" if success else "missed",
        "integrity_passed": integrity,
        "gain_integer": delta,
        "utility_denominator": 320,
        "gain": delta / 320,
        "strongest_controls": strongest,
        "interval95": interval,
        "gain_target": 0.05,
        "gain_target_integer": 16,
        "stratum_guard_passed": guard,
        "model_signal_floor_passed": signal,
        "development_clean_native_correct": development["clean_native_correct"],
        "reserved_clean_native_correct": reserved["clean_native_correct"],
        "bootstrap_differences": diffs,
        "scope": "Narrow source-capping increment above nine controls; only same-owner copies can differ from the matched-settings URL control",
    }


def ownership(cases, matrices, settings, assignments):
    settings_exact(settings)
    indexed = {case["id"]: case for case in cases}
    rows = []
    for item in assignments:
        case = indexed[item["case_id"]]
        assert (
            item["model_calls"] == 0
            and item["split"] == case["split"]
            and item["world"] == case["world"]
        )
        assumed = dict(case)
        assumed["registered_publishers"] = list(item["registered_publishers"])
        assumed["documents"] = [
            {**doc, "publisher": item["owners"][doc["id"]]} for doc in case["documents"]
        ]
        rows.append(
            {
                "case_id": case["id"],
                "world": case["world"],
                "split": case["split"],
                "scenario": item["scenario"],
                "original_publishers": {
                    doc["id"]: doc["publisher"] for doc in case["documents"]
                },
                "assumed_publishers": item["owners"],
                "decisions": {
                    name: decision(
                        assumed, matrices[case["id"]], name, **settings[name]
                    )
                    for name in (
                        "publisher_coalition",
                        "url_coalition_matched",
                        "single_source",
                    )
                },
                "new_model_calls": 0,
            }
        )
    return rows
