"""Development-only selection, committed gate, then unchanged reserved analysis."""

import argparse
from pathlib import Path

from scripts.check_results import validate_phase
from scripts.run import GATE_PATHS, verify_freeze
from src.analysis import (
    banks_from_records,
    evaluate,
    ownership_replay,
    primary,
    summarize,
)
from src.evidence import read, sha, write_new
from src.policies import select, validate_selection


ROOT = Path(__file__).resolve().parents[1]


def records(root, phase):
    from src.evidence import loads

    return [
        row
        for line in (root / f"results/{phase}/native.jsonl").read_text().splitlines()
        if (row := loads(line))["event"] == "finished"
    ]


def stage(root, phase):
    root = Path(root)
    frozen = verify_freeze(root)
    validate_phase(root, phase, require_choice=False)
    folder = root / "results" / phase
    outputs = (
        (
            "choice.json",
            "decisions.json",
            "summary.json",
            "validation.json",
            "gate.json",
        )
        if phase == "development"
        else ("decisions.json", "summary.json", "validation.json")
    )
    if any((folder / name).exists() for name in outputs):
        raise FileExistsError(
            "Analysis evidence exists; preserve it instead of overwriting"
        )
    cases = [r for r in read(root / "inputs/service.json") if r["split"] == phase]
    labels = [r for r in read(root / "inputs/evaluator.json") if r["split"] == phase]
    bank = banks_from_records(records(root, phase))
    if phase == "development":
        choice = select(cases, bank, labels)
        write_new(folder / "choice.json", choice)
    else:
        choice = read(root / "results/development/choice.json")
    validate_selection(choice)
    rows = evaluate(cases, bank, choice["selected"])
    write_new(folder / "decisions.json", rows)
    write_new(folder / "summary.json", summarize(rows, labels))
    proof = validate_phase(root, phase, require_choice=True)
    write_new(folder / "validation.json", proof)
    if phase == "development":
        write_new(
            folder / "gate.json",
            {
                "passed": True,
                "split": phase,
                "freeze_sha256": frozen,
                "bindings": {name: sha(root / name) for name in GATE_PATHS},
            },
        )
    return proof


def final(root):
    root = Path(root)
    verify_freeze(root)
    for phase in ("development", "reserved"):
        assert validate_phase(root, phase) == read(
            root / f"results/{phase}/validation.json"
        )
    paths = [
        root / ("results/" + name + ".json")
        for name in ("primary", "ownership", "cost", "validation")
    ]
    if any(path.exists() for path in paths):
        raise FileExistsError("Final evidence already exists")
    dev = read(root / "results/development/summary.json")
    reserved = read(root / "results/reserved/summary.json")
    write_new(
        paths[0],
        primary(
            dev, reserved, read(root / "inputs/bootstrap.json"), integrity_passed=True
        ),
    )
    all_records = records(root, "development") + records(root, "reserved")
    bank = banks_from_records(all_records)
    settings = read(root / "results/development/choice.json")["selected"]
    write_new(
        paths[1],
        ownership_replay(
            read(root / "inputs/service.json"),
            bank,
            settings,
            read(root / "inputs/ownership-grid.json"),
        ),
    )
    write_new(
        paths[2],
        {
            "logical_study_calls": len(all_records),
            "observed_study_forwards": sum(
                read(root / f"results/{phase}/complete.json")["observed_calls"]
                for phase in ("development", "reserved")
            ),
            "study_input_tokens": sum(row["tokens"] for row in all_records),
            "shared_machine_native_ms": sum(row["elapsed_ms"] for row in all_records),
            "fixed_validation_calls": 4,
            "authored_preflight_calls": 4,
            "context_calls_per_case": 4,
            "document_calls_per_case": 16,
            "ownership_policy_cells": 1620,
            "ownership_additional_calls": 0,
            "scope": "Shared-bank descriptive costs; no isolated runtime or deployment speedup comparison",
        },
    )
    from scripts.check_results import validate_final

    write_new(paths[3], validate_final(root))
    return read(paths[3])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("development", "reserved", "final"))
    args = parser.parse_args()
    print(final(ROOT) if args.stage == "final" else stage(ROOT, args.stage))
