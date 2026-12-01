# Feasibility

Checked 2026-12-01 on the target laptop (Apple arm64, macOS 26, CPU only).

## Tools
- uv 0.11.31 (Homebrew), uv-managed CPython 3.13.14.
- numpy 2.3.5, scipy 1.16.3, pytest 9.2.0, plus their 6 dependencies; 9 packages in environment/uv.lock.
- Not installed: cvxpy and scikit-learn. The released regression.py imports both but calls neither with `--dataset drug --cvxpy 0`; scripts/original_shim.py supplies empty modules.

## Install commands used
```bash
cd environment
uv lock --python 3.13.14          # "Resolved 9 packages"
uv sync --frozen --python 3.13.14
.venv/bin/python -c "import sys, numpy, scipy; print(sys.version.split()[0], numpy.__version__, scipy.__version__)"
# printed: 3.13.14 2.3.5 1.16.3
```

## Lockfiles
- environment/pyproject.toml (direct pins) and environment/uv.lock (full pins with hashes). No npm and no release binaries.

## Pinned inputs
| input | revision | sha256 |
|---|---|---|
| TERM code, https://github.com/litian96/TERM | ac3c01db53b24404459ad3840efc4dcd9328eb26 (2023-11-10), MIT | see files below |
| robust_regression/regression.py | same commit | 29d00927313618c18f62a94890eda791b628c7b03c464c8d752f3905b5578543 |
| robust_regression/create_datasets.py | same commit | 4e130a1de28edc96ad992f083b1a48dfdae729c177391e25f1cbe3247ca333f6 |
| robust_regression/data/qsar.mat | same commit | b3cabe8fd388f5d44d6675e32b061fa4b134f64c1ac0c781d3313ef92653dd72 |
| paper PDF, arXiv 2007.01162v2 | v2 | b46ffa1681aa32e38faa6c043197ef59f5f40eb79d0fd930b1a727519a3c463e |

qsar.mat holds 4,085 rows and 410 feature columns; with the intercept column the design matrix has 411 columns. The paper's "411 features" (Appendix J.1) matches only if it counts the intercept, which is not confirmed.

## Preflight
- Unit tests: `environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests` printed "12 passed in 1.75s" (after one fix: the first run expected 412 columns and failed on the real 411).
- Timing probe (actual local execution, through `prt heavy`): 1,000 TERM gradient steps on split seed 0 with 40% Gaussian noise took 0.189 s, ERM 0.016 s. A 10,000-step fit is therefore about 2 s. Rows: 3,268 train (1,307 corrupted at 40%), 408 validation, 409 test.
- Fit budget for the extension: 20 splits times 3 noise shares times 2 conditions = 120 worker calls, each with 2 gradient fits (TERM and L1), about 240 fits or 8 to 10 minutes of CPU, plus process start-up. The heavy queue wait is separate and was 2 minutes 41 seconds for the probe.
- Disk: the environment is the only large item (numpy and scipy wheels); data is the 100 KB qsar.mat in the repository clone.
