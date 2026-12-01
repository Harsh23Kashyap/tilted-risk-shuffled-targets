# Protocol: does TERM's edge in robust regression survive in-distribution target noise?

## Status at registration
UNRUN; locally frozen by results/freeze.json on 2026-12-01 (the seal hashes this file, the runner, worker, library, analysis script, tests and lockfiles). Label: locally frozen, not pre-registered. No fit has run on any evaluation-cohort split.

## Question
On the Drug Discovery robust regression task of Table 1 (Li, Beirami, Sanjabi, Smith, ICLR 2021), does TERM with t = -2 keep its test RMSE advantage over the L1 loss when 40% of the training targets are corrupted by shuffling the corrupted rows' own targets among themselves, instead of replacing them with N(5, 5) draws?

What this is: an assumption ablation of one experiment, testing whether TERM's edge depends on corrupted rows having larger losses than clean rows (Lemma 1). What it is not: a new method, a tuned comparison, or evidence about the paper's classification, fairness, hierarchical or federated results.

## Hypothesis
If TERM's edge comes from loss-based separation (weights proportional to exp(t times the loss) nearly vanish for far outliers, while L1 only caps their influence), then under shuffled targets, which keep the clean target distribution, TERM's edge over L1 shrinks by more than 0.10 RMSE and TERM gives the corrupted rows a larger share of its weight. If separation is not the reason, the edge is the same in both conditions within 0.10. The outcomes A, B, B-reversed, C and inconclusive are defined in Analysis plan.

## Data
- robust_regression/data/qsar.mat from https://github.com/litian96/TERM at commit ac3c01db53b24404459ad3840efc4dcd9328eb26 (MIT), sha256 b3cabe8fd388f5d44d6675e32b061fa4b134f64c1ac0c781d3313ef92653dd72; 4,085 rows, 410 features plus an intercept column. The runner refuses a different hash.
- Split for seed s, as in the released loader: `np.random.seed(s)`, one permutation of the 4,085 rows, first 3,268 rows train, next 408 validation, last 409 test.
- Corruption at share r: the first floor(r times 3,268) training rows and the first floor(r times 408) validation rows; test targets are never corrupted.
  - gaussian: draws from N(mean 5, sd 5) on the global numpy stream right after the permutation, exactly as the released code (checked draw for draw by tests/test_term_study.py).
  - shuffle: the same rows' targets permuted among themselves with `np.random.default_rng([s, 7201])`, so the multiset of corrupted targets equals their clean values.
- The validation split is not used for any choice; its RMSE is recorded only.

## Evaluation cohort
- Rule fixed now: split seeds 100 to 121 inclusive (22 splits), every split included, no exclusions. Each split is run at noise shares 0.4 (primary), 0.2 and 0.8 under both conditions.
- Development slice, used before the seal for the baseline, preflight and the power check: split seeds 0 and 1 (results/baseline/, results/dev/). It is disjoint from the cohort. What was seen before the seal is listed in results/exposure-ledger.md.
- Leakage boundaries: test rows are never used in fitting. Only Genie ERM uses the identity of the corrupted rows (it is the oracle by design and enters no decision).

