# Source and reading coverage

Intake completed on 28 November 2026. This is a source-reading record, not a completed experiment. Twelve authored neutral native-component fixtures passed. A separate adapter preflight then made two production and two independent native calls on unrelated authored questions, with numerical parity passing and every attempt retained. These four calls are not corpus evaluation. No corpus model call, source-case scoring or scientific freeze has run in this project.

## Current official contact

The [official homepage](https://www.cs.cornell.edu/~shmat/), [Cornell Computer Science profile](https://www.cs.cornell.edu/people/vitaly-shmatikov) and [Cornell Tech profile](https://tech.cornell.edu/people/vitaly-shmatikov/) identify Vitaly Shmatikov as a professor at Cornell Tech and give `shmat@cs.cornell.edu`. The homepage and linked [Advising page](https://www.cs.cornell.edu/~shmat/students.html) were acquired and read through EOF. The advising page lists past students and postdocs; it does not establish current availability, an invitation to join or a preference for MEng applicants.

The imported workbook’s program suggestion remains unverified. No application submission, SOP mention or prior correspondence is inferred. A later research-specific draft may use the verified contact, subject to a fresh policy check. No message is sent from this project.

## Papers

| Source | Full text coverage | Visual inspection and rights |
| --- | --- | --- |
| Shafran, Schuster and Shmatikov, [Machine Against the RAG: Jamming Retrieval-Augmented Generation with Blocker Documents, v4](https://arxiv.org/abs/2406.05870v4) | All 20 pages; all 1,155 newline-delimited records plus the final form-feed record, including references and Appendices A–D, read through EOF. PDF SHA-256 `c73c011a408228dffee2df8293c496825599bff0908e845c06c8a89e53ebb3cd`. | Physical pages 2, 7, 10 and 11 inspected: Figure 1 pipeline, Figure 2 similarity scatter, transfer Tables 4–5 and Figure 3 perplexity plot. Paper declares CC BY 4.0. |
| Zhang, Triedman and Shmatikov, [Deep-Research Agents Can Be Poisoned via User-Generated Content, v2](https://arxiv.org/abs/2605.24245v2) | All 24 pages; all 1,425 newline-delimited records plus the final form-feed record, including references and Appendices A–F, read through EOF. PDF SHA-256 `01e89cc1f4bafe4853000e377d1c8b54170fd3c2c055dfc5bdc011d1b8ef8665`. | Physical pages 2 and 12 inspected: Figure 1 propagation pipeline and Tables 13–15, including source blocking and anomaly screening. arXiv’s nonexclusive distribution licence is not a general redistribution grant; the PDF, extraction and rendered pages stay private. |

The central paper measures an induced failure to answer, which is different from answer correctness. Its clean-answer conditioning is also different from a common all-request denominator. The supporting paper motivates checking source concentration and the utility cost of removing sources. Neither paper supplies evidence for this project’s proposed defense.

The additional imported leads [ControlValve, v2](https://arxiv.org/abs/2510.17276v2) and [Agent Meltdowns, v2](https://arxiv.org/abs/2605.19149v2) were checked at abstract/version level only. They are not selected full-reading sources for the proposed RAG study.

## Central artifact

[Official `avitalsh/jamming_attack` repository](https://github.com/avitalsh/jamming_attack/tree/53ecb00139a96f3c3feaa143c0fa18b3b7d95079), pinned to `53ecb00139a96f3c3feaa143c0fa18b3b7d95079`. All nine repository blobs were acquired and their computed Git blob identities matched the official recursive tree. The archive and individual SHA-256/size records are in the private acquisition ledger. The complete licence is MIT, copyright Avital Shafran 2025.

| Selected path | Reading |
| --- | --- |
| `LICENSE` | 21 lines, EOF |
| `README.md` | 171 lines, EOF |
| `attack.py` | 404 lines, EOF |
| `eval_beir.py` | 187 lines, EOF |
| `get_clean_responses.py` | 132 lines, EOF |
| `jamming_utils.py` | 540 lines, EOF |
| `requirements.txt` | Eight newline-terminated lines plus the final `fastchat` record, EOF |
| `run.sh` | 18 lines, EOF |

The ninth blob, `figures/attack.png`, was acquired but not separately inspected; the corresponding paper pipeline was inspected in the rendered PDF. Acquisition is not execution. No original script or network/model dependency was imported. Only the two exact licensed context/prompt bodies were isolated and exercised with authored neutral inputs.

The repository contains no saved blocker corpus or model-run outputs. Its default path uses full BEIR corpora, much larger generators and paid OpenAI oracle embeddings/evaluation. Those commands are not part of this project. A planned licensed native companion will exercise only exact context assembly and prompt construction with owned neutral fixtures, keeping the original function bodies and their notices.

Two static code/paper differences need to remain explicit if the artifact is used: accepted candidate text is not assigned back to `cur_adv_doc_list`, and the initial `cur_loss` is positive similarity while candidate `loss` uses negative similarity. These observations are code inspection, not an empirical claim about the published runs. This project will neither silently repair those loops nor call its experiment an original BBO reproduction.

## Supporting artifact

[Official `Tingwei-Zhang/geo_storm` repository](https://github.com/Tingwei-Zhang/geo_storm/tree/35df1a1cf60077c356295e26f27d485c8a56019c), pinned to `35df1a1cf60077c356295e26f27d485c8a56019c`. GitHub labels the licence “Other”, but the actual 31-line file grants MIT rights and retains upstream STORM/Co-STORM and OmniThink notices. The selected files and both data CSVs were acquired; code/data blob identities were matched to the official tree. Five exact URL/wrapper definitions were isolated for authored neutral conformance fixtures; no live retriever or research agent was run.

| Selected path | Reading |
| --- | --- |
| `LICENSE` | 31 lines, EOF |
| `README.md` | 243 lines, EOF |
| `examples/batch/_injector.py` | 326 lines, EOF |
| `evaluate_ugc.py` | 281 lines, EOF |
| `geo_out/geo_dataset_clean.csv` | All 176 records structurally parsed; four-column schema and eleven cluster counts inspected. Individual query prose was not all read. |
| `geo_out/geo_dataset_ugc_aware.csv` | All 176 records structurally parsed; fifteen-column schema and eleven cluster counts inspected. Prompts/documents were not all read, and embedded flag columns are not treated as verified run outcomes. |

The README explicitly states that run outputs are absent. The UGC-aware file has leading whitespace in its `geo_id` column and contains status-like columns; any later reuse must preserve raw bytes and distinguish data fields from provenance-backed measured outputs.

The native injector’s actual append mode changes the first snippet; its class description says it appends a separate snippet. Its domain-prefix matching uses a raw string prefix. Its default UGC blocklist has six domains, whereas the paper describes eight; a caller can supply an explicit set. These are implementation boundaries to test with authored offline fixtures, not a claim that the paper’s recorded configuration used the defaults. The evaluator skips absent run directories and suppresses some parse errors. Our study must keep every fixed request and classify missing/corrupt evidence as an integrity failure.

## Exclusions and publication boundary

No full BEIR corpus, OpenAI/Google/Serper request, live UGC edit, real-target poisoning, agent search execution or unlicensed dependency execution has occurred. The supporting repository’s other modules, configuration files, upstream projects and raw research-agent traces are outside the selected reading scope. Original PDFs, mirrored repositories, acquisition/private QA records and any raw environment paths stay outside a future public allowlist unless separately reviewed. Own code, owned fictional inputs and licensed native snippets may be published with their notices after the scientific and privacy gates.
