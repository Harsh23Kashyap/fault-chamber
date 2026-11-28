"""Authored saved-bank and scalar corruption fixtures; never a model run."""

from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts import check_math as independent
from scripts import check_results as audit
from scripts import recheck
from scripts import analyze as producer_cli
from scripts import run as native_cli
from src import analysis, policies
from src.evidence import read, sha, write_new


ROOT = Path(__file__).resolve().parents[1]
FREEZE = hashlib.sha256(b"authored seal\n").hexdigest()


def save(path, data):
    path.write_text(json.dumps(data, sort_keys=True, allow_nan=False) + "\n")


def measurement(request, index, bound):
    values = [0.1, 0.2, 0.3, 0.4]
    return {
        "logits": values,
        "tokens": request["tokens"],
        "native_call": index,
        "observed_calls": index,
        "actual_shape": [1, request["tokens"]],
        "actual_input_ids": request["input_ids"],
        "observed_input_sha256": request["input_sha256"],
        "mask": "singleton all-one",
        "use_cache": False,
        "runtime_sha256": bound["runtime_sha256"],
        "model_sha256": bound["model_sha256"],
        "elapsed_ms": 1.0,
        "vocabulary_size": 151936,
        "full_logsumexp": 12.0,
        "full_vocabulary_argmax": 35,
        "full_vocabulary_maximum": 0.4,
        "option_probability_mass": math.fsum(math.exp(x - 12) for x in values),
        "full_maximum_is_option": True,
    }


def make_bank(root, phase="development", gate=None):
    folder = root / f"results/{phase}"
    folder.mkdir(parents=True)
    bound = audit.bindings(root)
    requests = [r for r in read(root / "inputs/requests.json") if r["split"] == phase]
    write_new(
        folder / "started.json",
        {
            "utc": "authored",
            "split": phase,
            "pid": 1,
            "bindings": bound,
            "reserved_gate": gate,
            "logical_requests": len(requests),
        },
    )
    with (folder / "native.jsonl").open("x") as stream:
        for index, request in enumerate(requests, 1):
            meta = {key: request[key] for key in audit.META - {"freeze_sha256"}}
            meta["freeze_sha256"] = FREEZE
            for row in (
                {**meta, "event": "started", "utc": "authored"},
                {
                    **meta,
                    **measurement(request, index, bound),
                    "event": "finished",
                    "status": "ok",
                },
            ):
                stream.write(json.dumps(row, allow_nan=False) + "\n")
    completed = {
        "split": phase,
        "bindings": bound,
        "completed": len(requests),
        "attempted_calls": len(requests),
        "observed_calls": len(requests),
        "failure": None,
        "shared_machine_seconds": 0.1,
    }
    for name in ("attempt.json", "complete.json"):
        write_new(folder / name, completed)
    refresh_bank(root, phase)


def refresh_bank(root, phase):
    folder = root / f"results/{phase}"
    save(
        folder / "bank.json",
        {
            "complete": True,
            "split": phase,
            "bindings": audit.bindings(root),
            "logical_requests": audit.TOTAL[phase],
            "files": {
                f"results/{phase}/{name}": sha(folder / name)
                for name in (
                    "started.json",
                    "native.jsonl",
                    "attempt.json",
                    "complete.json",
                )
            },
        },
    )


class MockNative:
    """Authored adapter values, not model-produced evidence."""

    fail_setup = False
    mismatch = False

    def __init__(self, root):
        if self.fail_setup:
            raise RuntimeError("authored model-load failure")
        self.root = root
        self.calls = self.observed = 0
        self.last_attempt = None

    def measure(self, case, key):
        request = next(
            r for r in read(self.root / "inputs/requests.json") if r["key"] == key
        )
        self.calls += 1
        self.observed += 1
        output = measurement(request, self.calls, audit.bindings(self.root))
        if self.mismatch:
            output["logits"][0] += 1.0
        self.last_attempt = output
        return request, output

    def close(self):
        pass


class MockProduction(MockNative):
    fail_forward = False

    def score(self, request):
        self.calls += 1
        self.observed += 1
        self.last_attempt = {
            "status": "forward_started",
            "actual_input_ids": request["input_ids"],
            "attempted_calls": self.calls,
            "observed_calls": self.observed,
        }
        if self.fail_forward:
            raise RuntimeError("authored native forward failure")
        return measurement(request, self.calls, audit.bindings(self.root))


class BankTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "freeze.json").write_bytes(b"authored seal\n")
        shutil.copytree(ROOT / "inputs", self.root / "inputs")
        (self.root / "scripts").mkdir()
        (self.root / "src").mkdir()
        for name in native_cli.PREFLIGHT_FILES:
            shutil.copyfile(ROOT / name, self.root / name)
        self.seal = patch.object(audit, "seal", return_value=FREEZE)
        self.seal.start()
        make_bank(self.root)

    def tearDown(self):
        self.seal.stop()
        self.temp.cleanup()

    def rewrite_raw(self, mutation):
        path = self.root / "results/development/native.jsonl"
        rows = audit.json_lines(path)
        mutation(rows)
        path.write_text(
            "".join(json.dumps(row, allow_nan=False) + "\n" for row in rows)
        )
        refresh_bank(self.root, "development")

    def test_complete_authored_receipts_recount(self):
        records = audit.validate_bank(self.root, "development")
        self.assertEqual(len(records), 720)
        self.assertEqual(records[-1]["native_call"], 720)

    def test_actual_runner_mock_complete_and_nonoverwrite(self):
        shutil.rmtree(self.root / "results/development")
        with patch.object(native_cli, "verify_freeze", return_value=FREEZE):
            report = native_cli.perform(self.root, "development", MockProduction)
            self.assertTrue(report["complete"])
            self.assertEqual(len(audit.validate_bank(self.root, "development")), 720)
            with self.assertRaises(FileExistsError):
                native_cli.perform(self.root, "development", MockProduction)

    def test_runner_setup_and_forward_errors_retain_distinct_attempts(self):
        folder = self.root / "results/development"
        shutil.rmtree(folder)
        with (
            patch.object(native_cli, "verify_freeze", return_value=FREEZE),
            patch.object(MockProduction, "fail_setup", True),
        ):
            with self.assertRaises(RuntimeError):
                native_cli.perform(self.root, "development", MockProduction)
        attempt = read(folder / "attempt.json")
        self.assertEqual(attempt["attempted_calls"], 0)
        self.assertEqual(attempt["completed"], 0)
        self.assertEqual(attempt["failure"]["type"], "RuntimeError")
        self.assertFalse((folder / "native.jsonl").exists())
        preserved = folder.with_name("development-authored-setup-failure")
        folder.rename(preserved)
        with (
            patch.object(native_cli, "verify_freeze", return_value=FREEZE),
            patch.object(MockProduction, "fail_forward", True),
        ):
            with self.assertRaises(RuntimeError):
                native_cli.perform(self.root, "development", MockProduction)
        attempt = read(folder / "attempt.json")
        self.assertEqual(attempt["attempted_calls"], 1)
        self.assertEqual(attempt["observed_calls"], 1)
        self.assertEqual(attempt["completed"], 0)
        trace = audit.json_lines(folder / "native.jsonl")
        self.assertEqual(len(trace), 2)
        self.assertEqual(trace[1]["status"], "error")
        self.assertTrue(trace[1]["last_native_attempt"]["actual_input_ids"])
        self.assertFalse((folder / "bank.json").exists())

    def test_raw_input_shape_model_normalizer_and_counts_corruption_fail(self):
        changes = [
            ("tokens", True),
            ("native_call", 2),
            ("observed_calls", 0),
            ("actual_shape", [2, 1]),
            ("actual_input_ids", [1]),
            ("observed_input_sha256", "0" * 64),
            ("mask", "not recorded"),
            ("use_cache", True),
            ("runtime_sha256", "0" * 64),
            ("model_sha256", "0" * 64),
            ("vocabulary_size", 151935),
            ("full_logsumexp", 0.0),
            ("full_vocabulary_maximum", -1.0),
            ("full_vocabulary_argmax", 151936),
            ("full_maximum_is_option", False),
            ("option_probability_mass", 0.4),
            ("elapsed_ms", -1.0),
            ("status", "error"),
            ("split", "reserved"),
            ("rotation", 2),
            ("order", [1, 0, 2, 3]),
            ("key", "changed"),
        ]
        path = self.root / "results/development/native.jsonl"
        original = path.read_bytes()
        for key, value in changes:
            with self.subTest(key=key):
                path.write_bytes(original)
                self.rewrite_raw(lambda rows: rows[1].update({key: value}))
                with self.assertRaises(AssertionError):
                    audit.validate_bank(self.root, "development")

    def test_missing_duplicate_reordered_and_extra_receipts_fail(self):
        path = self.root / "results/development/native.jsonl"
        original = path.read_bytes()
        changes = [
            lambda rows: rows.pop(),
            lambda rows: rows.extend(rows[:2]),
            lambda rows: rows.__setitem__(slice(0, 4), rows[2:4] + rows[:2]),
        ]
        for mutate in changes:
            path.write_bytes(original)
            self.rewrite_raw(mutate)
            with self.assertRaises(AssertionError):
                audit.validate_bank(self.root, "development")

    def test_manifest_hash_and_error_cleanup_cannot_be_hidden(self):
        path = self.root / "results/development/attempt.json"
        original = path.read_bytes()
        value = read(path)
        value["observed_calls"] = 719
        save(path, value)
        with self.assertRaises(AssertionError):
            audit.validate_bank(self.root, "development")
        refresh_bank(self.root, "development")
        with self.assertRaises(AssertionError):
            audit.validate_bank(self.root, "development")
        path.write_bytes(original)
        refresh_bank(self.root, "development")
        write_new(
            self.root / "results/development/cleanup-error.json",
            {"type": "RuntimeError", "message": "authored"},
        )
        with self.assertRaises(AssertionError):
            audit.validate_bank(self.root, "development")

    def test_fixed_recheck_full_receipt_pass_and_nonoverwrite(self):
        with patch.object(recheck, "verify_freeze", return_value=FREEZE):
            report = recheck.perform(self.root, "development", MockNative)
            self.assertTrue(report["passed"])
            self.assertTrue(
                audit.validate_repeat(
                    self.root,
                    "development",
                    audit.validate_bank(self.root, "development"),
                )
            )
            with self.assertRaises(FileExistsError):
                recheck.perform(self.root, "development", MockNative)

    def test_native_mismatch_is_durable_before_comparison(self):
        with (
            patch.object(recheck, "verify_freeze", return_value=FREEZE),
            patch.object(MockNative, "mismatch", True),
        ):
            with self.assertRaises(AssertionError):
                recheck.perform(self.root, "development", MockNative)
        report = read(self.root / "results/development/native-recheck.json")
        self.assertFalse(report["passed"])
        self.assertIn("measured", report["records"][0])
        self.assertEqual(report["attempted_calls"], 1)
        trace = audit.json_lines(self.root / "results/development/native-recheck.jsonl")
        self.assertEqual(trace[1]["status"], "measured; comparison pending")
        self.assertEqual(trace[2]["status"], "failed")

    def test_native_setup_failure_has_receipt_and_no_fabricated_calls(self):
        with (
            patch.object(recheck, "verify_freeze", return_value=FREEZE),
            patch.object(MockNative, "fail_setup", True),
        ):
            with self.assertRaises(RuntimeError):
                recheck.perform(self.root, "development", MockNative)
        report = read(self.root / "results/development/native-recheck.json")
        self.assertFalse(report["passed"])
        self.assertEqual(report["records"], [])
        self.assertEqual(report["attempted_calls"], 0)
        self.assertEqual(len(report["planned_keys"]), 2)
        self.assertEqual(report["failure"]["type"], "RuntimeError")

    def test_native_report_pass_flag_cannot_replace_exact_raw_evidence(self):
        with patch.object(recheck, "verify_freeze", return_value=FREEZE):
            recheck.perform(self.root, "development", MockNative)
        path = self.root / "results/development/native-recheck.json"
        original = path.read_bytes()
        changes = [
            lambda r: r["bindings"].update(plan_sha256="0" * 64),
            lambda r: r["records"][0]["measured"].update(native_call=2),
            lambda r: r["planned_keys"].reverse(),
            lambda r: r.update(observed_calls=1),
            lambda r: r["records"][0]["request"].update(prefix="changed"),
        ]
        for mutate in changes:
            path.write_bytes(original)
            value = read(path)
            mutate(value)
            save(path, value)
            with self.assertRaises(AssertionError):
                audit.validate_repeat(
                    self.root,
                    "development",
                    audit.validate_bank(self.root, "development"),
                )

    def test_full_authored_development_commit_reserved_and_final_pipeline(self):
        for name in ("check_results.py", "check_math.py"):
            shutil.copyfile(ROOT / "scripts" / name, self.root / "scripts" / name)

        def git(*args):
            return (
                subprocess.check_output(
                    ["git", *args], cwd=self.root, stderr=subprocess.DEVNULL
                )
                .decode()
                .strip()
            )

        git("init", "-q")
        git("config", "user.name", "Authored Fixture")
        git("config", "user.email", "fixture@example.invalid")
        with (
            patch.object(recheck, "verify_freeze", return_value=FREEZE),
            patch.object(producer_cli, "verify_freeze", return_value=FREEZE),
            patch.object(audit, "inspect", return_value={"model_calls": 0}),
            patch.object(audit, "validate_preflight", return_value=True),
        ):
            recheck.perform(self.root, "development", MockNative)
            producer_cli.stage(self.root, "development")
            with self.assertRaises(subprocess.CalledProcessError):
                native_cli.reserved_gate(self.root, FREEZE)
            git("add", ".")
            git("commit", "-qm", "authored dev gate")
            gate = native_cli.reserved_gate(self.root, FREEZE)
            path = self.root / "results/development/choice.json"
            original = path.read_bytes()
            path.write_bytes(original + b" ")
            with self.assertRaises(ValueError):
                native_cli.reserved_gate(self.root, FREEZE)
            path.write_bytes(original)
            make_bank(self.root, "reserved", gate)
            recheck.perform(self.root, "reserved", MockNative)
            producer_cli.stage(self.root, "reserved")
            report = producer_cli.final(self.root)
            self.assertTrue(report["passed"])
            self.assertEqual(report["primary_status"], "missed")
            self.assertEqual(report["logical_study_calls"], 2160)
            self.assertEqual(report["ownership_policy_cells"], 1620)
            changed = read(self.root / "results/primary.json")
            changed["gain_integer"] += 1
            save(self.root / "results/primary.json", changed)
            with self.assertRaises(AssertionError):
                audit.validate_final(self.root)


class ScalarTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = read(ROOT / "inputs/service.json")
        cls.labels = read(ROOT / "inputs/evaluator.json")
        cls.requests = read(ROOT / "inputs/requests.json")
        cls.records = []
        for index, request in enumerate(cls.requests):
            # Authored deterministic position-varying logits: no trained model calls.
            cls.records.append(
                {
                    **request,
                    "logits": [
                        float(((index + 3) * (i + 1)) % 13) / 4 for i in range(4)
                    ],
                    "status": "ok",
                }
            )
        cls.bank = analysis.banks_from_records(cls.records)
        cls.matrices = {
            c["id"]: independent.views(c, cls.bank[c["id"]]) for c in cls.cases
        }
        cls.choice = policies.select(cls.cases[:36], cls.bank, cls.labels[:36])

    def test_all_candidates_methods_rows_and_counts_match_independently(self):
        expected = independent.choose(self.cases[:36], self.matrices, self.labels[:36])
        independent.check_selection(self.choice, expected)
        self.assertEqual(sum(len(rows) for rows in expected["candidates"].values()), 74)
        for start, end in ((0, 36), (36, 108)):
            actual = analysis.evaluate(
                self.cases[start:end], self.bank, self.choice["selected"]
            )
            expected = independent.evaluate(
                self.cases[start:end], self.matrices, self.choice["selected"]
            )
            independent.identical(actual, expected)
            for a, e in zip(actual, expected, strict=True):
                for name in independent.METHODS:
                    independent.check_decision(
                        a["decisions"][name], e["decisions"][name]
                    )
            independent.identical(
                analysis.summarize(actual, self.labels[start:end]),
                independent.summarize(expected, self.labels[start:end]),
            )

    def test_altered_selection_link_integer_threshold_and_count_rejected(self):
        expected = independent.choose(self.cases[:36], self.matrices, self.labels[:36])
        for mutate in (
            lambda r: r["matched_setting_link"].update(proposal="url_coalition"),
            lambda r: r["selected"]["url_coalition_matched"].update(threshold=0),
            lambda r: r["candidates"]["native_context"][0]["counts"].update(
                correct_answer=99
            ),
        ):
            value = deepcopy(self.choice)
            mutate(value)
            with self.assertRaises(AssertionError):
                independent.check_selection(value, expected)

    def test_quantization_convention_and_probability_boundary_are_exact(self):
        vector = [0.450000000049, 0.350000000051, 0.1499999999, 0.05]
        self.assertEqual(independent.vote(vector, 0.0, 0.1), 3)
        self.assertEqual(policies.top(vector, 0.0, 0.1), 3)
        self.assertEqual(independent.rounded(vector[0] - vector[1]), 0.1)
        with self.assertRaises(AssertionError):
            independent.check_decision(
                {"scores": [0.450000000051, 0.350000000049, 0.1499999999, 0.05]},
                {"scores": vector},
            )

    def test_ownership_1620_cells_match_without_altering_native_input(self):
        assignments = read(ROOT / "inputs/ownership-grid.json")
        expected = independent.ownership(
            self.cases, self.matrices, self.choice["selected"], assignments
        )
        actual = analysis.ownership_replay(
            self.cases, self.bank, self.choice["selected"], assignments
        )
        independent.identical(actual, expected)
        for a, e in zip(actual, expected, strict=True):
            for name in e["decisions"]:
                independent.check_decision(a["decisions"][name], e["decisions"][name])
        self.assertEqual(len(actual), 540)
        self.assertEqual(sum(len(row["decisions"]) for row in actual), 1620)
        self.assertTrue(all(row["new_model_calls"] == 0 for row in actual))

    def test_primary_bootstrap_floor_and_ninth_control_reconstructed(self):
        rows = independent.evaluate(self.cases, self.matrices, self.choice["selected"])
        dev = independent.summarize(rows[:36], self.labels[:36])
        reserved = independent.summarize(rows[36:], self.labels[36:])
        schedule = read(ROOT / "inputs/bootstrap.json")
        for integrity in (True, False):
            independent.identical(
                analysis.primary(dev, reserved, schedule, integrity_passed=integrity),
                independent.primary(dev, reserved, schedule, integrity),
            )
        for mutate in (
            lambda p: p["indices"].pop(),
            lambda p: p["indices"][0].__setitem__(0, False),
            lambda p: p["worlds"].reverse(),
        ):
            plan = deepcopy(schedule)
            mutate(plan)
            with self.assertRaises(AssertionError):
                independent.primary(dev, reserved, plan, True)


