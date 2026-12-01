# tests

test_term_study.py holds 14 unit tests: the split sizes and the N(5, 5) draw order match the released code, the shuffle corruption keeps the corrupted target values and leaves other rows untouched, the TERM gradient equals half the gradient of the tilted risk (checked numerically), tilted weights shrink for large losses, the closure definition, the runner preflight refusals (no seal, a changed file, an existing run), and the analysis decision rules (primary endpoint value, NaN fits, undefined closures, an incomplete cohort).

Run from the package folder: `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests` (expected: 14 passed). Tests that need qsar.mat are skipped when private/third_party/TERM is absent.
