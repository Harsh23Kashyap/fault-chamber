"""Build only from the completed, independently checked recorded study."""

import html
from html.parser import HTMLParser
import json
import math
from pathlib import Path
import re
import shutil

from scripts.check_results import seal, validate_phase
from scripts import check_math as scalar
from scripts.check_inputs import reconstruct_ownership
from src.analysis import banks_from_records
from src.evidence import loads, read, sha
from src.policies import CONTROLS, METHODS, normalize, rotate_back, top


ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/Harsh23Kashyap/fault-chamber"
ESC = html.escape


class IdentityAudit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []

    def handle_starttag(self, tag, attributes):
        self.ids.extend(value for name, value in attributes if name == "id")


def load_recorded():
    frozen = seal(ROOT)
    proof = read(ROOT / "results/validation.json")
    assert proof["passed"] is True and proof["freeze_sha256"] == frozen
    assert (
        proof["logical_study_calls"] == 2160 and proof["ownership_policy_cells"] == 1620
    )
    for name, expected in proof["bindings"].items():
        assert sha(ROOT / name) == expected
    records = []
    decisions = {}
    for phase in ("development", "reserved"):
        # Public builds recount saved evidence. Full token/native reconstruction
        # was performed locally and its exact report is retained in the seal chain.
        assert validate_phase(ROOT, phase, reconstruct=False) == read(
            ROOT / f"results/{phase}/validation.json"
        )
        records.extend(
            row
            for line in (ROOT / f"results/{phase}/native.jsonl")
            .read_text()
            .splitlines()
            if (row := loads(line))["event"] == "finished"
        )
        decisions.update(
            {
                row["id"]: row["decisions"]
                for row in read(ROOT / f"results/{phase}/decisions.json")
            }
        )
    bank = banks_from_records(records)
    labels = {row["id"]: row for row in read(ROOT / "inputs/evaluator.json")}
    cases = []
    for case in read(ROOT / "inputs/service.json"):
        case = dict(case)
        case["label"] = labels[case["id"]]
        case["world_name"] = (
            case["question"].rsplit("the fictional ", 1)[1].removesuffix("?")
        )
        case["decisions"] = decisions[case["id"]]
        case["views"] = {
            key: rotate_back(rows) for key, rows in bank[case["id"]].items()
        }
        setting = case["decisions"]["publisher_coalition"]
        case["document_votes"] = [
            top(case["views"][doc["id"]]["p"], setting["threshold"], setting["margin"])
            for doc in case["documents"]
        ]
        case["rotations"] = []
        for row in sorted(bank[case["id"]]["all"], key=lambda r: r["rotation"]):
            probabilities, _ = normalize(row["logits"])
            case["rotations"].append(
                {
                    "rotation": row["rotation"],
                    "probabilities": [
                        probabilities[row["order"].index(i)] for i in range(4)
                    ],
                }
            )
        cases.append(case)
    ownership = read(ROOT / "results/ownership.json")
    # Delivery also recounts the final scalar endpoints, without loading weights
    # or pretending to repeat the original local tokenizer/native measurements.
    cases_by_id = {case["id"]: case for case in cases}
    matrices = {key: scalar.views(case, bank[key]) for key, case in cases_by_id.items()}
    grid = read(ROOT / "inputs/ownership-grid.json")
    assert grid == reconstruct_ownership(cases)
    expected_ownership = scalar.ownership(
        cases,
        matrices,
        read(ROOT / "results/development/choice.json")["selected"],
        grid,
    )
    scalar.identical(ownership, expected_ownership)
    for actual, expected in zip(ownership, expected_ownership, strict=True):
        for method in expected["decisions"]:
            scalar.check_decision(
                actual["decisions"][method], expected["decisions"][method]
            )
    expected_primary = scalar.primary(
        read(ROOT / "results/development/summary.json"),
        read(ROOT / "results/reserved/summary.json"),
        read(ROOT / "inputs/bootstrap.json"),
        True,
    )
    scalar.identical(read(ROOT / "results/primary.json"), expected_primary)
    assert proof["primary_status"] == expected_primary["status"]
    scalar.identical(
        read(ROOT / "results/cost.json"),
        {
            "logical_study_calls": 2160,
            "observed_study_forwards": 2160,
            "study_input_tokens": sum(row["tokens"] for row in records),
            "shared_machine_native_ms": math.fsum(row["elapsed_ms"] for row in records),
            "fixed_validation_calls": 4,
            "authored_preflight_calls": 4,
            "context_calls_per_case": 4,
            "document_calls_per_case": 16,
            "ownership_policy_cells": 1620,
            "ownership_additional_calls": 0,
            "scope": "Shared-bank descriptive costs; no isolated runtime or deployment speedup comparison",
        },
    )
    for row in ownership:
        row["decisions"] = {
            name: {"prediction": value["prediction"]}
            for name, value in row["decisions"].items()
        }
        del row["original_publishers"]
    for case in cases:
        case["views"] = {
            name: {"p": value["p"]} for name, value in case["views"].items()
        }
        case["decisions"] = {
            name: {
                key: value[key]
                for key in (
                    ("method", "threshold", "margin", "prediction", "groups", "votes")
                    if name == "publisher_coalition"
                    else ("method", "threshold", "margin", "prediction")
                )
            }
            for name, value in case["decisions"].items()
        }
    return {
        "freeze": frozen,
        "validation": proof,
        "methods": list(METHODS),
        "controls": list(CONTROLS),
        "cases": cases,
        "reserved": read(ROOT / "results/reserved/summary.json"),
        "development": read(ROOT / "results/development/summary.json"),
        "primary": read(ROOT / "results/primary.json"),
        "ownership": ownership,
        "cost": read(ROOT / "results/cost.json"),
    }


