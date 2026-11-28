# Quality and delivery evidence

Scientific checks, native browser observations, automated accessibility checks, performance and public delivery are separate evidence states. This record distinguishes the local native build from the public Linux-built artifact and its actual hosted measurements.

## Scientific validation

The exact 45-file prospective seal remains unchanged. The completed local independent proof validates 2,160 study calls, four fixed native comparisons, all ten decision rules, 74 development candidate/linked records, all 2,000 paired draws and 1,620 ownership cells. The proposal missed its target. The original local checker reconstructs all owned prompts/tokens as well as saved receipts and scalar outcomes; fixed selected-output native measurements are recorded separately.

The public build recounts saved receipts, decisions, the complete primary/bootstrap, ownership grid and cost, and requires hash-bound original local proofs. It does not load weights, repeat the model or represent a Linux build as the original Mac runtime. The full-vocabulary fields receive self-consistency checks only. See EXECUTION.md and results/validation.json.

Fifty-six authored tests passed before the scientific seal; Ruff and Python compilation passed. The three built inline scripts pass Node syntax checks. HTML parsing verifies unique real element IDs and exactly one owned `ui-page-styles` element. Font files match their manifest; both full OFL notices are included. The built application has no remote data/font request, provider key or runtime model.

## Native browser and keyboard observations

Root used the native in-app browser, with same-origin owned iframes for reliable actual-width testing. A prior browser viewport override changed a selected user tab rather than the hidden app, so it was not counted as a width test. Recorded frame/document width, font size and large-type state are the evidence.

Observed primary controls passed: all ten decision rules; all five ownership maps; nine condition filters; split counts 72/36/108; paging and case selection; both shortcuts; empty search and complete Reset recovery; all eleven disclosures; finite Replay → Pause → Resume → automatic finish; and post-editor search. No console errors were recorded.

The source dialog opened at the observed 1280×720 viewport. Styles Apply/Back/Cancel and focus restoration were exercised. Native text size changed from 100% to 110%. At the actual 390px frame and 250% text, document width was 390px and body text 45px, with no measured document overflow. At 768px/200%, document width was 768px and body text 36px. Phone source Shift+Tab reached Back, then Back and Cancel worked. These are desktop-browser observations in actual-width frames, not physical-device tests.

Forced storage failure and corrupt stored preferences produced no console errors. A forced reduced-motion branch disabled both Replay and Pause and showed the static caption. That is not an OS reduced-motion setting test. The data is embedded rather than asynchronously fetched; the animation completion handler uses a generation guard so an older canceled replay cannot disable a newer one.

## Accessibility audit

Initial whole-document axe 4.10 checks, with no selector exclusions:

| Observed state | Violations | Passing rules | Incomplete contrast nodes |
| --- | ---: | ---: | ---: |
| 1440px dark | 0 | 43 | 20 |
| 390px, 250% text, expanded, dark | 0 | 50 | 40 |
| 390px, 250% text, expanded, light | 0 | 50 | 40 |
| 768px, 200% text, expanded | 0 | 50 | 11 |
| 390px, 250% text, WYSIWYG editor | 0 | 48 | 66 |
| 390px, 250% text, source dialog | 0 | 20 | 1 |

The incomplete checks are retained, including overlapping/obscured nodes and SVG labels. Zero reported violations is not proof of zero accessibility defects or complete WCAG conformance. Root separately measured 26 declared enabled text/panel color pairs; all passed, minimum 4.728369:1. That palette check does not resolve every obscured-node layout question.

Code inspection found that the copied source-dialog instruction used `sr-only` without this stylesheet defining it. The standard visually hidden hint rule was added while retaining `aria-describedby`. The final disclosure also states that all 24 authored blocker cases were already native-correct, and the phone illustration’s small vote labels were enlarged. Earlier observations are preserved as the initial cohort.

The final local prepublication runtime HTML SHA-256 is `89a334a1cbe4059ef89e1205ee2470bcdd471e9bd1007fc4e43eb9c17a854984`. Root reloaded the actual main page and checked the relevant final states:

| Final observed state | Violations | Passing rules | Incomplete contrast nodes |
| --- | ---: | ---: | ---: |
| 1440px, 100% text, dark | 0 | 43 | 20 |
| 390px, 100% text | 0 | 43 | 3 |
| 390px, 250% text, expanded | 0 | 50 | 40 |
| 390×950px, 250% text, source dialog | 0 | 20 | 0 |

