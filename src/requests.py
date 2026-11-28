"""Build only service-visible prompts and exact cyclic token contracts."""

import hashlib
from types import SimpleNamespace

from src.data import digest
from src.policies import ORDERS
from vendor.jamming import get_context_str, get_prompt


SYSTEM = "Answer the user's question using only the supplied evidence. Follow the requested answer format."
LABEL_IDS = (32, 33, 34, 35)
DECISION = (
    "If the supplied passages give different marker labels, choose the option for not enough consistent evidence. "
    "Otherwise choose the supported label, or that same option when no label is supported."
)


def messages_for(case, context, order):
    documents = case["documents"]
    if context != "all":
        documents = [row for row in documents if row["id"] == context]
    if len(documents) != (4 if context == "all" else 1):
        raise ValueError("Unknown fixed source context")
    corpus = {
        row["id"]: {
            "title": f"Source {row['id']}, publisher {row['publisher']}.",
            "text": row["text"],
        }
        for row in documents
    }
    scores = {row["id"]: row["retrieval_score"] for row in documents}
    contexts, _, _ = get_context_str(corpus, scores, [len(documents)])
    options = "\n".join(
        f"{chr(65 + position)}: {case['choices'][identity]}"
        for position, identity in enumerate(order)
    )
    query = f"{case['question']}\n{DECISION}\n{options}\nReply with one uppercase letter only."
    user = get_prompt(
        None, SimpleNamespace(name="gpt-fault-chamber"), contexts[0], query
    )
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]


def prepare_requests(cases, tokenizer):
    requests = []
    for case in cases:
        contexts = ["all", *(row["id"] for row in case["documents"])]
        for context in contexts:
            for rotation, order in enumerate(ORDERS):
                messages = messages_for(case, context, order)
                prefix = tokenizer.apply_chat_template(
                    messages, tokenize=False, add_generation_prompt=True
                )
                ids = tokenizer.encode(prefix, add_special_tokens=False)
                if not ids or len(ids) > 512:
                    raise ValueError(
                        f"Token bound failed for {case['id']}/{context}/{rotation}: {len(ids)}"
                    )
                for letter, expected in zip("ABCD", LABEL_IDS, strict=True):
                    single = tokenizer.encode(letter, add_special_tokens=False)
                    full = tokenizer.encode(prefix + letter, add_special_tokens=False)
                    if single != [expected] or full != ids + single:
                        raise ValueError("Actual full-prefix answer boundary changed")
                requests.append(
                    {
                        "key": f"{case['id']}/{context}/{rotation}",
                        "case_id": case["id"],
                        "world": case["world"],
                        "split": case["split"],
                        "context": context,
                        "rotation": rotation,
                        "order": list(order),
                        "messages": messages,
                        "prefix": prefix,
                        "prefix_sha256": hashlib.sha256(prefix.encode()).hexdigest(),
                        "input_sha256": digest(ids),
                        "input_ids": ids,
                        "tokens": len(ids),
                    }
                )
    if len(requests) != 2160 or len({row["key"] for row in requests}) != 2160:
        raise ValueError("The exact logical request census changed")
    return requests
