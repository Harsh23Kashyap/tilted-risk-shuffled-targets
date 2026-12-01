"""Fit ERM, Genie ERM, TERM and L1 on one split for one noise share and condition; print one JSON record.

Usage: fit_split.py <qsar.mat> <seed> <noise share> <gaussian|shuffle>
"""
import json
import os
import sys

for _var in ("OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[_var] = "1"

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import term_study as ts  # noqa: E402


def main():
    data, seed, ratio, condition = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    print(json.dumps(ts.run_split(data, seed, ratio, condition)))


if __name__ == "__main__":
    main()
