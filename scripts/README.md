# scripts

Run from the package folder with `environment/.venv/bin/python -B scripts/<name>`.

- original_shim.py: runs the released robust_regression/regression.py unmodified, with empty stand-ins for the cvxpy and old scikit-learn imports it never calls on this data path.
- run_baseline_dev.py: the baseline on development splits 0 and 1, released script against our library (results/baseline/).
- dev_power.py: the discriminating-power check behind the endpoint choice (results/dev/power.json).
- fit_split.py: worker for one split, noise share and corruption; prints one JSON record.
- run_extension.py <run name>: the frozen runner. It checks the seal and the qsar.mat hash, refuses an existing run directory, and writes results/runs/<run name>/ with one gzip receipt per worker call (132 calls).
- analyze_extension.py <run name>: applies the PROTOCOL.md decision rules and writes results/runs/<run name>/analysis.json.

run_extension.py, fit_split.py and analyze_extension.py are sealed by results/freeze.json; changes go into an amendment and a new run name.
