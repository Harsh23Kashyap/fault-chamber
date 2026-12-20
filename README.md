# Fault Chamber

An interactive companion to a local study of repeated pages, source grouping and appropriate abstention. The proposed publisher-grouping rule lost to a simpler single-source-aware control: both answered 40/40 answerable reserved cases correctly, but appropriate abstention was 22/32 versus 29/32. The prespecified target was missed by 10.9375 percentage points against the strongest control.

[Open the hosted evidence explorer](https://harsh23kashyap.github.io/fault-chamber/) · [Code and recorded results](https://github.com/Harsh23Kashyap/fault-chamber)

Read [FINDINGS.md](FINDINGS.md) for the negative result, the narrow same-owner-copy effect and its limits. The ownership application changes a predeclared grouping sidecar over the same recorded model outputs; it does not make extra model calls or authenticate real sources.

## Reproduce or inspect

The scientific package contains the frozen protocol, owned fictional inputs, selected MIT native companions, all 2,160 study-call receipts, four fixed native repeats, exact development choices, nine controls and a separately written input/receipt/scalar checker. The selected checkpoint is Qwen2.5-0.5B-Instruct at revision `7ae557604adf67be50417f59c2c2f167def9a775`. Weights and original paper mirrors are not bundled.

The full local execution used Python 3.12.12 and the exact 39-package [lock](requirements.lock), float32 MPS/eager attention and no provider. It refuses an existing attempt directory. Preserve this recorded run; do not overwrite it to reproduce. A new execution needs its own documented prospective seal and environment.

To recheck the completed original package in its pinned local environment:


For the commands below, first use the isolated research checkout described in the [reproduction guide](presentation/REPRODUCING.md). This branch also contains maintained website and publishing changes.

```sh
.venv/bin/python -m scripts.check_results development
.venv/bin/python -m scripts.check_results reserved
```

Those commands independently reconstruct owned prompts/tokens and recount the saved raw/native evidence; they do not make new model calls. The fixed native calls were already performed at their prospective split boundaries and remain recorded. The [execution record](EXECUTION.md) distinguishes local full checks from later public saved-output builds.

To build the website from the completed evidence:

```sh
.venv/bin/python -m website.build
python3 -m http.server 8000 --directory website/dist
```

The builder refuses incomplete or altered bound results. It recounts saved receipts and scalar decisions and requires the exact successful local proof. Public builds do not remeasure the model or reconstruct the tokenizer locally; those original checks are retained as separately bound evidence. The application has no runtime model, provider key, external font request or analytics service.

## What this does not establish

This is a bounded owned-data mechanism study and application, not a full original blocker-optimization reproduction or a general RAG defense. All 24 authored blocker cases were already answered correctly by the untuned native control, so no anti-jamming gain is supported there. The source bracket helps the same-owner-copy contrast; the simpler conflict-aware control still does better overall.

The [frozen protocol](PROTOCOL.md), [claim ledger](CLAIMS.md), [historical reading ledger](SOURCE_COVERAGE.md) and [third-party notices](THIRD_PARTY_NOTICES.md) provide the details. The reading ledger predates scoring; current completion is reported in FINDINGS and EXECUTION.

The reviewed public release is hosted on GitHub Pages. Official single-run PageSpeed Insights measured performance 99 on mobile and 100 on desktop, with the measured implementation, native/automated accessibility limits and artifact byte boundary recorded in [QUALITY.md](QUALITY.md). No outreach email or application claim follows automatically from these results.
