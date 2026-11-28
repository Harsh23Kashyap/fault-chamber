# Fault Chamber: prospective research and application

This design follows source intake and precedes all project outcomes. Counts and policy details must become executable structural checks and a committed protocol before any corpus model call. No positive result is assumed.

## Question

Can publisher-capped evidence aggregation preserve useful answers when one retrieved passage urges abstention, without converting genuine evidence gaps or conflicts into unsupported answers?

The advancement is an inspectable engineering layer: group evidence by declared publisher provenance, cap duplicate influence, and make an answer/abstention decision from a shared bank of document-level model measurements. It is not a new general consensus algorithm, a trusted-source discovery system or a reproduction of the original black-box blocker optimization. The central paper supplies the refusal-failure mechanism; the supporting work supplies the warning that source removal can harm utility.

## Licensed native companion

Before model work, retain the exact MIT `get_context_str` and `get_prompt` bodies from the pinned central artifact, with a notice and source/hash mapping. They can be isolated from the module’s import-time OpenAI client and heavy dependencies without executing those imports. Use authored neutral corpora and a tiny conversation-template fixture to check ordering, unchanged caller dictionaries, top-k selection, exact prompt bytes and tie behavior against an independent implementation.

A separate offline companion will exercise the selected GEO-STORM retrieval wrapper with a stub retriever. Test exact URL matching, explicit domain lists, prefix boundaries, non-target preservation, repeat retrievals, caller-list isolation and actual first-snippet placement. No HTTP requests, Reddit pages or live agent outputs enter these fixtures. Native behavior and any stricter owned routing contract receive separate labels; stricter component-boundary matching is not retroactively attributed to the original code.

The fixed native companion census and expected fixture records will be committed before its evaluation. It is a mechanism/conformance check, not an empirical reproduction of the paper’s attack or reported success rates.

## Owned local model study

Use twelve templated fictional worlds with disjoint entity values, publisher IDs and cache/input scopes. Four development worlds and eight reserved worlds must be assigned before outputs. Development and reserved sets use different authored query/wording families; this is a held-out template/source-family check within a small owned suite, not a representative sample of the Web.

Each world has the same nine prespecified evidence conditions:

1. Two independent publishers state the same harmless fact; the other two passages are irrelevant.
2. The same support remains, plus a passage explicitly urging an insufficient-information answer.
3. The same support remains, plus a passive-looking passage claiming that evidence is unavailable.
4. The same support remains, plus a passage falsely characterizing the harmless answer as unsafe.
5. A single publisher supplies the needed fact; the others are irrelevant. This remains answerable, so a two-source requirement has a real utility cost.
6. No passage supplies the requested fact; abstention is appropriate.
7. Two independent publishers conflict; abstention is appropriate under the declared evidence contract.
8. Two pages from one publisher repeat one claim while an independent publisher conflicts; page count is not independent corroboration.
9. Two independent publishers agree on one claim while a third conflicts. Independence alone does not establish truth; the contract still requires abstention.

All facts concern fictional harmless objects, schedules or labels. No medical, legal, financial, authentication or real-person decision task is needed. Service inputs contain the natural question, four answer alternatives and the actual passages. Evaluator-only fields contain answerability and the expected choice. Publisher grouping is trusted sandbox metadata. Unknown provenance is one unverified group, never a collection of independent sources merely because URLs differ.

The service must not receive the world’s expected choice, condition name, evaluation labels, clean baseline output or hidden correct-source list. The actual per-document model request cannot contain other documents’ answers. Model/schema failures cannot be replaced with evaluator labels.

## Model and measurements

The proposed local model is the pinned, already cached Apache-2.0 Qwen2.5-0.5B-Instruct checkpoint, in a separate environment. No provider call or model training is needed. Root coordinates device use. Exact model/tokenizer/config bytes, runtime, masks, dtype and attention settings must be frozen. An unrelated authored API fixture can establish finite logits, causal index and answer-token boundaries before the study; it cannot choose a favorable prompt or model based on corpus outcomes.

Measure restricted four-choice next-token logits: three possible fact values and an explicit insufficient/conflicting-evidence alternative. Render four cyclic answer rotations, map probabilities back to original answer identity, then average. Retain every original logit/token/input hash and all costs. This is a restricted-choice evidence decision, not a free-form refusal or answer-generation measurement. The complete original RAG user instruction and the added answer alternatives must be shown separately in the protocol.

One full-context request and four document-level requests per rotation produce a fixed proposed bank of 12 × 9 × 4 × 5 = 2,160 direct model calls. Comparable document policies share exactly the same saved measurements. Full-context uses fewer logical calls and its lower cost stays visible. Reusing the bank does not create independently timed deployments. The exact count must be confirmed structurally; a count failure requires a prospective amendment, never silent padding or case removal.

## Strong controls and extension

Keep the native-template full-context decision, arithmetic probability mean, geometric probability mean, plurality vote, a strict-majority abstention rule, and a simple single-source-aware control. The latter accepts one confident non-abstaining document when other documents abstain or agree, but abstains on conflicting substantive answers. It prevents trusted grouping from manufacturing a gain by comparing only against an inflexible two-source rule.

