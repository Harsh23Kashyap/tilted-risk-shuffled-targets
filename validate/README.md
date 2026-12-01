# validate

Written separately from the study code; nothing here imports from src/ or scripts/.

- validate_extension.py [run name]: reads results/runs/<run name>/records.jsonl, the receipts and qsar.mat, recomputes the primary endpoint, both intervals, the sign test and the outcome label, refits ERM and Genie ERM in closed form for 3 splits, and runs planted corruptions. Writes results/<run name>-validation.json (default run name: main).
- compare_rerun.py <run name> [--write]: compares a rerun with the main run by the PROTOCOL.md Rerun tolerance (1e-9 absolute, `seconds` fields excluded, same outcome label). With --write it creates results/rerun.json in exclusive mode, so the first rerun record is never replaced.

Run from the package folder with `environment/.venv/bin/python -B validate/<name>`.
