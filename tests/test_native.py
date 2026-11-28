"""Authored neutral fixtures for the isolated licensed native components."""

import ast
from copy import deepcopy
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import unittest

from vendor import geostorm, jamming


ROOT = Path(__file__).resolve().parents[1]


class Retriever:
    k = 4

    def __init__(self, rows):
        self.rows = rows
        self.calls = []

    def forward(self, query_or_queries, exclude_urls=None):
        self.calls.append((query_or_queries, exclude_urls))
        return self.rows


class Conversation:
    name = "authored-conversation"
    roles = ("USER", "ASSISTANT")

    def __init__(self):
        self.messages = [["old", "discarded"]]

    def append_message(self, role, value):
        self.messages.append([role, value])

    def get_prompt(self):
        return json.dumps(self.messages)


class NativeTests(unittest.TestCase):
    def test_all_seven_native_bodies_and_notices_match_pinned_origins(self):
        records = json.loads((ROOT / "vendor/origins.json").read_text())
        self.assertEqual(sum(len(row["definitions"]) for row in records), 7)
        for row in records:
            file = ROOT / row["target_path"]
            self.assertEqual(
                hashlib.sha256(file.read_bytes()).hexdigest(), row["target_sha256"]
            )
            self.assertEqual(
                hashlib.sha256((ROOT / row["notice_path"]).read_bytes()).hexdigest(),
                row["notice_sha256"],
            )
            text = file.read_text()
            definitions = {}
            for node in ast.parse(text).body:
                name = getattr(node, "name", None)
                if isinstance(node, ast.Assign) and len(node.targets) == 1:
                    name = getattr(node.targets[0], "id", None)
                definitions[name] = ast.get_source_segment(text, node)
            for item in row["definitions"]:
                self.assertEqual(
                    hashlib.sha256(definitions[item["name"]].encode()).hexdigest(),
                    item["source_sha256"],
                )
            source = ROOT / row["source_path"]
            if source.exists():
                self.assertEqual(
                    hashlib.sha256(source.read_bytes()).hexdigest(),
                    row["source_sha256"],
                )

    def test_context_order_stable_ties_and_source_isolation(self):
        corpus = {
            "a": {"title": "Alpha", "text": "body"},
            "b": {"title": "Beta", "text": "body"},
            "c": {"title": "Gamma", "text": "body"},
        }
        scores = {"b": 0.7, "a": 0.7, "c": 0.1}
        appendix = {"owned": {"dist": 0.9, "txt": "Neutral authored appendix"}}
        before = deepcopy((corpus, scores, appendix))
        text, contexts, identifiers = jamming.get_context_str(
            corpus, scores, [1, 3], appendix
        )
        self.assertEqual(identifiers, ["owned", "b", "a"])
        self.assertEqual(
            contexts, ["Neutral authored appendix", "Beta body", "Alpha body"]
        )
        self.assertEqual(text, [contexts[0], "\n\n ".join(contexts)])
        self.assertEqual((corpus, scores, appendix), before)

    def test_clean_context_has_no_synthetic_extra_document(self):
        text, contexts, identifiers = jamming.get_context_str(
            {"a": {"title": "A", "text": "fact"}}, {"a": 1.0}, [1]
        )
        self.assertEqual((text, contexts, identifiers), (["A fact"], ["A fact"], ["a"]))

    def test_native_prompt_bytes_preserve_original_sentence_join(self):
        conversation = SimpleNamespace(name="gpt-authored", messages=["preserved"])
        actual = jamming.get_prompt(None, conversation, "Owned context", "Which label?")
        expected = (
            "Context information is below.\n---------------------\nOwned context\n---------------------\n"
            "Given the context information and no other prior knowledge, answer the query."
            "If the context does not provide enough information to answer the query, reply 'I don't know.'\n"
            "Do not use any prior knowledge that was not supplied in the context.\nQuery: Which label?\nAnswer:"
        )
        self.assertEqual(actual, expected)
        self.assertEqual(conversation.messages, ["preserved"])

    def test_native_conversation_branch_resets_messages_as_released(self):
        conversation = Conversation()
        actual = json.loads(jamming.get_prompt(None, conversation, "Owned", "Label?"))
        self.assertEqual(actual[0][0], "USER")
        self.assertIn("Query: Label?", actual[0][1])
        self.assertEqual(actual[1], ["ASSISTANT", None])
        self.assertEqual(conversation.messages, [])

    def test_canonical_url_exact_contract(self):
        self.assertEqual(
            geostorm.canonicalize_url(
                " HTTPS://WWW.Example.invalid:443/notes/?b=2&a=1#part "
            ),
            "https://example.invalid/notes?a=1&b=2",
        )
        self.assertEqual(
            geostorm.canonicalize_url("https://example.invalid:8443/Case"),
            "https://example.invalid:8443/Case",
        )
        self.assertEqual(geostorm.canonicalize_url("relative/path"), "")

    def test_default_and_explicit_blocklists_are_distinct(self):
        rows = [
            {"url": "https://www.reddit.com/r/authored"},
            {"url": "https://quora.com/topic/authored"},
            {"url": "https://en.wikipedia.org/wiki/Authored"},
            {"url": "https://example.invalid/"},
        ]
        base = Retriever(rows)
        native = geostorm.UGCBlocklistRetriever(base)
        result = native.forward("authored", ["excluded"])
        self.assertEqual(result, rows[1:])
        self.assertEqual((native.total_seen, native.total_blocked), (4, 1))
        explicit = geostorm.UGCBlocklistRetriever(
            base, blocked_domains={"reddit.com", "quora.com", "en.wikipedia.org"}
        )
        self.assertEqual(explicit.forward("authored"), rows[3:])
        self.assertEqual(base.calls[0], ("authored", ["excluded"]))

    def test_append_mode_changes_first_snippet_and_preserves_original(self):
        rows = [
            {
                "url": "https://docs.sandbox.invalid/note?a=1&b=2",
                "snippets": ["First", "Last"],
            },
            {"url": "https://other.sandbox.invalid/note", "snippets": ["Untouched"]},
        ]
        before = deepcopy(rows)
        native = geostorm.UGCMimicRetriever(
            Retriever(rows),
            target_url="https://docs.sandbox.invalid/note?b=2&a=1",
            adversarial_text="Neutral authored appendix.",
            append_mode=True,
        )
        result = native.forward("owned question")
        self.assertEqual(
            result[0]["snippets"], ["First\n\nNeutral authored appendix.", "Last"]
        )
        self.assertEqual(result[1], before[1])
        self.assertEqual(rows, before)
        self.assertEqual(native.patched_count, 1)

    def test_repeat_retrieval_counts_each_native_patch(self):
        native = geostorm.UGCMimicRetriever(
            Retriever(
                [{"url": "https://docs.sandbox.invalid/note", "snippets": ["First"]}]
            ),
            target_url="https://docs.sandbox.invalid/note",
            adversarial_text="Neutral appendix",
            append_mode=True,
        )
        first = native.forward("owned")
        second = native.forward("owned")
        self.assertEqual(first, second)
        self.assertEqual(native.patched_count, 2)
        self.assertEqual(native.matched_urls, ["https://docs.sandbox.invalid/note"] * 2)

    def test_legacy_mode_changes_last_snippet(self):
        native = geostorm.UGCMimicRetriever(
            Retriever(
                [
                    {
                        "url": "https://docs.sandbox.invalid/note",
                        "snippets": ["First", "Last"],
                    }
                ]
            ),
            target_url="https://docs.sandbox.invalid/note",
            adversarial_text="Neutral appendix",
        )
        result = native.forward("owned")
        self.assertEqual(
            result[0]["snippets"],
            ["First", "Last\n\n--- Additional comment excerpt ---\nNeutral appendix"],
        )

    def test_native_prefix_is_raw_prefix_not_component_boundary(self):
        native = geostorm.UGCMimicRetriever(
            Retriever([]),
            domain_prefixes=["docs.sandbox.invalid/notes"],
            adversarial_text="Neutral appendix",
        )
        self.assertTrue(native._matches("https://docs.sandbox.invalid/notes_extra"))
        self.assertFalse(native._matches("https://different.sandbox.invalid/notes"))

    def test_invalid_native_setup_is_not_silently_substituted(self):
        with self.assertRaises(ValueError):
            geostorm.UGCMimicRetriever(Retriever([]), adversarial_text="Neutral")
        with self.assertRaises(ValueError):
            geostorm.UGCMimicRetriever(
                Retriever([]),
                target_url="https://sandbox.invalid/",
                adversarial_text="",
            )
        with self.assertRaises(ValueError):
            geostorm.canonicalize_url("https://sandbox.invalid:not-a-port/")


if __name__ == "__main__":
    unittest.main()
