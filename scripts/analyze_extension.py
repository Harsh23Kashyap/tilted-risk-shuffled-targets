"""Primary, mechanism and secondary analysis for a sealed run (PROTOCOL.md, Analysis plan).

Usage: analyze_extension.py <run name>   reads results/runs/<run>/records.jsonl, writes analysis.json once.

Primary endpoint, per split s at the primary noise share:
    delta_s = (TERM - L1 test RMSE under shuffle) - (TERM - L1 test RMSE under Gaussian noise)
"""
import json
import math
import os
import statistics as st
import sys

from scipy import stats

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

PRIMARY_NOISE = 0.4
N_SEEDS = 22
MARGIN = 0.10
PRECISION_FLOOR = 0.10
DISCORDANT_EPS = 0.01
DISCORDANT_FLOOR = 11
CONDS = ("gaussian", "shuffle")


def _ci(values):
    n = len(values)
    if not all(math.isfinite(v) for v in values):
        return {"n": n, "mean": math.nan, "sd": math.nan, "ci95": [math.nan, math.nan], "half_width": math.inf,
                "non_finite": sum(not math.isfinite(v) for v in values)}
    mean, sd = st.mean(values), st.stdev(values)
    half = stats.t.ppf(0.975, n - 1) * sd / math.sqrt(n)
    return {"n": n, "mean": mean, "sd": sd, "ci95": [mean - half, mean + half], "half_width": half}


def summarize(records, noise):
    by = {(r["seed"], r["condition"]): r for r in records if r["noise"] == noise}
    seeds = sorted({s for s, _ in by})
    if any((s, c) not in by for s in seeds for c in CONDS):
        raise ValueError(f"unpaired records at noise {noise}")
    rs = {c: [by[(s, c)] for s in seeds] for c in CONDS}
    edge = {c: [r["test_rmse"]["term"] - r["test_rmse"]["l1"] for r in rs[c]] for c in CONDS}
    delta = [b - a for a, b in zip(edge["gaussian"], edge["shuffle"])]
    share = [b["term_corrupted_weight_share"] - a["term_corrupted_weight_share"] for a, b in zip(rs["gaussian"], rs["shuffle"])]
    gaps = {c: [r["test_rmse"]["erm"] - r["test_rmse"]["genie"] for r in rs[c]] for c in CONDS}
    out = {"noise": noise, "seeds": seeds,
           "mean_test_rmse": {c: {m: st.mean(r["test_rmse"][m] for r in rs[c]) for m in rs[c][0]["test_rmse"]} for c in CONDS},
           "term_minus_l1": {c: _ci(edge[c]) for c in CONDS},
           "delta_shuffle_minus_gaussian": _ci(delta),
           "splits_delta_above_eps": sum(d > DISCORDANT_EPS for d in delta),
           "splits_delta_below_minus_eps": sum(d < -DISCORDANT_EPS for d in delta),
           "weight_share_rise_shuffle_minus_gaussian": _ci(share),
           "erm_minus_genie_min": {c: min(gaps[c]) for c in CONDS}}
    pos, neg = out["splits_delta_above_eps"], out["splits_delta_below_minus_eps"]
    out["sign_test_p"] = stats.binomtest(pos, pos + neg).pvalue if pos + neg else None
    if all(min(gaps[c]) > 0 for c in CONDS):
        out["term_closure_mean"] = {c: st.mean(r["term_closure"] for r in rs[c]) for c in CONDS}
    else:
        out["term_closure_mean"] = "undefined: ERM at or below Genie ERM on some split"
    return out


def decide(p):
    d = p["delta_shuffle_minus_gaussian"]
    if not d["half_width"] <= PRECISION_FLOOR:
        return "inconclusive", f"95% CI half-width {d['half_width']:.3f} exceeds the floor {PRECISION_FLOOR}"
    lo, hi = d["ci95"]
    if -MARGIN < lo and hi < MARGIN:
        return "B", "TERM's edge over L1 is the same in both conditions within the margin"
    if lo > MARGIN:
        if p["splits_delta_above_eps"] < DISCORDANT_FLOOR:
            return "inconclusive", f"fewer than {DISCORDANT_FLOOR} splits where the edge shrank"
        if p["weight_share_rise_shuffle_minus_gaussian"]["ci95"][0] > 0:
            return "A", "TERM's edge over L1 shrank by more than the margin and the corrupted weight share rose"
        return "C", "TERM's edge over L1 shrank but the corrupted weight share did not rise"
    if hi < -MARGIN:
        if p["splits_delta_below_minus_eps"] < DISCORDANT_FLOOR:
            return "inconclusive", f"fewer than {DISCORDANT_FLOOR} splits where the edge grew"
        return "B-reversed", "TERM's edge over L1 grew under shuffling by more than the margin"
    return "inconclusive", "confidence interval overlaps the margin"


def analyze(records):
    primary = summarize(records, PRIMARY_NOISE)
    if len(primary["seeds"]) != N_SEEDS:
        raise ValueError(f"expected {N_SEEDS} splits at the primary noise share, got {len(primary['seeds'])}")
    primary["outcome"], primary["reason"] = decide(primary)
    secondary = [summarize(records, n) for n in sorted({r["noise"] for r in records}) if n != PRIMARY_NOISE]
    return {"primary": primary, "secondary_descriptive": secondary,
            "rules": {"margin": MARGIN, "precision_floor": PRECISION_FLOOR, "discordant_eps": DISCORDANT_EPS,
                      "discordant_floor": DISCORDANT_FLOOR, "n_seeds": N_SEEDS}}


def main():
    run = sys.argv[1]
    problems = integrity.check_seal(PKG)
    if problems:
        raise SystemExit("refusing to analyze, seal broken: " + "; ".join(problems))
    base = os.path.join(PKG, "results", "runs", run)
    with open(os.path.join(base, "records.jsonl")) as f:
        records = [json.loads(line) for line in f if line.strip()]
    result = analyze(records)
    with integrity.open_new(os.path.join(base, "analysis.json")) as f:
        json.dump(result, f, indent=1)
    print(json.dumps({"outcome": result["primary"]["outcome"], "reason": result["primary"]["reason"]}))


if __name__ == "__main__":
    main()
