"""Isolate licensed pure native bodies without importing their network clients."""

import ast
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CENTRAL = "53ecb00139a96f3c3feaa143c0fa18b3b7d95079"
SUPPORT = "35df1a1cf60077c356295e26f27d485c8a56019c"


def sha(value):
    return hashlib.sha256(value).hexdigest()


def isolate(source, names):
    text = source.read_text()
    selected = {}
    for node in ast.parse(text).body:
        name = getattr(node, "name", None)
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            name = getattr(node.targets[0], "id", None)
        if name in names:
            if name in selected:
                raise ValueError("Repeated selected native definition")
            selected[name] = {
                "name": name,
                "line": node.lineno,
                "end_line": node.end_lineno,
                "source": ast.get_source_segment(text, node),
            }
    if set(selected) != set(names):
        raise ValueError("A pinned native definition is absent")
    return [selected[name] for name in names]


def main():
    destination = ROOT / "vendor"
    names = (
        "jamming.py",
        "geostorm.py",
        "LICENSE-jamming.txt",
        "LICENSE-geostorm.txt",
        "origins.json",
    )
    if any((destination / name).exists() for name in names):
        raise FileExistsError("Existing native copies are not overwritten")
    specifications = [
        {
            "repository": "https://github.com/avitalsh/jamming_attack",
            "revision": CENTRAL,
            "source": ROOT / f"source/jamming_attack-{CENTRAL}/jamming_utils.py",
            "license": ROOT / f"source/jamming_attack-{CENTRAL}/LICENSE",
            "target": "jamming.py",
            "notice": "LICENSE-jamming.txt",
            "imports": "import copy\n",
            "names": ("get_context_str", "get_prompt"),
        },
        {
            "repository": "https://github.com/Tingwei-Zhang/geo_storm",
            "revision": SUPPORT,
            "source": ROOT
            / f"source/geo_storm-read-only-{SUPPORT}/examples/batch/_injector.py",
            "license": ROOT / f"source/geo_storm-read-only-{SUPPORT}/LICENSE",
            "target": "geostorm.py",
            "notice": "LICENSE-geostorm.txt",
            "imports": "from __future__ import annotations\nfrom typing import Any\nfrom urllib.parse import parse_qsl, urlencode, urlparse, urlunparse\n",
            "names": (
                "canonicalize_url",
                "extract_domain_prefix",
                "UGC_DOMAINS",
                "UGCBlocklistRetriever",
                "UGCMimicRetriever",
            ),
        },
    ]
    destination.mkdir(exist_ok=True)
    origins = []
    for spec in specifications:
        fragments = isolate(spec["source"], spec["names"])
        header = (
            f'"""Exact selected MIT native bodies; source and byte mapping: origins.json.\n'
            f"Copyright retained in {spec['notice']}. Imports isolated; no provider client loaded.\n"
            '"""\n\n'
        )
        content = (
            header
            + spec["imports"]
            + "\n\n"
            + "\n\n\n".join(row["source"] for row in fragments)
            + "\n"
        )
        with (destination / spec["target"]).open("x") as stream:
            stream.write(content)
        with (destination / spec["notice"]).open("xb") as stream:
            stream.write(spec["license"].read_bytes())
        origins.append(
            {
                "repository": spec["repository"],
                "revision": spec["revision"],
                "source_path": str(spec["source"].relative_to(ROOT)),
                "source_sha256": sha(spec["source"].read_bytes()),
                "target_path": "vendor/" + spec["target"],
                "target_sha256": sha((destination / spec["target"]).read_bytes()),
                "notice_path": "vendor/" + spec["notice"],
                "notice_sha256": sha(spec["license"].read_bytes()),
                "changes": "Original definition bodies unchanged; only import isolation and an attribution header added",
                "definitions": [
                    {key: value for key, value in row.items() if key != "source"}
                    | {"source_sha256": sha(row["source"].encode())}
                    for row in fragments
                ],
            }
        )
    with (destination / "origins.json").open("x") as stream:
        json.dump(origins, stream, indent=2)
        stream.write("\n")
    print(
        json.dumps(
            {
                "native_modules": len(origins),
                "native_definitions": sum(len(row["definitions"]) for row in origins),
                "model_calls": 0,
            }
        )
    )


if __name__ == "__main__":
    main()
