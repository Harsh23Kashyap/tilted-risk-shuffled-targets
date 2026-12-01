# Baseline fidelity

Reported, Ours and Tolerance were written on 2026-12-01 before any baseline fit ran. The only fit run before this file was a timing probe (1,000 TERM steps on split seed 0 at 40% noise, test RMSE not printed). Verdict is appended after the run.

## Reported
Table 1, page 6 of arXiv 2007.01162v2: test RMSE on Drug Discovery, mean with a parenthesized spread the caption does not name (the released script prints scipy.stats.sem over 5 trials, so it is probably a standard error over 5 random splits).

| method | 20% noise | 40% noise | 80% noise |
|---|---|---|---|
| ERM | 1.87 (.05) | 2.83 (.06) | 4.74 (.06) |
| L1 | 1.15 (.07) | 1.70 (.12) | 4.78 (.08) |
| TERM, t = -2 | 1.08 (.05) | 1.10 (.04) | 1.68 (.03) |
| Genie ERM | 1.02 (.04) | 1.07 (.04) | 1.04 (.03) |

Ordering to reproduce: Genie ERM at or below TERM, and TERM below ERM, at every noise level, with the ERM minus TERM gap growing with the noise share; TERM below L1 at 40% and 80%.

## Ours
- Released authors' outputs: none. The repository's robust_regression/ folder holds only code (regression.py, create_datasets.py, crr.py, stir.py) and data (qsar.mat, abalone.data), with no logs, result files or checkpoints. So this is the smallest run that shows the ordering, not a replay of released outputs.
- Two pipelines on the same splits: (a) the released regression.py at commit ac3c01d, unmodified, launched by scripts/original_shim.py, which only puts empty modules in place of cvxpy and sklearn.datasets.california_housing (neither is called on the drug path with --cvxpy 0); (b) our reimplementation in src/term_study.py, which the extension uses.
- Development slice: split seeds 0 and 1, the first 2 of the 5 seeds the released script uses by default. If Table 1 used the defaults, these 2 splits are part of its 5-split average, so our 2-split means are not independent of it. No evaluation-cohort seed is touched (the cohort rule in PROTOCOL.md uses seeds 100 and up).
- Methods and settings: ERM (closed form), Genie ERM (closed form on the clean rows), TERM t = -2, and L1 (at 40% only), each with the script defaults: learning rate 0.1, 10,000 gradient steps, regularizer 1e-8. Appendix J.2 says the paper tuned these on validation data and does not report the values, so the defaults may differ from what produced Table 1. Huber, STIR and CRR are not run.
- Environment: Python 3.13.14, numpy 2.3.5, scipy 1.16.3, one BLAS thread. The paper's library versions are not reported.

## Tolerance
Stated before running:
1. Pipeline match: for each of the 20 values (2 seeds times 3 noise levels times ERM, TERM and Genie ERM, plus 2 seeds times L1 at 40%), our test RMSE must equal the released script's to within 1e-6 absolute. Any larger difference is fixed before the seal.
2. Ordering: on each of the 2 development splits and each noise level, TERM is below ERM and Genie ERM is at most TERM plus 0.05; ERM minus TERM grows from 20% to 40% to 80%; TERM is below L1 at 40%.
3. Level: each 2-split mean is within 0.20 RMSE of the Table 1 mean. Reading the spread as a standard error over 5 splits gives a per-split standard deviation of about 0.06 times the square root of 5, or 0.13, and a 2-split mean standard deviation near 0.10, so 0.20 is about 2 standard deviations.
4. Decision: items 1 and 2 must hold for "within tolerance". If item 3 fails for some cells while 1 and 2 hold, the difference is recorded here and the study continues, because the extension compares conditions inside our own runs. If item 2 fails, the design or the paper changes before the seal.

## Verdict
Filled 2026-12-01 after `scripts/run_baseline_dev.py` ran through `prt heavy` (actual local execution). Evidence: results/baseline/comparison.json, 10 gzip receipts in results/baseline/receipts/, results/dev/dev-records.jsonl, driver log results/logs/baseline-dev-driver.log.

Test RMSE, mean over development splits 0 and 1 (released script and our pipeline give identical values):

| method | 20% noise | 40% noise | 80% noise |
|---|---|---|---|
| ERM | 1.930 (paper 1.87) | 2.871 (2.83) | 4.798 (4.74) |
| L1 | not run | 1.361 (1.70) | not run |
| TERM, t = -2 | 1.095 (1.08) | 1.094 (1.10) | 1.528 (1.68) |
| Genie ERM | 1.029 (1.02) | 1.075 (1.07) | 1.772 (1.04) |

1. Pipeline match: within tolerance. 20 of 20 values are equal to the released script's (largest absolute difference 0.0).
2. Ordering: outside tolerance in one row. TERM is below ERM in 6 of 6 split and noise pairs, ERM minus TERM grows with the noise share on 2 of 2 splits, and TERM is below L1 at 40% on 2 of 2 splits. Genie ERM at most TERM plus 0.05 holds in 4 of 6 pairs and fails at 80% on both splits (Genie ERM 1.948 and 1.596 against TERM 1.648 and 1.407).
3. Level: 8 of 10 cells within 0.20. Outside: Genie ERM at 80% (1.772 against 1.04) and L1 at 40% (1.361 against 1.70).

Discrepancy decision (the rule in Tolerance item 4 requires a design change because item 2 failed):
- Genie ERM at 80%: with `--oracle 1 --noise 0.8` the released code fits least squares on the 654 clean training rows (3,268 minus 2,614) with 411 columns and a 1e-8 regularizer, close to interpolation, and both pipelines give 1.77. The paper's 1.04 cannot come from these defaults; the setting behind it is not reported. Design change: no endpoint, decision or claim uses Genie ERM at 80%. The revised primary endpoint (PROTOCOL.md) does not use Genie ERM at all, and the closure of the ERM-to-Genie gap is reported only as a descriptive measure, marked undefined wherever ERM is at or below Genie ERM.
- L1 at 40%: our L1 uses the released defaults (learning rate 0.1, 10,000 steps); the paper tuned per-objective settings it does not report. Our L1 is stronger than the reported one, which makes it a harder control for TERM, so it is kept unchanged.
- The paper's headline ordering for TERM against ERM and L1 is reproduced on the development slice. Label: actual local execution on 2 development splits; not a full Table 1 reproduction (Huber, STIR and CRR not run, 2 of 5 splits).
