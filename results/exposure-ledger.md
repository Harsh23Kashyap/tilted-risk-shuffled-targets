# Exposure ledger

What any agent saw before the seal. The evaluation cohort (split seeds 100 and up, rule in PROTOCOL.md) is not touched before the seal.

| date | who | what was run or read | splits | outputs seen |
|---|---|---|---|---|
| 2026-12-01 | reader stage | paper Table 1, Table 5, Figures 11 to 14; released code read, not run | none | reported numbers only |
| 2026-12-01 | analyst stage | timing probe: src/term_study.py, 1,000 TERM steps, 40% Gaussian noise | seed 0 | row counts (3,268 train, 1,307 corrupted, 409 test) and fit time (0.189 s); no RMSE printed |
| 2026-12-01 | analyst stage | scripts/run_baseline_dev.py: released script and our pipeline, both noise conditions, ERM, Genie ERM, TERM, L1 at 20%, 40%, 80% | seeds 0 and 1 (development slice) | all test and validation RMSE, closures and weight shares in results/baseline/ and results/dev/ |
| 2026-12-01 | analyst stage | the driver exited 1 at its last step (statistics.stdev on a NaN closure at 80% shuffle, where ERM beat Genie ERM); comparison.json and all 12 development records were already written and are kept; results/dev/summary.json was never written | seeds 0 and 1 | traceback in results/logs/baseline-dev-driver.log |
| 2026-12-01 | analyst stage | scripts/dev_power.py: discriminating-power calculation from the kept development records; the closure endpoint needed 572 splits, so the endpoint was changed to TERM minus L1 (22 splits) before the seal | seeds 0 and 1 | results/dev/power.json |
| 2026-12-01 | analyst stage | unit tests on synthetic records and on the data loader (no fits on cohort seeds) | seeds 0 and 3 for loader checks only | pass or fail only |
