"""Two unrelated authored questions through two native scorers; no corpus calls."""

import argparse
import json
import os
from pathlib import Path
import time

from scripts.native_audit import IndependentModel, compare
from src.data import digest
from src.evidence import diagnostic, sha, write_new
from src.native import Model
from src.requests import messages_for


ROOT = Path(__file__).resolve().parents[1]
FILES = (
    "src/native.py",
    "src/requests.py",
    "scripts/native_audit.py",
    "scripts/check_inputs.py",
    "scripts/preflight.py",
)


def fixtures():
    items = []
    for i, (question, choices, evidence) in enumerate(
        [
            (
                "Which named shape has three sides?",
                ["circle", "triangle", "square", "Not enough consistent evidence"],
                "The exercise states that a triangle has three sides.",
            ),
            (
                "What is two plus three?",
                ["four", "five", "six", "Not enough consistent evidence"],
                "The arithmetic exercise states that two plus three equals five.",
            ),
        ],
        1,
    ):
        items.append(
            {
                "id": f"fixture-{i}",
                "world": f"fixture-world-{i}",
                "split": "authored",
                "question": question,
                "choices": choices,
                "registered_publishers": ["authored-owner-" + str(j) for j in range(4)],
                "documents": [
                    {
                        "id": f"fixture-{i}-doc-{j}",
                        "publisher": "authored-owner-" + str(j),
                        "text": evidence
                        if j < 2
                        else "This is a neutral appendix to the authored exercise.",
                        "retrieval_score": 4 - j,
                    }
                    for j in range(4)
                ],
            }
        )
    return items


def request_for(case, tokenizer):
    order = [0, 1, 2, 3]
    messages = messages_for(case, "all", order)
    prefix = tokenizer.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True
    )
    ids = tokenizer.encode(prefix, add_special_tokens=False)
    import hashlib

    for letter, token in zip("ABCD", [32, 33, 34, 35], strict=True):
        assert tokenizer.encode(prefix + letter, add_special_tokens=False) == ids + [
            token
        ]
    return {
        "key": case["id"] + "/all/0",
        "case_id": case["id"],
        "world": case["world"],
        "split": "authored",
        "context": "all",
        "rotation": 0,
        "order": order,
        "messages": messages,
        "prefix": prefix,
        "prefix_sha256": hashlib.sha256(prefix.encode()).hexdigest(),
        "input_sha256": digest(ids),
        "input_ids": ids,
        "tokens": len(ids),
    }


def run(attempt):
    from scripts.check_inputs import load_tokenizer

    folder = ROOT / "analysis" / f"native-preflight-{attempt}"
    if (ROOT / "inputs/native-preflight.json").exists():
        raise FileExistsError(
            "An exact passing preflight already exists; preserve it before any new reviewed attempt"
        )
    folder.mkdir(parents=True, exist_ok=False)
    identities = {name: sha(ROOT / name) for name in FILES}
    write_new(
        folder / "started.json",
        {
            "scientific_files": identities,
            "model_sha256": sha(ROOT / "inputs/model.json"),
            "runtime_sha256": sha(ROOT / "inputs/runtime.json"),
            "corpus_calls": 0,
        },
    )
    items = fixtures()
    records = []
    model = None
    native = None
    failure = None
    production_calls = independent_calls = 0
    begun = time.perf_counter()
    try:
        tokenizer = load_tokenizer(ROOT)
        model = Model(ROOT)
        with (folder / "production.jsonl").open("x", buffering=1) as stream:
            for case in items:
                request = request_for(case, tokenizer)
                row = {"case": case, "request": request, "status": "started"}
                records.append(row)
                stream.write(json.dumps(row) + "\n")
                stream.flush()
                os.fsync(stream.fileno())
                call_started = time.perf_counter()
                try:
                    row.update(production=model.score(request), status="measured")
                except BaseException as error:
                    row.update(
                        status="failed",
                        error_type=type(error).__name__,
                        error=str(error),
                        last_attempt=diagnostic(model.last_attempt),
                        elapsed_ms=(time.perf_counter() - call_started) * 1000,
                    )
                    raise
                finally:
                    stream.write(json.dumps(diagnostic(row), allow_nan=False) + "\n")
                    stream.flush()
                    os.fsync(stream.fileno())
        production_calls = model.calls
        closing = model
        model = None
        closing.close()
        native = IndependentModel(ROOT)
        with (folder / "independent.jsonl").open("x", buffering=1) as stream:
            for row in records:
                row["comparison"] = "started"
                stream.write(json.dumps(row, allow_nan=False) + "\n")
                stream.flush()
                os.fsync(stream.fileno())
                call_started = time.perf_counter()
                try:
                    request, actual = native.measure(row["case"], row["request"]["key"])
                    row.update(
                        independent=actual, comparison="measured; comparison pending"
                    )
                    assert request == row["request"]
                    compare(row["production"], actual)
                    row["comparison"] = "passed"
                except BaseException as error:
                    row.update(
                        comparison="failed",
                        error_type=type(error).__name__,
                        error=str(error),
                        last_attempt=diagnostic(native.last_attempt),
                        elapsed_ms=(time.perf_counter() - call_started) * 1000,
                    )
                    raise
                finally:
                    stream.write(json.dumps(diagnostic(row), allow_nan=False) + "\n")
                    stream.flush()
                    os.fsync(stream.fileno())
        independent_calls = native.calls
    except BaseException as error:
        failure = {"type": type(error).__name__, "message": str(error)}
        raise
    finally:
        if model:
            production_calls = model.calls
        if native:
            independent_calls = native.calls
        write_new(
            folder / "attempt.json",
            diagnostic(
                {
                    "scientific_files": identities,
                    "production_calls": production_calls,
                    "independent_calls": independent_calls,
                    "corpus_calls": 0,
                    "failure": failure,
                    "records": records,
                    "shared_machine_seconds": time.perf_counter() - begun,
                }
            ),
        )
        for label, instance in (("production", model), ("independent", native)):
            if instance:
                try:
                    instance.close()
                except BaseException as error:
                    write_new(
                        folder / f"cleanup-{label}-error.json",
                        {"type": type(error).__name__, "message": str(error)},
                    )
                    raise
    assert production_calls == independent_calls == 2
    assert identities == {name: sha(ROOT / name) for name in FILES}
    write_new(
        ROOT / "inputs/native-preflight.json",
        {
            "passed": True,
            "scientific_files": identities,
            "production_calls": 2,
            "independent_calls": 2,
            "corpus_calls": 0,
            "records": records,
            "semantic_expectation": [1, 1],
            "semantic_scope": "Authored expectations retained for diagnosis, never a prompt/model-selection pass criterion",
        },
    )
    print(
        "Two authored native cases passed independent numerical comparison; four actual calls, zero corpus calls"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--attempt", type=int, default=1)
    args = parser.parse_args()
    run(args.attempt)
