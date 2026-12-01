# Claims

Every sentence and number meant for the site or the email, with its evidence label and pointer. The machine-readable copy is claims.json.

## C1 (actual local execution)

At 40% target corruption, over 22 of 22 evaluation splits, TERM's test RMSE edge over L1 shrank by a mean of 0.296 when the corrupted targets were shuffled among the corrupted rows instead of replaced with N(5, 5) draws (95% t interval 0.255 to 0.336).

Evidence: results/runs/main/analysis.json#/primary/noise; results/runs/main/analysis.json#/primary/delta_shuffle_minus_gaussian/n; results/runs/main/analysis.json#/primary/delta_shuffle_minus_gaussian/mean; results/runs/main/analysis.json#/primary/delta_shuffle_minus_gaussian/ci95

## C2 (actual local execution)

The interval half-width is 0.041, inside the 0.10 precision floor, and the whole interval lies above the frozen target of 0.10; the frozen analysis script labels the outcome A.

Evidence: results/runs/main/analysis.json#/primary/delta_shuffle_minus_gaussian/half_width; results/runs/main/analysis.json#/primary/outcome; PROTOCOL.md; results/freeze.json

## C3 (actual local execution)

The shrink was above 0.01 on 22 of 22 splits and below -0.01 on 0 of 22 (exact two-sided sign test p = 4.8e-7).

Evidence: results/runs/main/analysis.json#/primary/splits_delta_above_eps; results/runs/main/analysis.json#/primary/splits_delta_below_minus_eps; results/runs/main/analysis.json#/primary/sign_test_p

## C4 (actual local execution)

Of TERM's total weight, the 1,307 corrupted rows (out of 3,268 training rows) received 0.079 under N(5, 5) noise and 0.260 under shuffling; uniform weights would give 0.400. The paired rise is 0.181 (95% interval 0.177 to 0.184).

Evidence: results/runs/main/records.jsonl; results/runs/main/analysis.json#/primary/weight_share_rise_shuffle_minus_gaussian/mean; results/runs/main/analysis.json#/primary/weight_share_rise_shuffle_minus_gaussian/ci95

## C5 (actual local execution)

TERM minus L1 test RMSE at 40% was -0.190 (95% interval -0.225 to -0.154) under N(5, 5) replacement and 0.106 (0.071 to 0.141) under shuffled targets.

Evidence: results/runs/main/analysis.json#/primary/term_minus_l1/gaussian/mean; results/runs/main/analysis.json#/primary/term_minus_l1/gaussian/ci95; results/runs/main/analysis.json#/primary/term_minus_l1/shuffle/mean; results/runs/main/analysis.json#/primary/term_minus_l1/shuffle/ci95

## C6 (actual local execution)

TERM was worse than L1 on 0 of 22 splits under N(5, 5) replacement and on 21 of 22 splits under shuffled targets, so the edge reversed rather than only shrinking.

Evidence: results/runs/main/records.jsonl

## C7 (actual local execution)

Mean test RMSE over the 22 splits at 40%: ERM 2.816 and 1.200, TERM (t = -2) 1.158 and 1.205, L1 1.348 and 1.099, Genie ERM 1.080 and 1.080, under N(5, 5) replacement and shuffling respectively.

Evidence: results/runs/main/analysis.json#/primary/mean_test_rmse

## C8 (actual local execution)

Secondary, descriptive only: the same shrink was 0.063 at 20% corruption (0.039 to 0.087) and 2.763 at 80% (2.634 to 2.892).

Evidence: results/runs/main/analysis.json#/secondary_descriptive/0/delta_shuffle_minus_gaussian; results/runs/main/analysis.json#/secondary_descriptive/1/delta_shuffle_minus_gaussian

## C9 (actual local execution)

On 2 development splits, the released script and our reimplementation agree on 20 of 20 test RMSE values (largest difference 0.0), and TERM and ERM land within 0.20 RMSE of Table 1 at all 3 noise shares, for example TERM 1.094 at 40% against the paper's 1.10.

Evidence: results/baseline/comparison.json; BASELINE_FIDELITY.md

## C10 (actual local execution)

Two Table 1 cells differ under the released defaults: L1 at 40% gave 1.361 against the paper's 1.70, and Genie ERM at 80% gave 1.772 against 1.04, where the released oracle fits 654 clean rows with 411 columns; we read both as differences in setup.

Evidence: results/baseline/comparison.json; BASELINE_FIDELITY.md

## C11 (separately implemented local validation)

A separately written validator passed 9 of 9 checks, recomputed the mean shrink as 0.2957 (0.2550 to 0.3363) and outcome A, refit ERM and Genie ERM in closed form for 3 splits (36 fits, largest difference 0), and rejected 7 of 7 planted corruptions.

Evidence: results/main-validation.json#/passed; results/main-validation.json#/checks; results/main-validation.json#/corruption_tests; results/main-validation.json#/recomputed

## C12 (clean rerun)

A second run of the full extension reproduced 132 of 132 records with a largest absolute difference of 0.0 over 25 compared fields (4 timing fields excluded) and outcome A, in the existing locked environment rather than a freshly built one.

Evidence: results/rerun.json#/matched; results/rerun.json#/records_compared; results/rerun.json#/max_abs_difference; results/rerun.json#/environment

## C13 (locally frozen)

The protocol, code and lockfile were frozen locally before the evaluation run, not pre-registered in public.

Evidence: results/freeze.json; PROTOCOL.md

## C14 (actual local execution)

Limits: one dataset (4,085 compounds, 411 features), one tilt (t = -2), one control (L1) and the released default learning rate of 0.1, with no tuning for either method.

Evidence: PROTOCOL.md; GAP.md; results/runs/main/records.jsonl

## C15 (authored diagnostic)

The first planned endpoint, TERM's closure of the ERM-to-Genie gap, would have needed 572 splits to clear the precision floor, because shuffling barely hurts ERM; it was replaced before the protocol was frozen.

Evidence: results/dev/power.json

## C16 (unrun)

Not run: a rerun in a freshly built environment from the lockfile, and the Huber, STIR and CRR rows of Table 1.

Evidence: CONTINUATION.md

## C17 (actual local execution)

Paper: Tilted Empirical Risk Minimization (Li, Beirami, Sanjabi, Smith, ICLR 2021, arXiv 2007.01162v2), Table 1, Drug Discovery linear regression; code: the authors' MIT-licensed repository at commit ac3c01d.

Evidence: SOURCES.md; SELECTION.md
