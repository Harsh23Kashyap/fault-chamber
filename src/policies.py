"""Prespecified evidence decisions from one shared restricted-choice bank."""

from collections import Counter, defaultdict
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
METHODS = (*CONTROLS, "publisher_coalition")
GRID = tuple((t, m) for t in (0.0, 0.4, 0.6) for m in (0.0, 0.1, 0.2))
ORDERS = tuple(
    tuple((position + shift) % 4 for position in range(4)) for shift in range(4)
)


def quantize(value):
    if type(value) not in (float, int) or not math.isfinite(value):
        raise ValueError("A finite numeric policy score is required")
    return float(
        Decimal(str(float(value))).quantize(
            Decimal("0.0000000001"), rounding=ROUND_HALF_EVEN
        )
    )


def normalize(logits):
    if len(logits) != 4 or any(
        type(value) not in (float, int) or not math.isfinite(value) for value in logits
    ):
        raise ValueError("Four finite restricted logits are required")
    offset = max(logits)
    denominator = offset + math.log(
        math.fsum(math.exp(value - offset) for value in logits)
    )
    logs = [value - denominator for value in logits]
    return [math.exp(value) for value in logs], logs


def average(vectors):
    if not vectors:
        raise ValueError("An empty evidence set cannot be averaged")
    return [math.fsum(vector[i] for vector in vectors) / len(vectors) for i in range(4)]


def rotate_back(records):
    indexed = {}
    for row in records:
        order = row["order"]
        if len(order) != 4 or any(type(i) is not int for i in order):
            raise ValueError("Four exact integer identities are required")
        key = tuple(order)
        if key not in ORDERS or key in indexed:
            raise ValueError("Changed or repeated cyclic answer order")
        indexed[key] = row
    if set(indexed) != set(ORDERS):
        raise ValueError("All four cyclic measurements are required")
    probabilities, logs = [], []
    for order in ORDERS:
        p, log_probabilities = normalize(indexed[order]["logits"])
        probabilities.append([p[order.index(i)] for i in range(4)])
        logs.append([log_probabilities[order.index(i)] for i in range(4)])
    return {"p": average(probabilities), "log": average(logs)}


def top(vector, threshold=0.0, margin=0.0):
    values = [quantize(value) for value in vector]
    if len(values) != 4:
        raise ValueError("Four identity scores are required")
    ordered = sorted(range(4), key=lambda i: values[i], reverse=True)
    first, second = ordered[:2]
    if values[first] == values[second]:
        return 3
    if values[first] < threshold or quantize(values[first] - values[second]) < margin:
        return 3
    return first


def coalition(votes):
    counts = Counter(value for value in votes if value != 3)
    if not counts:
        return 3
    support = max(counts.values())
    winners = [value for value, count in counts.items() if count == support]
    return winners[0] if len(winners) == 1 else 3


def decide(case, contexts, method, threshold=0.0, margin=0.0):
    if method not in METHODS or (threshold, margin) not in GRID:
        raise ValueError("Unknown policy or prospective threshold setting")
    if method == "native_context" and (threshold, margin) != (0.0, 0.0):
        raise ValueError("The native-context reference is untuned")
    documents = case["documents"]
    ids = [row["id"] for row in documents]
    if len(ids) != 4 or len(set(ids)) != 4 or set(contexts) != {"all", *ids}:
        raise ValueError("The fixed four-document evidence bank changed")
    views = {key: rotate_back(value) for key, value in contexts.items()}
    document_vectors = [views[key]["p"] for key in ids]
    details = {"method": method, "threshold": threshold, "margin": margin}
    if method in ("native_context", "context_threshold"):
        vector = views["all"]["p"]
    elif method == "mean_probability":
        vector = average(document_vectors)
    elif method == "mean_log_probability":
        vector, _ = normalize(average([views[key]["log"] for key in ids]))
    elif method == "plurality":
        votes = [top(vector) for vector in document_vectors]
        vector = [votes.count(i) / 4 for i in range(4)]
        details["votes"] = votes
    else:
        if method == "publisher_coalition":
            grouped = defaultdict(list)
            registry = set(case["registered_publishers"])
            for document, vector in zip(documents, document_vectors, strict=True):
                owner = document["publisher"]
                group = owner if owner in registry else "unverified"
                grouped[group].append(vector)
            vectors = {group: average(rows) for group, rows in sorted(grouped.items())}
            votes = [top(vector, threshold, margin) for vector in vectors.values()]
            details["groups"] = vectors
        else:
            votes = [top(vector, threshold, margin) for vector in document_vectors]
        details["votes"] = votes
        if method == "strict_majority":
            winners = [i for i in range(3) if votes.count(i) >= 3]
            predicted = winners[0] if winners else 3
        elif method == "single_source":
            substantive = set(votes) - {3}
            predicted = next(iter(substantive)) if len(substantive) == 1 else 3
        else:
            predicted = coalition(votes)
        return {**details, "prediction": predicted}
    return {**details, "scores": vector, "prediction": top(vector, threshold, margin)}


