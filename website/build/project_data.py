"""Write public/data.json from validated results only.

Fails if a validation did not pass, an input hash changed, or a value the site shows is not one of the
display_values of the claim it cites.
"""
import hashlib
import json
import os
import statistics

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
ANALYSIS = "results/runs/main/analysis.json"
RECORDS = "results/runs/main/records.jsonl"
NOISE = 0.4
CONDITIONS = [
    ("gaussian", "N(5, 5) replacement", "the paper's corruption: each corrupted target is replaced with a draw from N(5, 5)"),
    ("shuffle", "Shuffled targets", "our study: the corrupted rows swap targets among themselves, so every corrupted target is a real value from another row"),
]
METHODS = [("term", "TERM, t = -2"), ("l1", "L1"), ("genie", "Genie ERM"), ("erm", "ERM")]


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def resolve(pointer):
    rel, _, path = pointer.partition("#")
    with open(os.path.join(PKG, rel)) as f:
        node = json.load(f)
    for part in path.strip("/").split("/"):
        node = node[int(part)] if isinstance(node, list) else node[part]
    return node


def check_validations():
    names = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert names, "no validation results"
    for name in names:
        with open(os.path.join(PKG, "results", name)) as f:
            rec = json.load(f)
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            path = os.path.join(PKG, rel)
            if rel.startswith("private/") and not os.path.exists(path):
                print("not checked (private file absent):", rel)
                continue
            assert sha256(path) == digest, f"{rel} changed after {name}"


def main():
    check_validations()
    with open(os.path.join(PKG, "claims.json")) as f:
        claims = json.load(f)["claims"]
    by_id = {c["id"]: c for c in claims}
    with open(os.path.join(PKG, RECORDS)) as f:
        records = [json.loads(line) for line in f if line.strip()]
    at_noise = [r for r in records if r["noise"] == NOISE]

    def entry(field, label, value, claim, source, raw=None):
        assert value in by_id[claim]["display_values"], f"{field}: {value} is not a display value of {claim}"
        out = {"field": field, "label": label, "value": value, "claim": claim, "source": source}
        if raw is not None:
            out["raw"] = raw
        return out

    def pointed(field, label, claim, pointer):
        raw = resolve(pointer)
        return entry(field, label, f"{raw:.3f}", claim, {"pointer": pointer}, raw)

    settings = []
    for cond, name, how in CONDITIONS:
        rows = [r for r in at_noise if r["condition"] == cond]
        base = f"{ANALYSIS}#/primary"
        worse = sum(r["test_rmse"]["term"] > r["test_rmse"]["l1"] for r in rows)
        share = statistics.mean(r["term_corrupted_weight_share"] for r in rows)
        settings.append({
            "id": cond, "name": name, "how": how,
            "mean_rmse": [pointed(f"{cond}.mean_test_rmse.{m}", label, "C7", f"{base}/mean_test_rmse/{cond}/{m}") for m, label in METHODS],
            "term_minus_l1": {
                "mean": pointed(f"{cond}.term_minus_l1.mean", "TERM minus L1 test RMSE", "C5", f"{base}/term_minus_l1/{cond}/mean"),
                "low": pointed(f"{cond}.term_minus_l1.ci95_low", "95% interval, low end", "C5", f"{base}/term_minus_l1/{cond}/ci95/0"),
                "high": pointed(f"{cond}.term_minus_l1.ci95_high", "95% interval, high end", "C5", f"{base}/term_minus_l1/{cond}/ci95/1"),
            },
            "worse_splits": entry(f"{cond}.term_worse_than_l1_splits", "splits where TERM is worse than L1", str(worse), "C6",
                                  {"derived": "worse_splits", "condition": cond}),
            "splits": entry(f"{cond}.splits", "evaluation splits", str(len(rows)), "C6", {"derived": "split_count", "condition": cond}),
            "weight_share": entry(f"{cond}.term_corrupted_weight_share", "TERM's weight on the corrupted rows", f"{share:.3f}", "C4",
                                  {"derived": "weight_share", "condition": cond}, share),
        })
    n_train = {r["n_train"] for r in at_noise}
    n_bad = {r["n_corrupted_train"] for r in at_noise}
    assert len(n_train) == 1 and len(n_bad) == 1, "row counts differ across records"
    n_train, n_bad = n_train.pop(), n_bad.pop()
    p = f"{ANALYSIS}#/primary/delta_shuffle_minus_gaussian"
    compare = {
        "shrink": pointed("shrink.mean", "mean shrink of TERM's edge over L1", "C1", f"{p}/mean"),
        "shrink_low": pointed("shrink.ci95_low", "95% t interval, low end", "C1", f"{p}/ci95/0"),
        "shrink_high": pointed("shrink.ci95_high", "95% t interval, high end", "C1", f"{p}/ci95/1"),
        "splits_above": entry("shrink.splits_above_0.01", "splits with a shrink above 0.01", str(resolve(f"{ANALYSIS}#/primary/splits_delta_above_eps")), "C3",
                              {"pointer": f"{ANALYSIS}#/primary/splits_delta_above_eps"}),
        "uniform_share": entry("uniform_weight_share", "share under uniform weights", f"{n_bad / n_train:.3f}", "C4", {"derived": "uniform_share"}),
        "corrupted_rows": entry("corrupted_rows", "corrupted training rows", f"{n_bad:,}", "C4", {"derived": "corrupted_rows"}),
        "train_rows": entry("train_rows", "training rows", f"{n_train:,}", "C4", {"derived": "train_rows"}),
    }
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "noise": NOISE,
        "settings": settings,
        "compare": compare,
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
