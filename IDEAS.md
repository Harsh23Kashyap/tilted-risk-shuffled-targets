# Ideas

Quick depth (Harsh, 1 Dec): 3 candidates, no literature search. All are scored against the same Drug Discovery pipeline as Table 1, so each one reuses the reproduced baseline.

## Candidates
1. In-distribution target noise (chosen). Keep the paper's split, noise shares and t = -2, but replace the N(5, 5) draws with the corrupted rows' own targets shuffled among themselves. The corrupted targets then follow the clean target distribution and lose their link to the features. Pattern: assumption ablation of the "outliers have large losses" premise behind Lemma 1. Cost: 2 closed-form fits and 2 gradient fits per split and condition, about 2 seconds per gradient fit (measured: 1,000 TERM steps took 0.189 s on one split).
2. Tilt chosen on the code's own validation split. The released code corrupts validation targets with the same noise, and Appendix J.2 says hyperparameters were tuned on validation data. Select t from a grid by corrupted-validation RMSE at each noise level and compare its test RMSE with the fixed t = -2. Pattern: documented protocol condition. Prediction: at 80% noise the corrupted validation RMSE rewards fits near the noise mean, so the selected t moves toward 0 and test RMSE rises toward ERM's. Cost: a t grid of 6 values times 3 noise levels per split.
3. Noise-scale dose response. Hold the 40% share fixed and draw the corrupted targets from N(m, s) with s from 5 down to the clean target standard deviation, tracing TERM's closure of the ERM-to-Genie gap against the overlap between corrupted and clean losses. Pattern: shift sweep. It answers the same question as candidate 1 with more conditions and less separation per condition, so it was set aside for the quick-depth budget.

## Novelty check
Not searched (quick depth). The closest work met in the reading is the paper's own Section 5.3 experiment on HIV-1 with 30% of labels "randomly reshuffled" (LaTeX source lines 464 to 470), which is binary classification with hierarchical TERM rather than regression. The closest regression papers met in the reading are CRR, Bhatia, Jain, Kamalaruban and Kar, "Consistent robust regression", NeurIPS 2017, and STIR, Mukhoty, Gopakumar, Jain and Kar, AISTATS 2019 (both Table 1 baselines). Whether citing papers already test TERM with shuffled regression targets is unknown, so no novelty claim is made.

## Chosen hypothesis
Revised before the seal after the discriminating-power check (results/dev/power.json, development splits 0 and 1 only). The first endpoint, TERM's closure of the ERM-to-Genie gap, could not be resolved: shuffling barely hurts ERM on this data (ERM minus Genie ERM test RMSE of 0.17 and 0.11 on the 2 development splits at 40%, against 1.88 and 1.71 under N(5, 5) noise), so the closure under shuffling was 0.56 on one split and 1.48 on the other, and a 0.10 precision floor would need 572 splits. The revised endpoint compares TERM with L1 inside each condition and needs 22.

If TERM's advantage in Table 1 comes from the mechanism in Lemma 1 (corrupted rows have large losses, so exp(t times the loss) gives them little weight), then at a 40% corrupted share TERM's test RMSE advantage over L1, the strongest equally informed robust loss in the released code, will shrink by more than 0.10 when the corrupted targets are the corrupted rows' own targets shuffled among themselves instead of N(5, 5) draws, and the corrupted rows' share of TERM's tilted weight will rise. If loss separability is not the reason, TERM's edge over L1 will be the same in both conditions within 0.10.

Outcomes that can be told apart (per split s, delta_s is TERM minus L1 test RMSE under shuffling, minus the same under N(5, 5) noise):
- A, supports the mechanism: the 95% CI of mean delta lies above 0.10, at least 11 of the 22 splits have delta above 0.01, and the corrupted weight share rises (its paired 95% CI lies above 0).
- B, contradicts it: the 95% CI lies inside (-0.10, 0.10).
- B-reversed: the 95% CI lies below -0.10, so TERM's edge over L1 grows under shuffling.
- C, mechanism not confirmed: the edge shrinks by more than 0.10 but the weight share does not rise.
- Inconclusive: CI half-width above 0.10, a non-finite fit, or a CI that overlaps the margin.
