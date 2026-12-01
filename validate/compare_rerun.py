"""Compare a clean rerun with the sealed main run by the PROTOCOL.md Rerun tolerance rule.

Usage: compare_rerun.py <rerun name> [--write]

Every records.jsonl field except `seconds` must match within 1e-9 absolute (integers, strings and
nulls exactly), in the same order, and both runs must reach the same outcome label. With --write the
result goes to results/rerun.json in exclusive mode, so a first rerun record is never replaced.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate_extension import PKG, PRIMARY_NOISE, recompute, sha256_file  # noqa: E402

TOL = 1e-9
EXCLUDED = ("seconds",)


def flatten(rec, prefix=""):
    out = {}
    for k, v in rec.items():
        if isinstance(v, dict):
            out.update(flatten(v, f"{prefix}{k}."))
        else:
            out[f"{prefix}{k}"] = v
    return out


def load(run):
    with open(os.path.join(PKG, "results", "runs", run, "records.jsonl")) as f:
        return [json.loads(line) for line in f if line.strip()]


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    rerun, write = sys.argv[1], "--write" in sys.argv[2:]
    a, b = load("main"), load(rerun)
    diffs, compared, excluded, worst, nan_pairs = [], set(), set(), 0.0, 0
    if len(a) != len(b):
        diffs.append(f"record count {len(a)} in main, {len(b)} in {rerun}")
    for i, (ra, rb) in enumerate(zip(a, b)):
        fa, fb = flatten(ra), flatten(rb)
        where = f"line {i + 1} s{ra.get('seed')}-n{ra.get('noise')}-{ra.get('condition')}"
        if set(fa) != set(fb):
            diffs.append(f"{where}: field sets differ {sorted(set(fa) ^ set(fb))}")
        for k in sorted(set(fa) & set(fb)):
            if k.split(".")[0] in EXCLUDED:
                excluded.add(k)
                continue
            compared.add(k)
            va, vb = fa[k], fb[k]
            if isinstance(va, float) and isinstance(vb, float):
                # NaN is the protocol's marker for an undefined closure, so NaN in both runs is a match.
                if math.isnan(va) and math.isnan(vb):
                    nan_pairs += 1
                    continue
                d = abs(va - vb) if math.isfinite(va) and math.isfinite(vb) else (0.0 if va == vb else math.inf)
                worst = max(worst, d)
                if d > TOL:
                    diffs.append(f"{where} {k}: {va!r} against {vb!r}")
            elif va != vb or type(va) is not type(vb):
                diffs.append(f"{where} {k}: {va!r} against {vb!r}")
    labels = {}
    for run in ("main", rerun):
        with open(os.path.join(PKG, "results", "runs", run, "analysis.json")) as f:
            labels[run] = json.load(f)["primary"]["outcome"]
    recs = {(r["seed"], r["noise"], r["condition"]): r for r in b}
    labels[f"{rerun} recomputed by validate_extension.py"] = recompute(recs)[PRIMARY_NOISE]["outcome"]
    if len(set(labels.values())) != 1:
        diffs.append(f"outcome labels differ: {labels}")
    receipts = os.path.join(PKG, "results", "runs", rerun, "receipts")
    pycache = os.path.join(PKG, "private", "rerun-empty-pycache")
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        lock_sealed = json.load(f)["files"]["environment/uv.lock"]
    result = {
        "label": "clean rerun",
        "environment": ("the locked environment/.venv (no new build; environment/uv.lock sha256 "
                        f"{'matches' if sha256_file(os.path.join(PKG, 'environment', 'uv.lock')) == lock_sealed else 'DIFFERS FROM'}"
                        " the seal), python -B with PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX pointed at an empty"
                        " directory so no existing bytecode was read, UV_NO_CACHE=1, one BLAS thread set by the runner"),
        "commands": [
            "cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env "
            "PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=../../projects/"
            "study-072/private/rerun-empty-pycache UV_NO_CACHE=1 ../../"
            "projects/study-072/environment/.venv/bin/python -B ../../"
            f"projects/study-072/scripts/run_extension.py {rerun}",
            "/usr/bin/env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=~/workspace/Personal/"
            "professor-research/projects/study-072/private/rerun-empty-pycache ~/workspace/Personal/"
            "professor-research/projects/study-072/environment/.venv/bin/python -B ~/workspace/Personal/"
            f"professor-research/projects/study-072/scripts/analyze_extension.py {rerun}",
        ],
        "notes": ("the analysis step ran outside the heavy queue: it reads 132 records and computes intervals in"
                  " seconds of CPU, and the queue had held a 4 s validator job for 26 minutes"),
        "runs_compared": {"main": f"results/runs/main/records.jsonl sha256 {sha256_file(os.path.join(PKG, 'results', 'runs', 'main', 'records.jsonl'))}",
                          rerun: f"results/runs/{rerun}/records.jsonl sha256 {sha256_file(os.path.join(PKG, 'results', 'runs', rerun, 'records.jsonl'))}"},
        "records_compared": min(len(a), len(b)),
        "receipts": len(os.listdir(receipts)),
        "compared": sorted(compared) + ["primary.outcome"],
        "excluded_fields": sorted(excluded),
        "tolerances": {"float fields": f"{TOL} absolute", "integers, strings, nulls": "exact",
                       "record order": "exact", "outcome label": "exact"},
        "max_abs_difference": worst,
        "undefined_closure_values_nan_in_both": nan_pairs,
        "outcome_labels": labels,
        "bytecode_cache_dir_empty_after": os.listdir(pycache) == [] if os.path.isdir(pycache) else None,
        "matched": not diffs,
        "differences": diffs,
    }
    text = json.dumps(result, indent=1) + "\n"
    print(text)
    if write:
        with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
            f.write(text)
    return 0 if not diffs else 1


if __name__ == "__main__":
    sys.exit(main())
