# Findings: TERM against L1 when corrupted targets are shuffled

Paper: Tilted Empirical Risk Minimization (Li, Beirami, Sanjabi, Smith, ICLR 2021, arXiv 2007.01162v2), Table 1, Drug Discovery linear regression. Code: the authors' MIT-licensed repository at commit ac3c01d. Every result below comes from runs on one laptop on 2026-12-01 under a protocol frozen before the evaluation run (results/freeze.json, 19:55 +0530).

## Primary result

At 40% target corruption, over 22 of 22 evaluation splits (seeds 100 to 121), TERM's test RMSE edge over L1 shrank by a mean of 0.296 when the corrupted targets were shuffled among the corrupted rows instead of replaced with N(5, 5) draws. The 95% t interval is 0.255 to 0.336 (half-width 0.041, inside the 0.10 precision floor), so the whole interval lies above the frozen target of 0.10. The shrink was above 0.01 on 22 of 22 splits and below -0.01 on 0 of 22 (exact two-sided sign test p = 4.8e-7). The frozen analysis script labels this outcome A. Label: actual local execution.

Mechanism check: of TERM's total weight, the 1,307 corrupted rows (out of 3,268 training rows) received 0.079 under N(5, 5) noise and 0.260 under shuffling; uniform weights would give 0.400. The paired rise is 0.181 (95% interval 0.177 to 0.184). This is the direction the paper's Lemma 1 predicts when corrupted rows no longer have larger losses than clean rows.

## The control beside it

L1 loss got the same data, optimizer and 10,000-step budget and no knowledge of which rows are corrupted. TERM minus L1 test RMSE at 40% (negative means TERM is better):

| condition | TERM minus L1 | 95% interval | splits where TERM is worse than L1 |
|---|---|---|---|
| N(5, 5) replacement (the paper's corruption) | -0.190 | -0.225 to -0.154 | 0 of 22 |
| shuffled targets | 0.106 | 0.071 to 0.141 | 21 of 22 |

The edge reversed rather than only shrinking. Mean test RMSE over the same 22 splits:

| method | N(5, 5) | shuffled |
|---|---|---|
| ERM | 2.816 | 1.200 |
| TERM, t = -2 | 1.158 | 1.205 |
| L1 | 1.348 | 1.099 |
| Genie ERM (oracle, clean rows only) | 1.080 | 1.080 |

Secondary, descriptive only: the same shrink was 0.063 at 20% corruption (0.039 to 0.087) and 2.763 at 80% (2.634 to 2.892).

## Baseline check against the paper

On 2 development splits, the released script and our reimplementation agree on 20 of 20 test RMSE values (largest difference 0.0). TERM and ERM land within 0.20 RMSE of Table 1 at all 3 noise shares, for example TERM 1.094 at 40% against the paper's 1.10. Two cells differ under the released defaults: L1 at 40% gave 1.361 against the paper's 1.70, and Genie ERM at 80% gave 1.772 against 1.04. The paper tuned per-objective settings it does not report, and at 80% the released oracle fits 654 clean rows with 411 columns, so we read both as differences in setup. Nothing in the primary result uses Genie ERM at 80%, and the stronger L1 makes the control harder for TERM. Label: actual local execution.

## Checks on the result

- A validator written separately from the protocol and the raw outputs (it imports nothing from src/ or scripts/) passed 9 of 9 checks, recomputed the mean shrink as 0.2957 (0.2550 to 0.3363) and outcome A, refit ERM and Genie ERM in closed form for 3 splits (36 fits, largest difference 0), and rejected 7 of 7 planted corruptions. Label: separately implemented local validation.
- A second run of the full extension (rerun-1) reproduced 132 of 132 records with a largest absolute difference of 0.0 over 25 compared fields (the 4 timing fields excluded) and outcome A. Label: clean rerun. It ran in the existing locked environment, not a freshly built one.

## What failed

- The first primary endpoint, TERM's closure of the ERM-to-Genie gap, would have needed 572 splits to clear the precision floor, because shuffling barely hurts ERM. It was replaced before the protocol was frozen.
- The development driver exited 1 at its final summary step (a standard deviation over an undefined closure at 80% shuffle). All 12 development records and the comparison file were written first and are kept.
- The first validator run reported failure: its closure check treated the protocol's NaN marker for an undefined closure as a mismatch (52 values). The check was fixed and run again; the first run's console output was not kept.

## Limits

- One dataset (4,085 compounds, 411 features), one tilt (t = -2), one control (L1) and the released default learning rate of 0.1, with no tuning for either method.
- Shuffling among corrupted rows is one model of plausible-value corruption, not every kind of label error.
- The protocol was frozen locally, not pre-registered in public.
- The rerun shows the code and data give identical numbers inside one installed environment, not after a rebuild.
- The baseline check used 2 development splits and did not run the Huber, STIR or CRR rows.
- Nothing here bears on the paper's classification, fairness, hierarchical or federated experiments.

## Unrun

- A rerun in a freshly built environment from environment/uv.lock (run name rerun-2): `cd ./environment && mv .venv ./private/venv-before-rerun-2 && uv sync --frozen --no-cache --python 3.13.14 && cd <workspace>/toolkit && python3 -m prt heavy -- /usr/bin/env PYTHONDONTWRITEBYTECODE=1 ./environment/.venv/bin/python -B ./scripts/run_extension.py rerun-2`, then `validate/compare_rerun.py rerun-2` with a new output name.
- Huber, STIR and CRR rows of Table 1, other tilts, other learning rates, and the two other extension ideas in IDEAS.md. No commands were written for these.
