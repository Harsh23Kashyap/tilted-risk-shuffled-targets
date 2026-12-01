# Unslop review

Checklist: Unslop SKILL.md and references/signs.md by Damir Sokolovsky (https://github.com/heydamir/unslop, commit 620163e, CC BY 4.0).

## Direction

- Product: a record of one robustness test of TERM on the paper's Drug Discovery regression task, with an inspector for the two corruptions.
- Character: exact, quiet, a little clinical.
- World: an assay lab. A replaced target is an instrument glitch, a shuffled target is a sample mix-up. Cool bench neutrals, one stain-blue accent (#2299bb, a methylene-blue family colour) for TERM and the selection.
- Moment: the slope chart in the inspector, where TERM's stain-blue line crosses L1's graphite line.
- Signature: the setting tag (small stain-blue square plus "Setting: ...") above every section heading.

## Screenshots looked at (3 of the 3 allowed)

QA writes screenshots to the same file names on every run, so the files named below now hold the run 5 versions; the ones I looked at came from runs 1 and 2.

1. qa/screenshots/desktop-home.png from the first QA run (1440 px wide, full page).
2. qa/screenshots/tablet-text-200.png from the second QA run (768 px at 200% text, full page, viewed whole at reduced scale).
3. qa/screenshots/phone-text-250.png from the second QA run (390 px at 250% text), viewed as 10 side-by-side strips (private/qa-review/phone-text-250-strips.png) so the text was legible. The page is 39,023 px tall at that size and the full-page capture repeats the top of the page after about 16,000 px, so only the first four strips are a faithful render: masthead, question, the paper's setting, the saved card, the paper, the reproduction and the start of our study. The inspector and the sections below it at 250% text were checked by the QA overflow and narrow-column checks only, not by eye.

## Screenshots looked at after QA run 5

The final verifier found two Type signs that this review had missed (the last two rows of the table below). After the fix and QA run 5, I opened crops of the run 5 files (saved in private/qa-review/):

1. qa/screenshots/desktop-home.png, 1440 px: the reproduction section, our study with the L1 control table and the weights paragraph (y 1,490 to 2,560), and the checks and limits lists (y 3,990 to 4,680). The RMSE values, intervals, thresholds, weight shares, the p value and the counts show in Menlo; the "to" inside each interval stays in the text face.
2. qa/screenshots/phone-home.png, 390 px: the formula and the paragraph after it (y 1,850 to 2,190), where e^(t · loss) now stays on one line in both places (the formula breaks before the e instead), and our study section (y 3,530 to 4,300).
3. qa/screenshots/step-compare-both-corruptions.png (the 1440 by 900 viewport after the compare toggle): the 1,307 in the weight label and the 22 and 2.816 in the chart caption show in Menlo. The compare panel itself sits below that viewport.

Two probes on the run 5 build cover what the crops do not. A Chrome DevTools font query (private/probe-fonts.mjs) found Menlo in 98 of the 98 figure spans that have layout on load; the other 26 of the 124 sit in the compare panel, which stays hidden until its toggle is checked, and with the toggle checked all 124 of 124 used Menlo. getClientRects gave one line box for each of the 2 superscripts at 390 px and at 1440 px (private/probe-layout.mjs).

## Signs found and what changed

| Group | Sign | Where | Fix |
|---|---|---|---|
| Spacing | Uneven rhythm at enlarged text: horizontal padding in rem grew with the text and squeezed the column (QA run 1 failed 3 checks: text squeezed at 200% and 250%, page overflow at 250%) | page edges, cards, inspector panel, segmented controls, buttons | horizontal padding moved to px (12 to 24); vertical rhythm stays in rem |
| Components | Label and value pairs squeezed into a narrow value column | saved card, evidence list | pairs stack by default and use two columns only when the panel is at least 28rem wide (a container query, so it follows enlarged text) |
| Type | Chart labels rendered near 11 px after the SVG scaled down | slope chart | label sizes raised to 15 px names and 14 px figures |
| Type | Auto hyphenation chopping short words in wide columns ("inter-val", "re-placed") | saved card, evidence values, paragraphs | hyphenation off above 40rem, kept for narrow screens where it prevents ragged gaps |
| Type | Numbers in mixed formats: Athelas sets old-style figures, so the "1" in the formula read as a small capital I | formula in the paper section, digits in headings | formula set in the text face with lining figures; headings ask for lining figures |
| Type | Numbers in mixed formats, found by the final verifier: within one sentence some RMSE values, intervals and counts were in Menlo and their neighbours in the text face (0.296 in Menlo, 0.041 and 22 of 22 not), against UI-SPEC.md line 19 | index.html: the reproduction, study and weights paragraphs, the dataset sentence in the paper section, the L1 control table, the checks and limits lists; main.ts: the shrink line, the chart caption and the weight label in the evidence list | every RMSE value or difference, interval, RMSE threshold (0.01, 0.10, 0.20), weight share, the sign-test p value and every count in paragraphs, lists, table cells, the saved card and the inspector now has the figure style; the "to" of an interval stays in the text face |
| Type | Exponent broken across lines at 390 px: "loss" in e^(t · loss) started the next line, found by the final verifier | the formula and the paragraph after it | `sup { white-space: nowrap; }` in src/site.css |

Kept in the text face on purpose: settings and parameters (20%, 40% and 80%, N(5, 5), t = -2, the learning rate 0.1) and identifiers (Table 1, Lemma 1, ICLR 2021, the arXiv number). Headings and setting tags keep their own faces with lining figures, so the counts in them (22 evaluation splits, 2 development splits, 132 records) are not in Menlo; a tag is a flex row, and a span inside it would split the text into separate items.

## Signs checked and not present

- Surfaces and colour: no gradients, glows, blobs or neon borders; one accent, used for TERM's line, the selection, the setting tags and the two filled buttons; hairline borders.
- Type: headings at weight 400; sentence case everywhere, no uppercase tracked labels; no italic for emphasis. This line used to add "figures in Menlo with tabular figures". That was wrong until QA run 5: see the row "Numbers in mixed formats, found by the final verifier" above, which also names the figures the style now covers.
- Icons: none, and no emoji.
- Copy: no hype words, no exclamation marks, no trailing periods on labels or buttons; every change names what it compares to (for example the shrink is "from the first column to the second").
- Components and hero: one primary action on the first screen ("Inspect both corruptions"); no badges or pills; one chart with direct labels and one highlight colour; no equal card grids.
- Visuals and motion: one visual, the chart; playback is user-started, three steps, pausable, and hidden under reduced motion; colour transitions only, 150 ms.

## QA runs

1. 37 passed, 3 failed (the enlarged-text checks in the spacing row above).
2. 40 of 40 after the spacing and pair-list fixes; screenshots 2 and 3 above come from this run.
3. 40 of 40 after the lining-figure fix.
4. 40 of 40 after a copy fix from the final self-check: the paper's reported Table 1 result moved under its own setting tag and heading ("What the paper reported"), so no claim about N(5, 5) replacement sits under the question heading, which is about plausible-looking targets.
5. 40 of 40 after the figure-style and exponent fixes from the final verifier, rebuilt with `npm ci`, `npm run build` and `npm run check` (projection check: 17 claims and 27 values, PASS) in the same `prt heavy` job. Lighthouse localhost lab, mobile and desktop: performance 100, accessibility 100, CLS 0.

## Not checked by eye

- The dark scheme (axe passed on desktop-dark; the screenshot was not opened).
- The inspector, chart and lower sections at 250% text, for the capture reason above.
- Seen in run 5 and not changed (the verifier's advisory, not a failed item): at 390 px the L1 control table cuts its caption mid-word and keeps the "Splits where TERM is worse" column, which holds 21 of 22, off screen until a sideways scroll inside its named scroll region.
