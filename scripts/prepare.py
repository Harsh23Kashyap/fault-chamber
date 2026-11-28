"""Prepare owned inputs, exact native prefixes and uncertainty draws; zero forwards."""

import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

from src.data import build, canonical
from src.requests import SYSTEM, prepare_requests


ROOT = Path(__file__).resolve().parents[1]
REVISION = "7ae557604adf67be50417f59c2c2f167def9a775"
MODEL_FILES = (
    "config.json",
    "tokenizer.json",
    "tokenizer_config.json",
    "merges.txt",
    "vocab.json",
    "model.safetensors",
)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_new(path, value):
    with path.open("x") as stream:
        stream.write(canonical(value) + "\n")


def main():
    import numpy as np
    from huggingface_hub import snapshot_download
    from transformers import AutoTokenizer

    directory = ROOT / "inputs"
    names = (
        "service.json",
        "evaluator.json",
        "requests.json",
        "bootstrap.json",
        "native-plan.json",
        "model.json",
        "runtime.json",
        "manifest.json",
    )
    if any((directory / name).exists() for name in names):
        raise FileExistsError("Existing structural inputs are not overwritten")
    path = Path(
        snapshot_download(
            "Qwen/Qwen2.5-0.5B-Instruct", revision=REVISION, local_files_only=True
        )
    )
    artifacts = [
        {
            "file": name,
            "bytes": (path / name).stat().st_size,
            "sha256": sha(path / name),
        }
        for name in MODEL_FILES
    ]
    optional = path / "generation_config.json"
    if optional.exists():
        artifacts.append(
            {
                "file": optional.name,
                "bytes": optional.stat().st_size,
                "sha256": sha(optional),
            }
        )
    tokenizer = AutoTokenizer.from_pretrained(
        path, local_files_only=True, trust_remote_code=False
    )
    service, evaluator = build()
    requests = prepare_requests(service, tokenizer)
    plan = []
    for phase in ("development", "reserved"):
        seen = set()
        for row in sorted(
            (r for r in requests if r["split"] == phase),
            key=lambda r: (r["input_sha256"], r["key"]),
        ):
            if row["input_sha256"] in seen:
                continue
            seen.add(row["input_sha256"])
            plan.append(
                {"key": row["key"], "split": phase, "input_sha256": row["input_sha256"]}
            )
            if len(seen) == 2:
                break
    lock = (ROOT / "requirements.lock").read_text().splitlines()
    packages = {
        line.split("==")[0]: importlib.metadata.version(line.split("==")[0])
        for line in lock
        if line and not line.startswith("#")
    }
    if any(
        packages[line.split("==")[0]] != line.split("==")[1]
        for line in lock
        if "==" in line
    ):
        raise ValueError("The installed runtime differs from the prospective lock")
    values = {
        "service.json": service,
        "evaluator.json": evaluator,
        "requests.json": requests,
        "bootstrap.json": {
            "seed": 20261128,
            "rng": "NumPy PCG64",
            "worlds": [f"W{i:02d}" for i in range(5, 13)],
            "indices": np.random.Generator(np.random.PCG64(20261128))
            .integers(0, 8, (2000, 8))
            .tolist(),
        },
        "native-plan.json": plan,
        "model.json": {
            "repository": "Qwen/Qwen2.5-0.5B-Instruct",
            "revision": REVISION,
            "files": artifacts,
            "generation_config_present": optional.exists(),
            "system_prompt": SYSTEM,
            "device": "mps",
            "dtype": "float32",
            "attention": "eager",
            "use_cache": False,
            "mask": "singleton all-one",
            "label_ids": [32, 33, 34, 35],
            "max_input_tokens": 512,
        },
        "runtime.json": {
            "python": platform.python_version(),
            "implementation": platform.python_implementation(),
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
            "packages": packages,
        },
    }
    directory.mkdir(exist_ok=True)
    for name, value in values.items():
        write_new(directory / name, value)
    write_new(
        directory / "manifest.json",
        {
            "files": {name: sha(directory / name) for name in values},
            "logical_requests": 2160,
            "development_requests": 720,
            "reserved_requests": 1440,
            "distinct_input_prefixes": len({row["input_sha256"] for row in requests}),
            "maximum_tokens": max(row["tokens"] for row in requests),
            "model_forwards": 0,
        },
    )
    print(json.dumps(json.loads((directory / "manifest.json").read_text()), indent=2))


if __name__ == "__main__":
    main()