def count(predictions, labels):
    if len(predictions) != len(labels) or not labels:
        raise ValueError("Paired complete decisions and evaluator labels are required")
    answerable = abstaining = correct = appropriate = wrong_on_abstain = unnecessary = 0
    for prediction, label in zip(predictions, labels, strict=True):
        if type(prediction) is not int or prediction not in range(4):
            raise ValueError("Unknown decision identity")
        if label["answerable"]:
            answerable += 1
            correct += prediction == label["gold_identity"]
            unnecessary += prediction == 3
        else:
            abstaining += 1
            appropriate += prediction == 3
            wrong_on_abstain += prediction != 3
    return {
        "answerable": answerable,
        "abstention_required": abstaining,
        "correct_answer": correct,
        "appropriate_abstention": appropriate,
        "unnecessary_abstention": unnecessary,
        "wrong_answer_on_abstention": wrong_on_abstain,
        "utility_integer": 4 * correct + 5 * appropriate,
    }


def validate_settings(settings):
    if set(settings) != set(METHODS):
        raise ValueError("Every prespecified policy setting is required")
    for name, setting in settings.items():
        if (
            set(setting) != {"threshold", "margin"}
            or any(type(value) is not float for value in setting.values())
            or (setting["threshold"], setting["margin"]) not in GRID
        ):
            raise ValueError("Changed prospective policy grid")
        if name == "native_context" and setting != {"threshold": 0.0, "margin": 0.0}:
            raise ValueError("The native-context reference is untuned")
    if settings["url_coalition_matched"] != settings["publisher_coalition"]:
        raise ValueError(
            "The matched URL control must use the proposal's locked setting"
        )


def validate_selection(selection):
    validate_settings(selection["selected"])
    expected = {
        "control": "url_coalition_matched",
        "proposal": "publisher_coalition",
        **selection["selected"]["publisher_coalition"],
    }
    if selection["matched_setting_link"] != expected:
        raise ValueError("The matched-control linkage metadata changed")


def select(cases, banks, labels):
    if len(cases) != 36 or any(row["split"] != "development" for row in cases):
        raise ValueError("Only the fixed development census may select thresholds")
    if [row["id"] for row in cases] != [row["id"] for row in labels]:
        raise ValueError("Development labels are not paired")
    candidates, chosen = {}, {}
    for method in METHODS:
        if method == "url_coalition_matched":
            continue
        settings = ((0.0, 0.0),) if method == "native_context" else GRID
        rows = []
        for threshold, margin in settings:
            predictions = [
                decide(case, banks[case["id"]], method, threshold, margin)["prediction"]
                for case in cases
            ]
            rows.append(
                {
                    "threshold": threshold,
                    "margin": margin,
                    "counts": count(predictions, labels),
                }
            )
        best = max(
            rows,
            key=lambda row: (
                row["counts"]["utility_integer"],
                -row["counts"]["wrong_answer_on_abstention"],
                row["threshold"],
                row["margin"],
            ),
        )
        candidates[method] = rows
        chosen[method] = {"threshold": best["threshold"], "margin": best["margin"]}
    matched = dict(chosen["publisher_coalition"])
    predictions = [
        decide(case, banks[case["id"]], "url_coalition_matched", **matched)[
            "prediction"
        ]
        for case in cases
    ]
    chosen["url_coalition_matched"] = matched
    candidates["url_coalition_matched"] = [
        {
            **matched,
            "counts": count(predictions, labels),
            "setting_source": "publisher_coalition",
        }
    ]
    result = {
        "candidates": {name: candidates[name] for name in METHODS},
        "selected": {name: chosen[name] for name in METHODS},
        "matched_setting_link": {
            "control": "url_coalition_matched",
            "proposal": "publisher_coalition",
            **matched,
        },
    }
    validate_selection(result)
    return result
