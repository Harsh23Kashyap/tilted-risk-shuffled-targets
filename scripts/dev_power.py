"""Discriminating-power check on the development slice (results/dev/dev-records.jsonl only).

Writes results/dev/power.json once: per-split endpoint values for the first design (TERM closure)
and the revised design (TERM minus L1 test RMSE), and the smallest cohort whose 95% CI half-width
clears the precision floor when the development SD is doubled.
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

FLOOR = 0.10
SD_INFLATION = 2.0
NOISE = 0.4


def smallest_n(sd, floor=FLOOR, n_max=2000):
    for n in range(3, n_max):
        if stats.t.ppf(0.975, n - 1) * sd / math.sqrt(n) <= floor:
            return n
    return None


def main():
    with open(os.path.join(PKG, "results", "dev", "dev-records.jsonl")) as f:
        recs = [json.loads(line) for line in f if line.strip()]
    by = {(r["seed"], r["condition"]): r for r in recs if r["noise"] == NOISE}
    seeds = sorted({s for s, _ in by})
    closure_diff = [by[(s, "gaussian")]["term_closure"] - by[(s, "shuffle")]["term_closure"] for s in seeds]
    edge = {c: [by[(s, c)]["test_rmse"]["term"] - by[(s, c)]["test_rmse"]["l1"] for s in seeds] for c in ("gaussian", "shuffle")}
    delta = [b - a for a, b in zip(edge["gaussian"], edge["shuffle"])]
    gaps = {c: [by[(s, c)]["test_rmse"]["erm"] - by[(s, c)]["test_rmse"]["genie"] for s in seeds] for c in ("gaussian", "shuffle")}
    share = {c: [by[(s, c)]["term_corrupted_weight_share"] for s in seeds] for c in ("gaussian", "shuffle")}
    out = {"noise": NOISE, "dev_seeds": seeds, "precision_floor": FLOOR, "sd_inflation": SD_INFLATION,
           "erm_minus_genie": gaps, "term_corrupted_weight_share": share,
           "design_1_term_closure_diff": {"values": closure_diff, "sd": st.stdev(closure_diff),
                                          "n_needed": smallest_n(SD_INFLATION * st.stdev(closure_diff))},
           "design_2_term_minus_l1": edge,
           "design_2_delta_shuffle_minus_gaussian": {"values": delta, "mean": st.mean(delta), "sd": st.stdev(delta),
                                                      "n_needed": smallest_n(SD_INFLATION * st.stdev(delta))}}
    n2 = out["design_2_delta_shuffle_minus_gaussian"]["n_needed"]
    sd_plan = SD_INFLATION * st.stdev(delta)
    out["design_2_at_n"] = {"n": n2, "ci_half_width": stats.t.ppf(0.975, n2 - 1) * sd_plan / math.sqrt(n2),
                            "mde_80_power": (stats.t.ppf(0.975, n2 - 1) + stats.t.ppf(0.80, n2 - 1)) * sd_plan / math.sqrt(n2)}
    with integrity.open_new(os.path.join(PKG, "results", "dev", "power.json")) as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