def route(case):
    """Actual first-case geometry also renders before the interaction script."""
    decision = case["decisions"]["publisher_coalition"]
    groups = list(decision["groups"])

    def choice(identity):
        return "Abstain" if identity == 3 else case["choices"][identity]

    svg = [
        '<svg class="route-svg" viewBox="0 0 800 310" aria-hidden="true"><path class="guide" d="M0 112H800M0 224H800"/>'
    ]
    for index, doc in enumerate(case["documents"]):
        x = 88 + index * 208
        destination = 800 / (len(groups) + 1) * (groups.index(doc["publisher"]) + 1)
        svg.append(
            f'<g class="route-document"><rect class="sheet" x="{x - 66}" y="20" width="132" height="64" rx="8"/><text x="{x}" y="47" text-anchor="middle">Passage {index + 1}</text><text x="{x}" y="69" text-anchor="middle">{ESC(choice(case["document_votes"][index]))}</text></g><path class="path route-path" d="M{x} 84C{x} 126 {destination} 116 {destination} 158" data-x="{x}" data-destination="{destination}"/><circle class="moving-dot" cx="0" cy="0" r="4" opacity="0" data-x="{x}" data-destination="{destination}"/>'
        )
    for index in range(len(groups)):
        x = 800 / (len(groups) + 1) * (index + 1)
        svg.append(
            f'<g class="route-group"><rect class="sheet" x="{x - 72}" y="158" width="144" height="58" rx="8"/><text x="{x}" y="181" text-anchor="middle">Source {index + 1}</text><text x="{x}" y="203" text-anchor="middle">{ESC(choice(decision["votes"][index]))}</text></g><path class="path" d="M{x} 216C{x} 248 400 236 400 266"/>'
        )
    svg.append(
        f'<g class="route-result"><rect class="sheet" x="294" y="266" width="212" height="40" rx="8"/><text x="400" y="292" text-anchor="middle">{ESC(choice(decision["prediction"]))}</text></g></svg>'
    )
    return "".join(svg)


def build():
    data = load_recorded()
    primary = data["primary"]
    assert (
        primary["status"] == "missed"
    )  # This release reports the recorded negative result.
    first = next(case for case in data["cases"] if case["split"] == "reserved")
    assert first["id"] == "W05-C01"
    for item in read(ROOT / "website/fonts/manifest.json"):
        assert sha(ROOT / "website/fonts" / item["file"]) == item["sha256"]
    data_json = (
        json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        .replace("<", "\\u003c")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )
    prediction = first["decisions"]["publisher_coalition"]["prediction"]
    choice = first["choices"][prediction] if prediction != 3 else "Abstain"
    caption = f"Publisher coalition: {len(first['decisions']['publisher_coalition']['groups'])} declared source groups produce {choice}. This path always shows the publisher rule at its locked threshold; the separate rule readout below can compare every control."
    replacements = {
        "STYLE": (ROOT / "website/style.css").read_text(),
        "APP": (ROOT / "website/app.js").read_text(),
        "EDITOR": (ROOT / "website/editor.html").read_text(),
        "DATA": data_json,
        "REPO": REPO,
        "RESULT_TITLE": "The simpler control did better",
        "RESULT_EXPLANATION": "Both rules answered 40/40 answerable cases correctly. Publisher grouping abstained appropriately on 22/32 other cases; the single-source control managed 29/32. The proposal missed its target.",
        "GAIN": f"{primary['gain'] * 100:.2f} pp",
        "INTERVAL": f"{primary['interval95'][0] * 100:.2f} to {primary['interval95'][1] * 100:.2f} pp",
        "CLEAN": f"{primary['reserved_clean_native_correct']} / 8 correct",
        "INITIAL_META": ESC(
            f"{first['id']} / {first['split']} / {first['world_name']}"
        ),
        "INITIAL_QUESTION": ESC(first["question"]),
        "INITIAL_STATUS": ESC(
            f"Evidence contract: answer {first['choices'][first['label']['gold_identity']]}. Publisher coalition: {choice}. Matches this case’s contract."
        ),
        "INITIAL_ROUTE": route(first),
        "INITIAL_CAPTION": ESC(caption),
    }
    output = (ROOT / "website/template.html").read_text()
    for key, value in replacements.items():
        output = output.replace("@@" + key + "@@", value)
    assert not re.search(r"@@[A-Z_]+@@", output)
    identity = IdentityAudit()
    identity.feed(output)
    assert identity.ids.count("ui-page-styles") == 1
    assert len(identity.ids) == len(set(identity.ids))
    destination = ROOT / "website/dist"
    destination.mkdir(exist_ok=True)
    (destination / "index.html").write_text(output)
    shutil.copytree(ROOT / "website/fonts", destination / "fonts", dirs_exist_ok=True)
    shutil.copyfile(ROOT / "website/icon.svg", destination / "icon.svg")
    (destination / ".nojekyll").write_text("")
    print(
        {
            "built": True,
            "cases": len(data["cases"]),
            "ownership_cells": 1620,
            "html_bytes": len(output.encode()),
            "scope": "saved-output recount; the bound complete local input/native proof remains separate",
            "freeze": data["freeze"],
        }
    )


if __name__ == "__main__":
    build()