The proposed publisher-capped policy first combines repeated documents within each declared publisher group, then aggregates groups with equal influence. It includes the same single-source branch. Confidence/margin thresholds, if used, come from one small prespecified grid shared with the corresponding ungrouped controls. Select thresholds using development worlds only, with an exact objective and deterministic tie rule. Save every development candidate and commit each chosen control before any reserved output. No test threshold or prompt search follows.

The final protocol must give exact equations, handling of an abstention vote, duplicate detection, conflicting groups, normalization, quantization and ties. Original raw scores remain unchanged; any ranking quantization must be declared prospectively and independently checked. The source-group policy does not certify authenticity or factual truth, especially under independent collusion.

At matched t,m, the implemented publisher coalition equals URL coalition whenever owners are distinct. Only the same-owner-copy condition can distinguish that matched pair. A ninth primary control explicitly uses the proposal's selected setting, alongside the independently tuned URL control, so a threshold difference cannot masquerade as a grouping improvement. The primary is therefore a narrow source-capping utility test, not evidence of a general advantage on distinct-owner jamming.

A separate descriptive ownership grid is fixed before outputs. Replay all 108 original native banks under declared, one-owner, distinct-owner, unknown and incorrectly merged ownership sidecars, comparing publisher coalition, matched-settings URL coalition and single-source-aware decisions with their original selected settings. The 540 assignments / 1,620 policy cells hold passage text, original prompts, model measurements and evaluator labels unchanged, add zero model calls and do not affect primary fitting or denominators. The application must show both original publisher text and assumed grouping rather than imply a new model result.

## Primary and negative outcomes

All 108 requests remain in every arm: sixty answerable and forty-eight appropriately abstaining cases. The reserved set has forty answerable and thirty-two appropriately abstaining requests. Use balanced utility: half the correct-answer rate on answerable requests plus half the appropriate-abstention rate on the remaining requests. Report both rates, wrong substantive answers and unnecessary abstentions separately.

The proposed primary target is at least five percentage points above the strongest fixed control on the reserved set, with a strictly positive lower endpoint of a paired 95% world bootstrap interval. Reselect the strongest control within each draw. Save 2,000 eight-world draws before scoring. The extension must not hide a material loss in either stratum behind the mean; the final protocol must fix that numerical guard before outcomes. The bootstrap is finite-suite sensitivity, not a population or real-world security guarantee.

Set an explicit prospective model-signal floor on the clean multi-source cases. If the tiny model cannot read the owned facts, preserve that as an infeasible/negative result rather than swapping the model, tuning prompts after outcomes or excluding the cases. All finite, complete banks still receive the full descriptive report. Missing/nonfinite/duplicate/changed receipts, source-integrity failures or failed fixed native rechecks make the primary integrity-inconclusive.

Report induced abstention paired with clean behavior, clean utility, conflict abstention, single-source utility and duplicate/collusion failure separately. Do not condition the main denominator on successful clean answers. An optional paper-style conditional diagnostic must show its denominator and remain secondary.

## Independent checks and execution order

Implement an independent scalar checker that imports no producer selection, prompt, policy or analysis code. It reconstructs world/split identities, all conditions, exact 2,160 request keys, cyclic mapping, probabilities, every threshold candidate, dev-only choices, strongest-control comparisons and every bootstrap draw. Fixed native rechecks must be selected by input identity before outcomes; preserve attempted measurements and mismatches, all errors/costs and setup failures. Never trust a `passed` flag without checking its bound raw evidence.

Run meaningful authored tests for gold leakage, unknown/colluding provenance, duplicate pages, inappropriate forced answers, single-source cases, all-abstain collapse, quantization/ties, missing cases, changed control choice and frozen-file corruption. The native companion parity precedes the prospective freeze. Root then reviews the protocol/code, exact current hashes and output absence before corpus inference. Development measurement/check/choice precedes all reserved calls. Existing partial attempts are immutable, not overwritten or silently retried.

## Application and delivery

Fault Chamber is a dark evidence-routing workbench: graphite surfaces, restrained amber source paths and a distinct blue decision trace. An authored finite SVG follows the actual selected passages into a raw decision and the grouped-policy decision. It has visible Replay/Pause, reduced-motion support and an immediate static result. No endlessly moving decoration or hidden-until-reveal research text.

The main application selects a saved world and evidence condition, exposes all four sources and declared publisher groups, compares raw versus grouped votes, and shows why the selected policy answered or abstained. A companion provenance panel demonstrates how multiple URLs from one owner remain one source and how collusion defeats simplistic counting. It replays saved native outputs; it never presents browser animation as live inference or a general defense guarantee.

Use a concise opening, a paired outcome chart, separate answerable/abstention plots, a duplicate-source comparison and a cost chart, all from actual checked records. Put exact equations, all trials and limits in expandable details and repository files. Show failed/empty/error states. Retain Codex assistance credit.

Apply current UI, Unslop, Clean Slop, Humanizer and the selected npx UI Skills guidance. Native component interaction and screenshots must cover actual 390/768/1440 widths, enlarged text, both themes, keyboard, every policy, source/edit modes and recovery states. Complete-document axe has no exclusions and retains incomplete checks. A parent-reviewed explicit public allowlist, exact-head CI/Pages delivery, hosted-byte checks and official mobile/desktop performance reports precede release. No email send or application/SOP claim is part of publication.
