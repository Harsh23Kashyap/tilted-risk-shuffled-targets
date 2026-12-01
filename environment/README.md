# Environment

One uv project, CPU only, no compiled code of our own.

- Python 3.13.14 (uv-managed CPython), numpy 2.3.5, scipy 1.16.3, pytest 9.2.0. All pins and hashes are in uv.lock (9 packages).
- Built with uv 0.11.31 on macOS 26 (Darwin 25.6.0), Apple arm64.

## Fresh machine

```bash
cd environment
uv python install 3.13.14
uv sync --frozen --python 3.13.14
.venv/bin/python -c "import numpy, scipy; print(numpy.__version__, scipy.__version__)"   # 2.3.5 1.16.3
```

## Inputs that are not installed by uv
- The released TERM code and data: `git clone https://github.com/litian96/TERM private/third_party/TERM` then `git -C private/third_party/TERM checkout ac3c01db53b24404459ad3840efc4dcd9328eb26`. MIT License.
- robust_regression/data/qsar.mat must hash to sha256 b3cabe8fd388f5d44d6675e32b061fa4b134f64c1ac0c781d3313ef92653dd72.
- cvxpy and scikit-learn are not installed: the released script imports them but never calls them on the drug data path, and scripts/original_shim.py puts empty modules in their place.

## Running
Every fit runs with one BLAS thread (`OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1`). scripts/fit_split.py sets these itself and the runners pass them to every subprocess; for scripts/run_baseline_dev.py, whose own process also fits, they were set on the command line. Launch long runs through the toolkit queue: `cd ../../toolkit && python3 -m prt heavy -- <command>`.
