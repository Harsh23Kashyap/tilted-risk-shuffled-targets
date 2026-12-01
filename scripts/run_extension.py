"""Sealed runner for the label-noise extension (PROTOCOL.md).

Usage: run_extension.py <run name>      e.g. main, rerun-1

Checks results/freeze.json before starting, refuses to reuse a run directory, runs one subprocess per
(split seed, noise share, condition) with a gzip receipt each, and appends progress as JSONL.
"""
import json
import os
import re
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

COHORT_SEEDS = tuple(range(100, 122))
NOISES = (0.4, 0.2, 0.8)
CONDITIONS = ("gaussian", "shuffle")
DATA_REL = "private/third_party/TERM/robust_regression/data/qsar.mat"
DATA_SHA256 = "b3cabe8fd388f5d44d6675e32b061fa4b134f64c1ac0c781d3313ef92653dd72"
PY_REL = "environment/.venv/bin/python"


def clean_env():
    env = {k: v for k, v in os.environ.items()
           if not re.search(r"TOKEN|SECRET|KEY|PASS|CRED|AUTH|^AWS_|^SSH_", k.upper())}
    env.update(OPENBLAS_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1", OMP_NUM_THREADS="1", PYTHONHASHSEED="0")
    return env


def preflight(pkg, run_name):
    """Reasons not to start; empty when the seal is intact, the data hash matches and the run is new."""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", run_name):
        return [f"bad run name {run_name!r}"]
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        return ["no seal: results/freeze.json is missing"]
    problems = [f"seal broken: {p}" for p in integrity.check_seal(pkg)]
    data = os.path.join(pkg, DATA_REL)
    if not os.path.exists(data):
        problems.append(f"missing data {DATA_REL}")
    elif integrity.sha256_file(data) != DATA_SHA256:
        problems.append("qsar.mat hash differs from the protocol")
    if os.path.exists(os.path.join(pkg, "results", "runs", run_name)):
        problems.append(f"results/runs/{run_name} exists; results are never overwritten")
    return problems


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    run_name = sys.argv[1]
    problems = preflight(PKG, run_name)
    if problems:
        raise SystemExit("refusing to run:\n" + "\n".join(problems))
    out = os.path.join(PKG, "results", "runs", run_name)
    os.makedirs(os.path.join(out, "receipts"))
    data = os.path.join(PKG, DATA_REL)
    worker = os.path.join(PKG, "scripts", "fit_split.py")
    with integrity.open_new(os.path.join(out, "records.jsonl")) as records:
        for seed in COHORT_SEEDS:
            for ratio in NOISES:
                for condition in CONDITIONS:
                    tag = f"s{seed}-n{ratio}-{condition}"
                    rec = integrity.run_with_receipt(
                        [os.path.join(PKG, PY_REL), worker, data, str(seed), str(ratio), condition],
                        os.path.join(out, "receipts", f"{tag}.json.gz"), cwd=PKG, timeout=900, env=clean_env(),
                        inputs=[data, worker, os.path.join(PKG, "src", "term_study.py")])
                    ok = rec["returncode"] == 0
                    integrity.append_progress(os.path.join(out, "progress.jsonl"),
                                              {"tag": tag, "ok": ok, "seconds": rec["seconds"]})
                    if not ok:
                        raise SystemExit(f"{tag} failed (exit {rec['returncode']}); receipt kept")
                    records.write(rec["stdout"].strip().splitlines()[-1] + "\n")
                    records.flush()
    print(f"done: {len(COHORT_SEEDS) * len(NOISES) * len(CONDITIONS)} fits in results/runs/{run_name}")


if __name__ == "__main__":
    main()