## Methods
All fixed at the released code's defaults; nothing is tuned.
- ERM: closed form, inverse of (X'X + 1e-8 I) times X'y.
- TERM: t = -2, full-batch gradient descent from zero, learning rate 0.1, 10,000 steps, stop early if the gradient norm drops below 1e-10. The gradient is the released `compute_gradients_tilting` (half the gradient of the tilted risk; checked numerically by the tests).
- L1: the released subgradient `compute_gradients_l1` with a 1e-8 L2 term, same loop, learning rate and step count.
- Genie ERM: closed form on the clean training rows only.
- Mechanism quantity: at TERM's final iterate, normalized tilted weights exp(t times the loss) over all training rows; the corrupted weight share is their sum over the corrupted rows (equal to the corrupted share r if weights were uniform).

## Control
L1 loss, the strongest equally informed control available in the released code: it gets the same data, optimizer and budget and no knowledge of which rows are corrupted. At 40% Gaussian noise it was the strongest released-code baseline in Table 1 (1.70 against Huber 1.78) and was stronger still in our development run (1.361 mean over 2 splits). CRR (1.51 in Table 1) needs the corruption count as an input and was not reproduced. ERM is the unprotected reference; Genie ERM is reported as the oracle only.

## Primary endpoint
At noise share 0.4, for each cohort split s: delta_s = (TERM minus L1 test RMSE under shuffle) minus (TERM minus L1 test RMSE under Gaussian noise). The endpoint is the mean of delta_s over the 22 splits with its 95% t interval. Numerical target from the mechanism: mean delta above 0.10. The development slice gave 0.357 and 0.201 (mean 0.279), which is design information, not a result.

## Analysis plan
- Independent unit: one split seed (one permutation of the rows and its corruption draw). Both conditions and all methods use the same split, so the analysis is paired by split. No further clustering: splits are independent draws of the same data.
- Method: paired t interval on the 22 values of delta_s (t quantile with 21 degrees of freedom); an exact two-sided sign test on splits with |delta_s| above 0.01 is reported beside it.
- Minimum detectable effect and sample size: the development SD of delta_s was 0.110 from 2 splits; doubled to 0.221 for planning. The smallest n whose 95% half-width is at most 0.10 is 22 (half-width 0.098). At n = 22 the minimum detectable effect at 80% power and two-sided 5% is 0.138. Calculation: scripts/dev_power.py, output results/dev/power.json.
- Precision floor: if the realized 95% half-width exceeds 0.10, or any primary-level value is not finite, the result is inconclusive, never favourable.
- Discordant-pair floor: a directional outcome (A, C or B-reversed) also needs at least 11 of 22 splits with delta_s beyond 0.01 in that direction; otherwise inconclusive.
- Equivalence margin for a tie: 0.10 RMSE.
- Outcomes, decided by scripts/analyze_extension.py:
  - A (supports): CI entirely above 0.10, discordant floor met, and the paired rise in TERM's corrupted weight share (shuffle minus Gaussian) has a 95% CI above 0.
  - C (mechanism not confirmed): CI above 0.10 and floor met, but the weight-share rise CI does not lie above 0.
  - B (contradicts): CI entirely inside (-0.10, 0.10).
  - B-reversed: CI entirely below -0.10 with the floor met.
  - Inconclusive: anything else.
- Seeds: cohort split seeds 100 to 121; shuffle permutations from `default_rng([s, 7201])`; the Gaussian draws follow from `np.random.seed(s)` through the released call order. One BLAS thread.

## Secondary measures
All descriptive, with no decision attached:
- the same statistics at noise shares 0.2 and 0.8;
- TERM minus L1 test RMSE inside each condition, with 95% intervals;
- mean test RMSE per method and condition, and validation RMSE (on the corrupted validation split);
- TERM's closure of the ERM-to-Genie gap per condition, marked undefined when ERM is at or below Genie ERM on any split. Genie ERM at 0.8 did not reproduce the paper (BASELINE_FIDELITY.md), so no statement about 0.8 uses it.

## Costs
- Measured on the development slice: mean 2.74 s per TERM fit, 1.56 s per L1 fit, 0.01 s per closed-form fit, 4.33 s per worker record.
- Extension: 22 splits times 3 noise shares times 2 conditions = 132 worker calls, about 10 to 11 minutes of single-thread CPU plus process start-up and the `prt heavy` queue wait. The clean rerun costs the same again. No network, no GPU, no paid service.

## Rerun tolerance
The computation is deterministic with one BLAS thread. A clean rerun in a fresh environment built from environment/uv.lock on this laptop must reproduce every field of records.jsonl within 1e-9 absolute, except the `seconds` fields, and must reach the same outcome label. On a different machine or BLAS build the tolerance is 1e-6 absolute on test RMSE and weight shares, with the same outcome label. A rerun that does not match is reported as a non-match and not retried.

## Failure handling
- The runner refuses to start without results/freeze.json, on any seal mismatch, on a different qsar.mat hash, or if the run directory exists; results are written in exclusive mode and never overwritten.
- A worker that exits non-zero stops the run; its receipt and progress.jsonl are kept. A fix goes into a dated AMENDMENT-<n>.md and a new run name; the failed run stays.
- A diverged fit (NaN or infinite RMSE) is a result, not a retry, and makes the primary result inconclusive.
- Any change after seeing cohort outcomes is labelled exploratory.

## Validation scope
A separate validator, written by a different agent without importing src/ or scripts/, recomputes delta_s, both intervals, the sign test and the outcome label from results/runs/main/records.jsonl, refits ERM and Genie ERM in closed form for 3 cohort splits directly from qsar.mat, and must reject planted corruptions (two splits' conditions swapped, one TERM score changed, one split dropped). It does not re-run the gradient fits; the clean rerun covers those.

## Unrun
- The extension: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py main`
- Its analysis: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/analyze_extension.py main`
- The validator and the clean rerun.
- Not planned: Huber, STIR and CRR, a t sweep, the validation-selected t (IDEAS.md candidate 2) and the noise-scale sweep (candidate 3).
