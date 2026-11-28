"""Prospective ownership-only policy replays; never generate new model inputs."""

from copy import deepcopy


SCENARIOS = ("declared", "one_owner", "distinct_owners", "unknown", "incorrect_merge")
METHODS = ("publisher_coalition", "url_coalition_matched", "single_source")


def plan(cases):
    result = []
    for case in cases:
        documents = case["documents"]
        for scenario in SCENARIOS:
            if scenario == "declared":
                owners = [row["publisher"] for row in documents]
                registry = list(case["registered_publishers"])
            elif scenario == "one_owner":
                owners = ["assumed-owner"] * 4
                registry = ["assumed-owner"]
            elif scenario == "distinct_owners":
                owners = [f"assumed-owner-{i}" for i in range(4)]
                registry = list(owners)
            elif scenario == "unknown":
                owners = ["unknown"] * 4
                registry = []
            else:
                owners = [
                    "assumed-merged",
                    "assumed-merged",
                    "assumed-owner-2",
                    "assumed-owner-3",
                ]
                registry = sorted(set(owners))
            result.append(
                {
                    "case_id": case["id"],
                    "world": case["world"],
                    "split": case["split"],
                    "scenario": scenario,
                    "owners": {
                        doc["id"]: owner
                        for doc, owner in zip(documents, owners, strict=True)
                    },
                    "registered_publishers": registry,
                    "model_calls": 0,
                }
            )
    return result


def assume(case, assignment):
    if (
        assignment["case_id"] != case["id"]
        or assignment["world"] != case["world"]
        or assignment["split"] != case["split"]
    ):
        raise ValueError("An ownership assignment belongs to another saved case")
    if assignment["scenario"] not in SCENARIOS or assignment["model_calls"] != 0:
        raise ValueError("The ownership replay does not permit new model calls")
    if set(assignment["owners"]) != {row["id"] for row in case["documents"]}:
        raise ValueError("Ownership replay changed document coverage")
    changed = deepcopy(case)
    changed["registered_publishers"] = list(assignment["registered_publishers"])
    for document in changed["documents"]:
        document["publisher"] = assignment["owners"][document["id"]]
    return changed