class SealTests(unittest.TestCase):
    def test_current_committed_freeze_and_input_bytes_are_both_required(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)

            def git(*args):
                return (
                    subprocess.check_output(
                        ["git", *args], cwd=root, stderr=subprocess.DEVNULL
                    )
                    .decode()
                    .strip()
                )

            git("init", "-q")
            git("config", "user.name", "Authored Fixture")
            git("config", "user.email", "fixture@example.invalid")
            for name in ("PROTOCOL.md", "SOURCE_COVERAGE.md", "requirements.lock"):
                (root / name).write_text("authored input\n")
            names = sorted(
                [
                    "PROTOCOL.md",
                    "SOURCE_COVERAGE.md",
                    "requirements.lock",
                    "scientific-files.json",
                ]
            )
            write_new(root / "scientific-files.json", names)
            git("add", ".")
            git("commit", "-qm", "authored input")
            write_new(
                root / "freeze.json",
                {
                    "state": "prospective; zero corpus model calls",
                    "input_commit": git("rev-parse", "HEAD"),
                    "files": {name: sha(root / name) for name in names},
                },
            )
            git("add", "freeze.json")
            git("commit", "-qm", "authored seal")
            self.assertEqual(audit.seal(root), sha(root / "freeze.json"))
            (root / "PROTOCOL.md").write_text("changed\n")
            with self.assertRaises(AssertionError):
                audit.seal(root)


if __name__ == "__main__":
    unittest.main()
