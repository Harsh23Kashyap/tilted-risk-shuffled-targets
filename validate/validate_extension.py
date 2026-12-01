"""Independent validator for one sealed extension run (PROTOCOL.md, Validation scope).

Usage: validate_extension.py [run name]      default: main

Reads results/runs/<run>/records.jsonl, progress.jsonl, receipts/ and analysis.json, results/freeze.json
and qsar.mat. Writes results/<run>-validation.json. Imports nothing from src/ or scripts/; every
definition below comes from PROTOCOL.md and the released TERM loader (commit ac3c01d, MIT).
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys

import numpy as np
from scipy.io import loadmat
from scipy.stats import t as student_t

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_REL = "private/third_party/TERM/robust_regression/data/qsar.mat"
DATA_SHA256 = "b3cabe8fd388f5d44d6675e32b061fa4b134f64c1ac0c781d3313ef92653dd72"
SEEDS = tuple(range(100, 122))
NOISES = (0.4, 0.2, 0.8)
CONDITIONS = ("gaussian", "shuffle")
METHODS = ("erm", "genie", "term", "l1")
N_ROWS, N_TRAIN, N_VAL, N_TEST = 4085, 3268, 408, 409
PRIMARY_NOISE = 0.4
MARGIN, PRECISION_FLOOR, EPS, DISCORDANT_FLOOR = 0.10, 0.10, 0.01, 11
RIDGE = 1e-8
REFIT_SEEDS = (100, 110, 121)
REFIT_TOL = 1e-8
UNDEFINED = "undefined"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def tag(seed, noise, condition):
    return f"s{seed}-n{noise}-{condition}"


def load_inputs(run):
    base = os.path.join(PKG, "results", "runs", run)
    with open(os.path.join(base, "records.jsonl")) as f:
        records = [line.rstrip("\n") for line in f if line.strip()]
    with open(os.path.join(base, "progress.jsonl")) as f:
        progress = [json.loads(line) for line in f if line.strip()]
    receipts = {}
    for name in sorted(os.listdir(os.path.join(base, "receipts"))):
        with gzip.open(os.path.join(base, "receipts", name)) as f:
            receipts[name[:-len(".json.gz")]] = json.loads(f.read())
    with open(os.path.join(base, "analysis.json")) as f:
        analysis = json.load(f)
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        freeze = json.load(f)
    return {"records": records, "progress": progress, "receipts": receipts, "analysis": analysis, "freeze": freeze}


def input_hashes(run):
    rels = [f"results/runs/{run}/{n}" for n in ("records.jsonl", "progress.jsonl", "analysis.json")]
    rels += ["results/freeze.json", DATA_REL]
    rdir = f"results/runs/{run}/receipts"
    rels += [f"{rdir}/{n}" for n in sorted(os.listdir(os.path.join(PKG, rdir)))]
    return {r: sha256_file(os.path.join(PKG, r)) for r in rels}


def load_qsar():
    m = loadmat(os.path.join(PKG, DATA_REL))
    x = np.concatenate((m["X_train"], m["X_test"]), axis=0)
    y = np.concatenate((m["y_train"], m["y_test"]), axis=0).flatten()
    return np.concatenate((x, np.ones((x.shape[0], 1))), axis=1), y


def split(x, y, seed, noise, condition):
    """Permutation, 3268/408/409 split and corruption, as PROTOCOL.md Data describes."""
    np.random.seed(seed)
    perm = np.random.permutation(len(y))
    x, y = x[perm], y[perm].copy()
    xtr, ytr = x[:N_TRAIN], y[:N_TRAIN].copy()
    xva, yva = x[N_TRAIN:N_TRAIN + N_VAL], y[N_TRAIN:N_TRAIN + N_VAL].copy()
    xte, yte = x[N_TRAIN + N_VAL:], y[N_TRAIN + N_VAL:].copy()
    k, kv = int(N_TRAIN * noise), int(N_VAL * noise)
    clean_tr = (xtr[k:], ytr[k:].copy())
    if condition == "gaussian":
        ytr[:k] = np.random.normal(5, 5, k)
        yva[:kv] = np.random.normal(5, 5, kv)
    else:
        rng = np.random.default_rng([seed, 7201])
        ytr[:k] = ytr[:k][rng.permutation(k)]
        yva[:kv] = yva[:kv][rng.permutation(kv)]
    return (xtr, ytr), clean_tr, (xva, yva), (xte, yte), k


def closed_form(x, y):
    return np.dot(np.dot(np.linalg.inv(np.dot(x.T, x) + RIDGE * np.identity(x.shape[1])), x.T), y)


def rmse(x, y, theta):
    return float(np.sqrt(np.mean((np.dot(x, theta) - y) ** 2)))


def summarize(values):
    n = len(values)
    mean = sum(values) / n
    sd = math.sqrt(sum((v - mean) ** 2 for v in values) / (n - 1))
    half = float(student_t.ppf(0.975, n - 1)) * sd / math.sqrt(n)
    return {"n": n, "mean": mean, "sd": sd, "ci95": [mean - half, mean + half], "half_width": half}


def sign_test(above, below):
    m, k = above + below, min(above, below)
    if m == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(m, i) for i in range(k + 1)) / 2 ** m)


def recompute(recs):
    """Statistics per noise share from PROTOCOL.md Analysis plan and Secondary measures."""
    out = {}
    for noise in NOISES:
        seeds = sorted({s for (s, n, _c) in recs if n == noise})
        pairs = [s for s in seeds if all((s, noise, c) in recs for c in CONDITIONS)]
        r = {c: [recs[(s, noise, c)] for s in pairs] for c in CONDITIONS}
        tml = {c: [x["test_rmse"]["term"] - x["test_rmse"]["l1"] for x in r[c]] for c in CONDITIONS}
        delta = [a - b for a, b in zip(tml["shuffle"], tml["gaussian"])]
        rise = [a["term_corrupted_weight_share"] - b["term_corrupted_weight_share"]
                for a, b in zip(r["shuffle"], r["gaussian"])]
        above, below = sum(d > EPS for d in delta), sum(d < -EPS for d in delta)
        gap = {c: [x["test_rmse"]["erm"] - x["test_rmse"]["genie"] for x in r[c]] for c in CONDITIONS}
        if min(min(gap[c]) for c in CONDITIONS) <= 0:
            closure = UNDEFINED
        else:
            closure = {c: sum((x["test_rmse"]["erm"] - x["test_rmse"]["term"]) / g for x, g in zip(r[c], gap[c]))
                       / len(pairs) for c in CONDITIONS}
        out[noise] = {
            "noise": noise, "seeds": pairs,
            "mean_test_rmse": {c: {m: sum(x["test_rmse"][m] for x in r[c]) / len(pairs) for m in METHODS}
                               for c in CONDITIONS},
            "term_minus_l1": {c: summarize(tml[c]) for c in CONDITIONS},
            "delta_shuffle_minus_gaussian": summarize(delta),
            "splits_delta_above_eps": above, "splits_delta_below_minus_eps": below,
            "weight_share_rise_shuffle_minus_gaussian": summarize(rise),
            "erm_minus_genie_min": {c: min(gap[c]) for c in CONDITIONS},
            "sign_test_p": sign_test(above, below),
            "term_closure_mean": closure,
        }
    p = out[PRIMARY_NOISE]
    p["outcome"] = outcome(p, [recs[(s, PRIMARY_NOISE, c)] for s in p["seeds"] for c in CONDITIONS])
    return out


def outcome(p, primary_records):
    d, w = p["delta_shuffle_minus_gaussian"], p["weight_share_rise_shuffle_minus_gaussian"]
    values = [v for x in primary_records for v in x["test_rmse"].values()]
    values += [x["term_corrupted_weight_share"] for x in primary_records]
    if len(p["seeds"]) != len(SEEDS) or not all(math.isfinite(v) for v in values) or d["half_width"] > PRECISION_FLOOR:
        return "inconclusive"
    lo, hi = d["ci95"]
    if lo > MARGIN and p["splits_delta_above_eps"] >= DISCORDANT_FLOOR:
        return "A" if w["ci95"][0] > 0 else "C"
    if lo > -MARGIN and hi < MARGIN:
        return "B"
    if hi < -MARGIN and p["splits_delta_below_minus_eps"] >= DISCORDANT_FLOOR:
        return "B-reversed"
    return "inconclusive"


def compare(reported, mine, path, out):
    """Walk the reported analysis; every leaf we recomputed must agree to 1e-9 relative."""
    if isinstance(reported, dict):
        if not isinstance(mine, dict):
            out["mismatch"].append(f"{path}: reported a table, recomputed {mine!r}")
            return
        for k, v in reported.items():
            if k == "reason":
                out["skipped"].append(f"{path}.{k}")
            elif k not in mine:
                out["mismatch"].append(f"{path}.{k}: not recomputable")
            else:
                compare(v, mine[k], f"{path}.{k}", out)
    elif isinstance(reported, list):
        if not isinstance(mine, list) or len(mine) != len(reported):
            out["mismatch"].append(f"{path}: length {len(reported)} reported, recomputed {mine!r}")
            return
        for i, (a, b) in enumerate(zip(reported, mine)):
            compare(a, b, f"{path}[{i}]", out)
    elif isinstance(reported, str):
        out["compared"] += 1
        same = reported == mine or (isinstance(mine, str) and mine == UNDEFINED and reported.startswith(UNDEFINED))
        if not same:
            out["mismatch"].append(f"{path}: reported {reported!r}, recomputed {mine!r}")
    else:
        out["compared"] += 1
        if isinstance(mine, str) or mine is None or not math.isclose(reported, mine, rel_tol=1e-9, abs_tol=1e-12):
            out["mismatch"].append(f"{path}: reported {reported!r}, recomputed {mine!r}")


def run_checks(inp, qsar):
    checks = []

    def add(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    parsed = []
    for line in inp["records"]:
        try:
            parsed.append(json.loads(line))
        except ValueError:
            parsed.append(None)
    add("records parse as JSON", all(parsed), f"{sum(p is not None for p in parsed)} of {len(parsed)} lines parse")
    parsed = [p for p in parsed if p]
    keys = [(p["seed"], p["noise"], p["condition"]) for p in parsed]
    expected = {(s, n, c) for s in SEEDS for n in NOISES for c in CONDITIONS}
    dup = len(keys) - len(set(keys))
    missing, extra = sorted(expected - set(keys)), sorted(set(keys) - expected)
    add("cohort membership: seeds 100 to 121 x 3 noise shares x 2 conditions, each once",
        not dup and not missing and not extra,
        f"{len(keys)} records against {len(expected)} expected; duplicates {dup}; missing {missing[:4]}; extra {extra[:4]}")
    recs = dict(zip(keys, parsed))

    ptags = [p.get("tag") for p in inp["progress"]]
    order_ok = ptags == [tag(*k) for k in keys] and all(p.get("ok") is True for p in inp["progress"])
    add("record order equals progress.jsonl order, every call ok", order_ok,
        f"{len(ptags)} progress lines, {len(keys)} records")

    bad = []
    for k, p in zip(keys, parsed):
        r = inp["receipts"].get(tag(*k))
        if r is None:
            bad.append(f"{tag(*k)}: no receipt")
            continue
        if r.get("returncode") != 0 or r.get("timed_out"):
            bad.append(f"{tag(*k)}: returncode {r.get('returncode')}")
        if [str(x) for x in r["cmd"][-3:]] != [str(k[0]), str(k[1]), k[2]]:
            bad.append(f"{tag(*k)}: receipt arguments {r['cmd'][-3:]}")
        lines = r.get("stdout", "").strip().splitlines()
        if not lines or json.loads(lines[-1]) != p:
            bad.append(f"{tag(*k)}: record differs from the receipt's printed output")
    if len(inp["receipts"]) != len(expected):
        bad.append(f"{len(inp['receipts'])} receipts against {len(expected)} calls")
    add("every record equals its receipt's printed output (identity, arguments, exit 0)", not bad,
        f"{len(bad)} problems" + (f": {bad[:3]}" if bad else f"; {len(keys)} records checked"))

    sealed = inp["freeze"]["files"]
    hash_bad = []
    if sha256_file(os.path.join(PKG, DATA_REL)) != DATA_SHA256:
        hash_bad.append("qsar.mat hash differs from PROTOCOL.md")
    want = {"qsar.mat": DATA_SHA256, "fit_split.py": sealed["scripts/fit_split.py"],
            "term_study.py": sealed["src/term_study.py"]}
    for t_, r in inp["receipts"].items():
        for path, h in r.get("input_sha256", {}).items():
            if want.get(os.path.basename(path)) != h:
                hash_bad.append(f"{t_}: {os.path.basename(path)}")
    for rel, h in sealed.items():
        if sha256_file(os.path.join(PKG, rel)) != h:
            hash_bad.append(f"sealed file changed: {rel}")
    add("hashes: qsar.mat, receipt inputs and the 8 sealed files match PROTOCOL.md and results/freeze.json",
        not hash_bad, f"{len(hash_bad)} mismatches" + (f": {hash_bad[:3]}" if hash_bad else ""))

    id_bad, undefined_closures = [], 0
    for k, p in recs.items():
        s, noise, c = k
        if (p["n_train"], p["n_test"], p["n_corrupted_train"]) != (N_TRAIN, N_TEST, int(N_TRAIN * noise)):
            id_bad.append(f"{tag(*k)}: sizes")
        if (p["t"], p["lr"], p["num_iters"]) != (-2.0, 0.1, 10000):
            id_bad.append(f"{tag(*k)}: settings")
        if not all(isinstance(p["steps"][m], int) and 0 < p["steps"][m] <= 10000 for m in ("term", "l1")):
            id_bad.append(f"{tag(*k)}: steps")
        vals = list(p["test_rmse"].values()) + list(p["val_rmse"].values())
        if not all(isinstance(v, float) and math.isfinite(v) and v > 0 for v in vals):
            id_bad.append(f"{tag(*k)}: non-finite RMSE")
        if not 0 <= p["term_corrupted_weight_share"] <= 1:
            id_bad.append(f"{tag(*k)}: weight share outside [0, 1]")
        tr = p["test_rmse"]
        gap = tr["erm"] - tr["genie"]
        undefined_closures += gap <= 0
        for m in ("term", "l1"):
            stored = p[f"{m}_closure"]
            # PROTOCOL.md Secondary measures: closure is undefined (stored as NaN) when ERM is at or below Genie ERM.
            ok = math.isnan(stored) if gap <= 0 else math.isclose(stored, (tr["erm"] - tr[m]) / gap,
                                                                    rel_tol=1e-9, abs_tol=1e-12)
            if not ok:
                id_bad.append(f"{tag(*k)}: {m}_closure")
        other = recs.get((s, noise, "shuffle" if c == "gaussian" else "gaussian"))
        if other and other["test_rmse"]["genie"] != tr["genie"]:
            id_bad.append(f"{tag(*k)}: Genie test RMSE differs between conditions")
    add("record identities: sizes, settings, finite values, closures, Genie equal across conditions",
        not id_bad, f"{len(id_bad)} problems" + (f": {id_bad[:3]}" if id_bad else f" in {len(recs)} records")
        + f"; {undefined_closures} records have ERM at or below Genie ERM and NaN closures, as the protocol requires")

    worst, refit_bad, n_fit = 0.0, [], 0
    x, y = qsar
    for s in REFIT_SEEDS:
        for noise in NOISES:
            for c in CONDITIONS:
                if (s, noise, c) not in recs:
                    refit_bad.append(f"{tag(s, noise, c)}: missing")
                    continue
                (xtr, ytr), (xg, yg), (xva, yva), (xte, yte), _k = split(x, y, s, noise, c)
                p = recs[(s, noise, c)]
                for m, theta in (("erm", closed_form(xtr, ytr)), ("genie", closed_form(xg, yg))):
                    n_fit += 1
                    for field, xs, ys in (("test_rmse", xte, yte), ("val_rmse", xva, yva)):
                        diff = abs(rmse(xs, ys, theta) - p[field][m])
                        worst = max(worst, diff)
                        if diff > REFIT_TOL:
                            refit_bad.append(f"{tag(s, noise, c)} {m} {field}: off by {diff:.3g}")
    add(f"closed-form ERM and Genie ERM refit from qsar.mat for seeds {list(REFIT_SEEDS)} (all noise shares and conditions)",
        not refit_bad, f"{n_fit} fits, {2 * n_fit} RMSE values, largest difference {worst:.3g}, tolerance {REFIT_TOL}"
        + (f"; {refit_bad[:3]}" if refit_bad else ""))

    mine = recompute(recs)
    cmp_out = {"compared": 0, "mismatch": [], "skipped": []}
    rep = inp["analysis"]
    compare(rep.get("primary", {}), mine[PRIMARY_NOISE], "primary", cmp_out)
    secondary = rep.get("secondary_descriptive", [])
    if sorted(s.get("noise") for s in secondary) != [0.2, 0.8]:
        cmp_out["mismatch"].append("secondary_descriptive does not hold noise shares 0.2 and 0.8")
    for s in secondary:
        if s.get("noise") in mine:
            compare(s, mine[s["noise"]], f"secondary[{s.get('noise')}]", cmp_out)
    rules = {"margin": MARGIN, "precision_floor": PRECISION_FLOOR, "discordant_eps": EPS,
             "discordant_floor": DISCORDANT_FLOOR, "n_seeds": len(SEEDS)}
    compare(rep.get("rules", {}), rules, "rules", cmp_out)
    add("every reported number in analysis.json equals the recomputation (1e-9 relative)", not cmp_out["mismatch"],
        f"{cmp_out['compared']} values compared, {len(cmp_out['mismatch'])} mismatches"
        + (f": {cmp_out['mismatch'][:3]}" if cmp_out["mismatch"] else "") + f"; not compared: {cmp_out['skipped']}")
    p = mine[PRIMARY_NOISE]
    add("outcome label recomputed from the PROTOCOL.md rules", p["outcome"] == rep.get("primary", {}).get("outcome"),
        f"recomputed {p['outcome']}, reported {rep.get('primary', {}).get('outcome')}")
    return checks, mine


def plant(inp, name):
    """Return a corrupted copy of the inputs for one planted corruption."""
    c = copy.deepcopy(inp)
    rec = [json.loads(line) for line in c["records"]]

    def find(seed, noise, cond):
        return next(i for i, r in enumerate(rec) if (r["seed"], r["noise"], r["condition"]) == (seed, noise, cond))

    if name == "reorder: two record lines swapped":
        rec[0], rec[5] = rec[5], rec[0]
    elif name == "conditions swapped for two splits at noise 0.4":
        for s in (103, 115):
            i, j = find(s, 0.4, "gaussian"), find(s, 0.4, "shuffle")
            rec[i]["condition"], rec[j]["condition"] = "shuffle", "gaussian"
    elif name == "score change: one TERM test RMSE raised by 0.05":
        rec[find(107, 0.4, "shuffle")]["test_rmse"]["term"] += 0.05
    elif name == "membership: split 112 dropped from records, progress and receipts":
        rec = [r for r in rec if r["seed"] != 112]
        c["progress"] = [p for p in c["progress"] if not p["tag"].startswith("s112-")]
        c["receipts"] = {k: v for k, v in c["receipts"].items() if not k.startswith("s112-")}
    elif name == "membership: split 112 relabelled as development seed 1":
        for r in rec:
            if r["seed"] == 112:
                r["seed"] = 1
        c["progress"] = [{**p, "tag": p["tag"].replace("s112-", "s1-")} for p in c["progress"]]
    elif name == "label flip: one record's condition label flipped":
        rec[find(118, 0.4, "gaussian")]["condition"] = "shuffle"
    elif name == "label flip: reported outcome A changed to C":
        c["analysis"]["primary"]["outcome"] = "C"
    c["records"] = [json.dumps(r) for r in rec]
    return c


CORRUPTIONS = (
    "reorder: two record lines swapped",
    "conditions swapped for two splits at noise 0.4",
    "score change: one TERM test RMSE raised by 0.05",
    "membership: split 112 dropped from records, progress and receipts",
    "membership: split 112 relabelled as development seed 1",
    "label flip: one record's condition label flipped",
    "label flip: reported outcome A changed to C",
)


def main():
    run = sys.argv[1] if len(sys.argv) > 1 else "main"
    tq = float(student_t.ppf(0.975, 21))
    if abs(tq - 2.0796) > 1e-4:
        raise SystemExit(f"t quantile {tq} disagrees with the printed table value 2.0796")
    inp, qsar = load_inputs(run), load_qsar()
    checks, mine = run_checks(inp, qsar)
    clean_ok = {ch["name"] for ch in checks if ch["ok"]}
    tests = []
    for name in CORRUPTIONS:
        bad_checks, _ = run_checks(plant(inp, name), qsar)
        # Only a check that passed on the untouched inputs counts as catching the corruption.
        failed = [ch["name"] for ch in bad_checks if not ch["ok"] and ch["name"] in clean_ok]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})
    p = mine[PRIMARY_NOISE]
    d, w = p["delta_shuffle_minus_gaussian"], p["weight_share_rise_shuffle_minus_gaussian"]
    result = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "run": run,
        "inputs": input_hashes(run),
        "passed": all(ch["ok"] for ch in checks),
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": {
            "primary_endpoint": d["mean"], "primary_ci95": d["ci95"], "primary_half_width": d["half_width"],
            "n_splits": d["n"], "t_quantile_21df": tq,
            "splits_delta_above_eps": p["splits_delta_above_eps"],
            "splits_delta_below_minus_eps": p["splits_delta_below_minus_eps"],
            "sign_test_p": p["sign_test_p"], "weight_share_rise": w["mean"], "weight_share_rise_ci95": w["ci95"],
            "term_minus_l1_ci95": {c: p["term_minus_l1"][c]["ci95"] for c in CONDITIONS},
            "outcome": p["outcome"],
            "secondary_delta": {str(n): mine[n]["delta_shuffle_minus_gaussian"]["mean"] for n in (0.2, 0.8)},
        },
    }
    out = os.path.join(PKG, "results", f"{run}-validation.json")
    with open(out, "w") as f:
        json.dump(result, f, indent=1)
        f.write("\n")
    for ch in checks:
        print("ok  " if ch["ok"] else "FAIL", ch["name"], "|", ch["detail"])
    for t_ in tests:
        print("rejected" if t_["rejected"] else "NOT REJECTED", t_["name"], "|", t_["failed_checks"])
    print(f"passed {result['passed']}; primary endpoint {d['mean']:.6f}, outcome {p['outcome']}; wrote {os.path.relpath(out, PKG)}")
    return 0 if result["passed"] and all(t_["rejected"] for t_ in tests) else 1


if __name__ == "__main__":
    sys.exit(main())
