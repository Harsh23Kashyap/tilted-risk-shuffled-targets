# UI spec: tilted losses when corrupted targets look plausible

## Audience and job

Readers: Virginia Smith's group and other researchers on learning under label noise who know TERM, plus a technical reader from outside the field who does not. Job of the page, in order: state the question, show what the paper reported and how close our rerun of its own setting came, then show our study (shuffled targets) as a difference in setup, and let a visitor inspect both corruptions, compare them and export an evidence card that a bundled checker accepts.

## Direction (from the research object)

- Product: a record of one robustness test of TERM on the paper's Drug Discovery regression task.
- Character: exact, quiet, a little clinical.
- World: an assay lab. The data are bioactivity measurements of compounds; a corrupted target is a bad readout. N(5, 5) replacement is an instrument glitch that prints a wild value; shuffling is a sample mix-up, where every readout is real but sits on the wrong tube. The neutrals are cool bench greys, and the one accent is a stain blue (methylene-blue family) used for TERM and for the selection.
- Moment: the slope chart, where TERM's stain-blue line crosses L1's graphite line between the two corruptions.
- Signature: a setting tag above every section heading (for example "Setting: shuffled targets, 40% corruption"), so each claim sits under a label that names its own condition.

## Type pairing

- Headings: Athelas (macOS system face), fallback Iowan Old Style, Georgia, serif. Weight 400 to 500, sentence case.
- Text and labels: PT Sans (macOS system face), fallback Seravek, Segoe UI, sans-serif.
- Figures: Menlo, SF Mono, ui-monospace, with tabular figures, for every RMSE value, interval and count in paragraphs, lists, tables, the inspector and the saved card. Settings and parameters (20%, 40%, 80%, N(5, 5), t = -2, the learning rate 0.1), identifiers (Table 1, Lemma 1, the arXiv number), headings and setting tags keep their own faces with lining figures.
- Scale (rem, 1.25 ratio from 1rem): 0.8125, 1, 1.25, 1.5625, 1.953, 2.441. No raw px font sizes outside the SVG chart.

## Palette with contrast

All pairs are in palette.json and checked by `prt contrast` (25 of 25 pass).

| role | light | dark | contrast (light, dark) |
|---|---|---|---|
| page | #f4f6f6 | #101719 | |
| panel | #ffffff | #172125 | |
| primary text | #172126 | #e3e9eb | 15.1, 14.78 on page |
| secondary text | #3f4d54 | #b9c5ca | 8.06, 10.27 on page |
| muted text | #56646b | #9aa8ae | 5.64 on page, 6.7 on dark panel |
| stain ink (links, tags, selection text, focus ring) | #105a70 | #7fcde3 | 7.12, 10.14 on page |
| stain blue (registry accent, TERM line) | #2299bb | #4cb7d6 | 3.31, 7.07 on panel (ui) |
| L1 line | #3a464c | #c7d1d5 | 9.72, 10.55 (ui) |
| Genie ERM dashed line, control borders | #76838a | #87969c | 3.9, 5.37 (ui) |

Borders are hairlines of the primary text colour at 12% opacity. No gradients, glows or shadows beyond one small neutral shadow on the inspector panel in light mode.

## Spacing

4px grid; steps 4, 8, 12, 16, 24, 32, 48, 64. Vertical rhythm is in rem (0.25 to 4) so it grows with text; horizontal padding of the page, panels, cards and controls is in px (12 to 24) so enlarged text keeps a wide reading column. Inside a group 8 to 16, between sections 48 to 64. Reading column capped at 44rem; the inspector panel may run to 64rem.

## Layout archetype

Assay record split. First screen: on wide screens a two-column split, the question, the paper's result and our rerun of the paper's setting on the left, a saved evidence card from the paper's setting on the right; one primary action ("Inspect both corruptions") below the text. Then single-column sections in reading order: the paper, the reproduction, our study, the evidence inspector, the secondary levels, checks, limits, sources. Every section starts with its setting tag and heading. Below 48rem everything stacks; label and value facts use `.pair-list`, so they stack at 200% and 250% text.

## Signature visualisation

One measured chart, inside the inspector: a slope chart of mean test RMSE over the 22 evaluation splits, with the two corruptions at 40% as the two columns and three lines (TERM t = -2, L1, Genie ERM). Each end is labelled directly with its value from claims.json (C7); there are no tick labels, so no number appears that a claim does not carry. ERM is left out of the chart because its N(5, 5) value would flatten the other three lines; it is in the comparison table and the caption says so. The selected setting gets a stain-tint column band. The SVG sits in a named, focusable scroll region with a minimum width, so labels stay legible on a phone instead of shrinking.

## Control states

- Setting choice: two radio buttons styled as a segmented control; states idle, hover (surface step), focus (3px stain-ink outline), checked (stain tint, stain-ink text and a 2px stain-ink inset border), disabled not used.
- Compare toggle: a checkbox with a visible label; checked reveals the comparison table beside the evidence.
- Play and Pause: user-started, three steps (paper's setting, our setting, both compared), one step every 1.6 s, then stops; the state line reads "Not playing", "Playing", "Playback paused" or "Playback finished". A hidden tab pauses it. Under reduced motion both buttons are hidden and the controls above stay.
- Export: one button, "Download evidence card"; after a download the status line names the file.
- Loading: a status line with `aria-busy="true"` inside the inspector; error: a plain explanation and a Retry button.

## Motion

Only the playback above and a 150 ms colour transition on controls. No scroll effects, no entrance animation. `prefers-reduced-motion` removes transitions and the playback controls.

## Copy tone

Plain, specific sentences with denominators. Headings and labels without trailing periods. The first screen leads with the question and what the paper showed; the shuffled-target result sits in the study section and is described as a difference in setup. No hype words, no exclamation marks, no em or en dashes.

## References used

1. Unslop, signs.md and SKILL.md (Damir Sokolovsky, CC BY 4.0, commit 620163e): one accent used rarely, sentence-case labels, a direction taken from the product's own world, and a chart with one highlight colour. Informed the single stain-blue accent and the audit in UNSLOP_REVIEW.md.
2. Tilted Empirical Risk Minimization, Table 1 (arXiv 2007.01162, version 2): methods as rows and corruption settings as columns. Informed the comparison table layout and the method names (ERM, L1, TERM, Genie ERM).
3. Edward Tufte's slopegraph, The Visual Display of Quantitative Information (1983): two columns joined by lines with direct value labels. Informed the signature chart and the decision to drop tick labels.
4. WCAG 2.2, success criteria 1.4.4 Resize Text and 1.4.10 Reflow (w3.org): content must survive 200% text without loss. Informed the rem-only type scale, the stacking pair lists and the scroll region for the chart.
