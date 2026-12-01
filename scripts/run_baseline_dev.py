"""Baseline fidelity and the pre-seal design check, on the development slice only (split seeds 0 and 1).

results/baseline/: one receipt per released-script call and comparison.json (released script
against our pipeline, split by split, plus the BASELINE_FIDELITY.md tolerance checks).
results/dev/: our pipeline under both noise conditions, used for the discriminating-power check.
Refuses to start if either directory exists.
"""
import json
import math
import os
import re
import statistics as st
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402
import term_study as ts  # noqa: E402

DEV_SEEDS = (0, 1)
NOISES = (0.2, 0.4, 0.8)
REPO = os.path.join(PKG, "private", "third_party", "TERM", "robust_regression")
DATA = os.path.join(REPO, "data", "qsar.mat")
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
SHIM = os.path.join(PKG, "scripts", "original_shim.py")
PAPER = {"erm": {0.2: 1.87, 0.4: 2.83, 0.8: 4.74}, "l1": {0.4: 1.70},
         "term": {0.2: 1.08, 0.4: 1.10, 0.8: 1.68}, "genie": {0.2: 1.02, 0.4: 1.07, 0.8: 1.04}}
ORIGINAL_RUNS = ([("erm", "l2", r, 0) for r in NOISES] + [("term", "tilting", r, 0) for r in NOISES]
                 + [("genie", "l2", r, 1) for r in NOISES] + [("l1", "l1", 0.4, 0)])


def clean_env():
    env = {k: v for k, v in os.environ.items()
           if not re.search(r"TOKEN|SECRET|KEY|PASS|CRED|AUTH|^AWS_|^SSH_", k.upper())}
    env.update(OPENBLAS_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1", OMP_NUM_THREADS="1", PYTHONHASHSEED="0")
    return env


def run_original(base):
    out = {}
    for method, obj, ratio, oracle in ORIGINAL_RUNS:
        cmd = [PY, SHIM, REPO, "--obj", obj, "--t", "-2", "--corrupt", "1", "--noise", str(ratio),
               "--num_trials", str(len(DEV_SEEDS)), "--oracle", str(oracle), "--dataset", "drug", "--cvxpy", "0"]
        rec = integrity.run_with_receipt(cmd, os.path.join(base, "receipts", f"original-{method}-{ratio}.json.gz"),
                                         cwd=PKG, timeout=900, env=clean_env(),
                                         inputs=[os.path.join(REPO, "regression.py"), os.path.join(REPO, "create_datasets.py"), DATA, SHIM])
        if rec["returncode"] != 0:
            raise SystemExit(f"released script failed for {method} at {ratio}: {rec['stderr'][-400:]}")
        for seed, value in re.findall(r"trial (\d+), test error ([0-9.eE+-]+)", rec["stdout"]):
            out[(method, ratio, int(seed))] = float(value)
        integrity.append_progress(os.path.join(base, "progress.jsonl"),
                                  {"step": "original", "method": method, "noise": ratio, "seconds": rec["seconds"]})
    return out


def main():
    base, dev = os.path.join(PKG, "results", "baseline"), os.path.join(PKG, "results", "dev")
    os.makedirs(base)
    os.makedirs(dev)
    original = run_original(base)

    ours = []
    for seed in DEV_SEEDS:
        for ratio in NOISES:
            for condition in ts.CONDITIONS:
                rec = ts.run_split(DATA, seed, ratio, condition)
                ours.append(rec)
                with open(os.path.join(dev, "dev-records.jsonl"), "a") as f:
                    f.write(json.dumps(rec) + "\n")
                integrity.append_progress(os.path.join(dev, "progress.jsonl"),
                                          {"step": "ours", "seed": seed, "noise": ratio, "condition": condition,
                                           "seconds": rec["seconds"]})

    gauss = {(r["seed"], r["noise"]): r for r in ours if r["condition"] == "gaussian"}
    rows = [{"method": m, "noise": ratio, "seed": seed, "released": v, "ours": gauss[(seed, ratio)]["test_rmse"][m],
             "abs_diff": abs(v - gauss[(seed, ratio)]["test_rmse"][m])} for (m, ratio, seed), v in sorted(original.items())]
    match = len(rows) == 20 and all(r["abs_diff"] <= 1e-6 for r in rows)

    order = []
    for seed in DEV_SEEDS:
        gaps = []
        for ratio in NOISES:
            r = gauss[(seed, ratio)]["test_rmse"]
            order.append({"seed": seed, "noise": ratio, "term_below_erm": r["term"] < r["erm"],
                          "genie_at_most_term_plus_0.05": r["genie"] <= r["term"] + 0.05})
            gaps.append(r["erm"] - r["term"])
        order.append({"seed": seed, "erm_minus_term_grows": gaps[0] < gaps[1] < gaps[2],
                      "term_below_l1_at_0.4": gauss[(seed, 0.4)]["test_rmse"]["term"] < gauss[(seed, 0.4)]["test_rmse"]["l1"]})
    ordering = all(v for row in order for k, v in row.items() if k not in ("seed", "noise"))

    level = []
    for m, by_ratio in PAPER.items():
        for ratio, reported in by_ratio.items():
            mean = st.mean(gauss[(s, ratio)]["test_rmse"][m] for s in DEV_SEEDS)
            level.append({"method": m, "noise": ratio, "reported": reported, "dev_mean": mean,
                          "within_0.20": abs(mean - reported) <= 0.20})

    with integrity.open_new(os.path.join(base, "comparison.json")) as f:
        json.dump({"dev_seeds": DEV_SEEDS, "pipeline_rows": rows, "pipeline_match_1e-6": match,
                   "ordering_checks": order, "ordering_holds": ordering, "level_checks": level,
                   "level_cells_within": sum(c["within_0.20"] for c in level), "level_cells": len(level)}, f, indent=1)

    summary = []
    for ratio in NOISES:
        for condition in ts.CONDITIONS:
            recs = [r for r in ours if r["noise"] == ratio and r["condition"] == condition]
            summary.append({"noise": ratio, "condition": condition,
                            "mean_test_rmse": {m: st.mean(r["test_rmse"][m] for r in recs) for m in recs[0]["test_rmse"]},
                            "erm_minus_genie": [r["test_rmse"]["erm"] - r["test_rmse"]["genie"] for r in recs],
                            "term_closure": [r["term_closure"] for r in recs], "l1_closure": [r["l1_closure"] for r in recs],
                            "term_corrupted_weight_share": [r["term_corrupted_weight_share"] for r in recs]})
        diffs = []
        for seed in DEV_SEEDS:
            g = next(r for r in ours if (r["seed"], r["noise"], r["condition"]) == (seed, ratio, "gaussian"))
            s = next(r for r in ours if (r["seed"], r["noise"], r["condition"]) == (seed, ratio, "shuffle"))
            diffs.append(g["term_closure"] - s["term_closure"])
        summary.append({"noise": ratio, "paired_closure_diff_gaussian_minus_shuffle": diffs,
                        "mean": st.mean(diffs), "sd": st.stdev(diffs) if len(diffs) > 1 else math.nan})
    with integrity.open_new(os.path.join(dev, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps({"pipeline_match_1e-6": match, "ordering_holds": ordering,
                      "level_cells_within": sum(c["within_0.20"] for c in level), "level_cells": len(level)}))


if __name__ == "__main__":
    main()
