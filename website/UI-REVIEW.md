# Fault Chamber UI review

Audited 28 November 2026 against UI-SPEC.md and the current UI six-pillar/Unslop guidance. Evidence includes the actual native full-page light image, dark workbench image and 390px/250% geometry/control records. Native browser testing and the fixed local scientific proof are separate. The final hint/disclosure runtime passed the relevant repeated native checks; the public artifact subsequently passed hosted byte checks and official performance measurement.

| Pillar | Score | Finding |
| --- | ---: | --- |
| Copywriting | 4/4 | “The simpler control did better” leads with the measured negative result. Case-specific labels, complete Reset recovery, fixed denominators and the ownership replay’s zero-call boundary are explicit. |
| Visuals | 3/4 | A source bracket and actual evidence-routing figure give the application a specific identity. The compact view prioritizes readable source text over the larger animated diagram; the phone experience is less visual. |
| Color | 3/4 | Quiet graphite/neutral chrome, sparse amber selection and steel comparison bars behave in both themes. The source utility retains its own small palette; not every obscured contrast node is resolved by the 26-pair palette check. |
| Typography | 3/4 | Condensed display and Public Sans body are legible and self-hosted. The 20/25px intermediate hierarchy extends the short original role list, and dense rotated-score tables still need horizontal scrolling at large type. |
| Spacing | 3/4 | Main padding/gaps follow 8/16/24/32/48/64px. The long passage inspector stretches the desktop queue surface well below its last control; this is functional but leaves a quiet empty area. |
| Experience design | 3/4 | Ten rules, five ownership maps, filters, paging, recovery, finite motion and the main source/edit flow passed native interaction checks. Spoken-reader and every secondary editing-menu option were not exercised. |

Overall: **19/24**. No observed blocker in the tested primary flows. This score does not turn coverage gaps into passes.

## Priority refinements and resolved issues

1. The source hint lacked a visually hidden definition in style.css. The standard `sr-only` rule now preserves its assistive instruction without occupying the editor layout. Final 390×950px/250% source scan: zero violations, 20 passing rules, zero incompletes; native Shift+Tab/Back/Cancel passed.
2. The method disclosure now states that all 24 authored blocker cases were already correct for the untuned context control. That prevents the paper motivation from being read as a measured anti-jamming gain.
3. Compact mode deliberately suppresses the dense route diagram, disables inapplicable replay and retains the actual group-count caption/source labels. A future dedicated compact diagram could restore more of the visual mechanism; it must keep readable text and the same saved outputs. The small introductory SVG vote labels have been enlarged for the normal phone view.

The main chart puts the strongest control first and the proposal second. Every control remains available. A favorable matched-URL contrast is not promoted as the overall result. The ownership application shows original versus assumed source IDs and its three recorded decisions, with no hidden threshold tuning or live model call.

## Code, motion and prose

Main controls use native buttons, labels, selects and details. Scrollable data regions have tab stops and distinct labels. The source dialog has full-viewport sizing, wrapped large-text header/actions, explicit own-stylesheet targeting, focus return and readable editor selects. Preference keys are scoped to this site. The parent’s actual-width frame checks record document widths rather than assuming a viewport override worked.

Replay is one finite sequence. It has native Pause/Resume, a generation guard for canceled sequences, a stop condition and static reduced-motion/compact behavior. No continuous rAF loop, decorative pulse, scroll-position polling, animated layout or color-transition contrast race is used in the main application. The shared toolbar’s small drag/snap behavior is separate from the explanatory motion.

Clean Slop review found no emoji icons, promotional comment dividers, placeholder TODOs, type-suppression escapes or comments that narrate obvious main application code. The short public-build comment explains why saved-output delivery differs from native reproduction and is retained. Licensed vendor bodies/notices and the 45 frozen scientific files are not cosmetically rewritten after outcomes.

Humanizer’s formal documentation mode was used for the visible prose. It preserves actual counts, uncertainty and negative findings. It does not add typos, irregular spacing, invented effort, fake anecdotes or a claim that the work was written without assistance. The visible footer credits Codex assistance.

## Coverage and credit

Reviewed frontend sources: template.html, style.css, app.js, build.py, editor.html, icon.svg, ASSETS.md, the font manifests/notices and UI-SPEC.md. The prepared page’s real element IDs and three inline scripts passed static parsing/syntax checks. Local native runtime `89a334a1cbe4059ef89e1205ee2470bcdd471e9bd1007fc4e43eb9c17a854984` passed repeated 1440px/100%, 390px/100%, 390px/250% expanded and phone-large-source checks, preserving their unresolved contrast nodes. Full native interaction and axe observations are in the public QUALITY record; raw evidence remains private.

Official public-URL PageSpeed Insights, 28 November 2026 at 23:07:56 IST, Lighthouse 13.6.0: mobile performance 99, desktop 100, with accessibility/best-practices/SEO 100 for both. No CrUX data. The measured public implementation is `96c6b1d1d329ef11309aaa5af6a336d1ed0dfb3d`, artifact HTML `66790698bc3212f2ed7f3935dd36f1aa47b7397431508875a337d6db44fc8735`. All seven hosted runtime assets matched that CI artifact. Exactly three Mac/Linux derived display floats differed by at most 5.55e−17, with identical policy quantization and otherwise identical HTML/JavaScript/CSS; this is not claimed as a local-versus-public raw byte match. The separate hosted interaction smoke passed. Detailed metrics, cache advisory and remaining coverage gaps are in QUALITY.md.

Standalone Unslop: Damir Sokolovsky (@heydamir), https://github.com/heydamir/unslop, CC BY 4.0, revision 620163eedb3529d9cd23a3994ed8d287d06f760d. Also applied current local UI normal/spec/audit guidance, Clean Slop, Humanizer and npx ui-skills@0.2.4 with ibelick/fixing-accessibility and ibelick/fixing-motion-performance.
