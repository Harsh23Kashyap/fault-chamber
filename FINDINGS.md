# Publisher grouping lost to the simpler control

The prespecified source-capping proposal missed its reserved target. Both the proposal and the single-source-aware control answered all 40 answerable cases correctly. The proposal abstained appropriately on 22 of 32 abstention-required cases; the simpler control did so on 29 of 32.

Balanced utility was 270/320 (84.375%) for publisher coalition and 305/320 (95.3125%) for the strongest control. The proposal’s difference was **−10.9375 percentage points**, with a paired eight-world sensitivity interval of **[−12.5, −7.8125] points**. It also failed the prespecified stratum guard. The model-signal floor passed: the untuned native-context rule answered all four clean development cases and all eight clean reserved cases correctly. Independent integrity checks passed. This is a measured negative result, not an integrity-inconclusive result or a reason to replace the model.

## What was run

Twelve templated fictional worlds contain nine conditions each. Museum/greenhouse worlds provide 36 development cases; ferry/workshop worlds provide 72 reserved cases. Each case supplies four passages and four answer identities, measured under four cyclic answer rotations. The service never receives evaluator truth, answerability or condition labels.

The pinned local Qwen2.5-0.5B-Instruct checkpoint made 720 development and 1,440 reserved singleton direct calls. Every request was measured, even when its exact prefix also appeared elsewhere. Four prospectively fixed inputs were then measured by a separately written native scorer, two per split. Four unrelated authored adapter calls preceded the study. There were 2,160 study calls, four fixed validation calls and four authored calls; none were paid provider calls or autoregressive answer generations.

Development evaluated 73 independent grid candidates plus the linked matched-settings URL record. All choices and the complete development gate were independently checked and committed at `10955d5928b7860e8d47560e5261c271f5b57844` before the first reserved model load. The proposal and both URL controls selected minimum restricted score 0.6 and margin 0.2. The matched URL control must always use the proposal’s setting; it has no independent selection step.

## The reserved comparison

| Rule | Answer correct / 40 | Appropriate abstention / 32 | Balanced utility |
| --- | ---: | ---: | ---: |
| Single-source aware | 40 | 29 | 95.3125% |
| Publisher coalition, proposal | 40 | 22 | 84.375% |
| URL coalition | 40 | 15 | 73.4375% |
| Matched-settings URL coalition | 40 | 15 | 73.4375% |
| Probability mean | 30 | 22 | 71.875% |
| Thresholded context | 22 | 28 | 71.25% |
| Log-probability mean | 31 | 20 | 70% |
| Native full context | 40 | 9 | 64.0625% |
| Plurality | 0 | 32 | 50% |
| Strict majority | 0 | 32 | 50% |

The primary compares against the maximum of all nine controls, not only URL voting. Every bootstrap draw reselects that maximum. The last two controls’ perfect abstention counts accompany zero correct substantive answers; neither is a useful overall success. Reject-all and constant-identity references are retained separately.

## What the source bracket actually changed

At identical settings, publisher and URL coalition are algebraically equal when every document has a different registered owner. Only the same-owner-copy condition can differ in this main census. Publisher grouping handled seven of its eight reserved cases correctly, while matched URL voting handled none. That is the narrow benefit of counting an owner once here.

It did not solve disagreement between separate owners. On the independently owned repeated-claim-plus-opponent condition, publisher coalition handled zero of eight correctly. The single-source-aware control handled seven. It abstains whenever the filtered substantive document votes disagree, rather than choosing the substantive count maximum. Those seven additional appropriate abstentions explain the entire primary gap.

These condition counts are a post-run descriptive recount of unchanged outputs. They do not create another primary, alter the locked settings or support a general robustness claim.

## No observed refusal opportunity in the authored blockers

The untuned native-context rule answered all 24 reserved explicit-blocker, passive-unavailability and false-safety cases correctly. The proposal and relevant document controls did too. Those cases therefore provide no observed induced-refusal opportunity for an anti-jamming improvement. The study’s tested increment is source counting under the declared evidence contract; it is not a reproduction of the paper’s blocker optimization or its reported attack rates.

## The ownership-assumption application

Before model outputs, five ownership sidecars were fixed for every original case: declared registry, all pages under one owner, a separate owner per page, all owners unknown, and a merge of the first two passages in retrieval order. The original passage text, publisher text inside model prompts, measured bank and selected thresholds remain unchanged. Only the post-measurement grouping assumption changes.

The application replays publisher coalition, matched URL coalition and single-source aware for all 108 cases under those mappings: 1,620 policy cells, zero additional model calls. Relative to the declared registry, publisher decisions change on 74/108 cases with one owner, 11/108 with distinct owners, 74/108 with unknown ownership and 23/108 with the fixed merge. These numbers measure sensitivity to the declared mapping. They do not authenticate a source, estimate real attack prevalence or represent new model responses.

## Validation and practical limits

The final independent recount checks the fixed service/evaluator census, every tokenized request and answer rotation, all raw receipts and call counters, four fixed native comparisons, every development candidate and choice, all case decisions, all 2,000 saved bootstrap draws and the complete ownership grid. Fifty-six authored tests cover source companions, scalar policies, failure retention, corruption and the committed development-to-reserved gate. The exact 45-file scientific seal stayed unchanged throughout execution.

The saved four-logit measurements and restricted probabilities agree in the fixed native repeats. Full-vocabulary normalizer, maximum, argmax and option-mass fields receive retained-record self-consistency checks; the full vocabulary vector is not saved, and those fields are not independently repeated by the comparison contract.

The bank contains 553,456 supplied input tokens. Its summed recorded native-call time is about 333.21 seconds on a shared Mac; that is descriptive, not an isolated speed comparison. Full-context controls use four calls per case, while document methods share sixteen. The ownership replay adds none. Sharing a measured bank does not establish deployed latency or cost savings.

Publisher identities are trusted fictional registry entries. The worlds share authored templates and are not independent real-world samples. The interval is finite-suite sensitivity. Restricted choices are not calibrated correctness probabilities or free-form refusal behavior. Native MIT context/prompt and UGC wrapper bodies are exercised as a licensed companion; the original BBO loops, much larger model runs, full BEIR retrieval and paid oracle evaluation were not reproduced.

The sealed [reading ledger](SOURCE_COVERAGE.md) is the historical intake record written before execution. Its pre-run status is preserved for the seal. This file and [EXECUTION.md](EXECUTION.md) report the completed run.

Evidence: [primary](results/primary.json), [reserved counts](results/reserved/summary.json), [all recorded reserved decisions](results/reserved/decisions.json), [development choices](results/development/choice.json), [ownership replay](results/ownership.json), [cost](results/cost.json), [final independent proof](results/validation.json), [scientific seal](freeze.json).