The final 390px documents remained 390px wide with 18px or 45px body text and no observed overflow or console error. The final source native Shift+Tab → Back → Cancel flow passed with Back active/reachable. The initial light/tablet/editor, storage, reduced-motion and primary-control observations remain separately scoped; app JavaScript and palette were unchanged by the final hint/copy/illustration adjustment.

No spoken VoiceOver or other screen-reader session, physical-device test, OS reduced-motion toggle, print/PDF roundtrip, clipboard/download roundtrip or every editing-menu option is claimed. The source keyboard flow and accessibility semantics are distinct from spoken-reader validation.

## Visual and writing review

The current UI/Unslop/Clean Slop/Humanizer guidance and requested npx UI Skills contexts were applied. The actual native full-page light, workbench dark and phone-large-text images were inspected. The six-pillar audit is 19/24; details and remaining refinements are in website/UI-REVIEW.md. This is a documented design assessment, not a detector score or a guarantee about authorship. The website visibly credits Codex assistance.

## Performance

One official PageSpeed Insights report measured the public URL on 28 November 2026 at 23:07:56 IST, Lighthouse 13.6.0, report ID `8a44v6v5lc9x5pjjvbpcol`. No CrUX/real-user field data was available. These are single lab measurements, not real-user percentiles or a production service-level guarantee.

| Lab measure | Mobile | Desktop |
| --- | ---: | ---: |
| Performance score | 99 | 100 |
| Accessibility score | 100 | 100 |
| Best practices score | 100 | 100 |
| SEO score | 100 | 100 |
| First contentful paint | 1,260 ms | 325 ms |
| Largest contentful paint | 1,260 ms | 325 ms |
| Speed index | 2,708 ms | 407 ms |
| Total blocking time | 0 ms | 0 ms |
| Displayed cumulative layout shift | 0 | 0 |

The measured implementation is commit `96c6b1d1d329ef11309aaa5af6a336d1ed0dfb3d`, with public artifact HTML SHA-256 `66790698bc3212f2ed7f3935dd36f1aa47b7397431508875a337d6db44fc8735`. The later documentation update does not change application code or this measured runtime. A 37 KiB hosting-cache advisory remains. No unchanged-score retry or runtime change was used to chase a perfect mobile score. Lighthouse’s accessibility score does not replace the separate native/axe/manual coverage limits above.

## Public delivery and byte boundary

The [public repository](https://github.com/Harsh23Kashyap/fault-chamber) and [hosted application](https://harsh23kashyap.github.io/fault-chamber/) are live. Explicit review approved exactly 99 public paths; all 45 sealed scientific files remained unchanged. [CI run 46170967730](https://github.com/Harsh23Kashyap/fault-chamber/actions/runs/46170967730) passed both build and deploy at the measured implementation: 56 authored tests, Ruff, Node syntax, complete saved scalar/receipt/primary/bootstrap/ownership recount and the checked build. It did not run a new model study.

All seven runtime files returned HTTP 200 and matched the actual CI `github-pages` artifact byte for byte, including the root URL’s index alias. The downloaded artifact tar SHA-256 is `4e3f500aa796c75966f4667d25f0d0d5056f2b1dd860481a73bcd3caf62ee119`. The local empty `.nojekyll` build marker is omitted by the artifact upload and is not an application dependency.

The Mac-native HTML and Linux-built public HTML are deliberately recorded as different hashes. Comparison found exactly three derived display-score floats differing by at most `5.551115123125783e-17`. Every such value has the same frozen ten-decimal policy quantization; all other data fields, orderings and types, and all non-data HTML/JavaScript/CSS were identical. Original scientific outputs and all decisions were unchanged. The first failed naive local-versus-hosted byte comparison is preserved privately; it was not relabeled an exact match. Public byte proof uses the actual CI artifact as its reference.

Root independently verified the hosted artifact and performed an actual public-page same-owner-copy → matched-URL-rule → distinct-owner-map interaction smoke check without errors. That public smoke is separate from the fuller local actual-width and accessibility observations. No correspondence was sent.

Raw native images, axe reports, geometry, palette/control receipts and local acquisition logs stay in ignored private QA/analysis directories. Only the explicitly reviewed public file list may be released; no paper mirror, environment, private correspondence, resume, credential or root tracker is included.
