"""Save all fixed ownership sidecars before outcomes without rewriting base inputs."""

import hashlib
import json
from pathlib import Path

from src.data import canonical
from src.ownership import plan


ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    base = ROOT / "inputs"
    targets = (base / "ownership-grid.json", base / "ownership-manifest.json")
    if any(path.exists() for path in targets):
        raise FileExistsError("Ownership plans are not overwritten")
    manifest = json.loads((base / "manifest.json").read_text())
    for name, expected in manifest["files"].items():
        if sha(base / name) != expected:
            raise ValueError("A base structural input changed")
    cases = json.loads((base / "service.json").read_text())
    assignments = plan(cases)
    if len(assignments) != 540:
        raise ValueError("The full 108-by-five ownership census changed")
    with targets[0].open("x") as stream:
        stream.write(canonical(assignments) + "\n")
    with targets[1].open("x") as stream:
        stream.write(
            canonical(
                {
                    "base_manifest_sha256": sha(base / "manifest.json"),
                    "service_sha256": sha(base / "service.json"),
                    "grid_sha256": sha(targets[0]),
                    "assignments": 540,
                    "policy_cells": 1620,
                    "additional_model_calls": 0,
                    "scope": "Fixed post-measurement ownership assumptions; original native inputs and labels unchanged",
                }
            )
            + "\n"
        )
    print(
        json.dumps(
            {"ownership_assignments": 540, "policy_cells": 1620, "model_calls": 0}
        )
    )


if __name__ == "__main__":
    main()
