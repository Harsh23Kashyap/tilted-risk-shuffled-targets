"""Check an evidence card downloaded from the site's inspector.

Usage: python3 website/tools/check_export.py <card.json>

Accepts the card only if its provenance matches the built data (package version and data sha256), every value is a
display value of a claim the card lists, and every value can be recomputed from the package's own results files:
JSON pointers into results/runs/main/analysis.json, or counts and means over results/runs/main/records.jsonl.
"""
import hashlib
import json
import os
import statistics
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RECORDS = "results/runs/main/records.jsonl"
DATA_CANDIDATES = ["website/dist/data.json", "website/public/data.json"]


def resolve(pointer):
    rel, _, path = pointer.partition("#")
    if rel != "results/runs/main/analysis.json":
        raise ValueError(f"pointer outside the analysis file: {rel}")
    with open(os.path.join(PKG, rel)) as f:
        node = json.load(f)
    for part in path.strip("/").split("/"):
        node = node[int(part)] if isinstance(node, list) else node[part]
    return node


def recompute(source, rows):
    if "pointer" in source:
        raw = resolve(source["pointer"])
        return f"{raw:.3f}" if isinstance(raw, float) else str(raw)
    kind = source.get("derived")
    sel = [r for r in rows if r["condition"] == source.get("condition", r["condition"])]
    if source.get("condition") and not sel:
        raise ValueError(f"no records for condition {source.get('condition')}")
    if kind == "worse_splits":
        return str(sum(r["test_rmse"]["term"] > r["test_rmse"]["l1"] for r in sel))
    if kind == "split_count":
        return str(len({r["seed"] for r in sel}))
    if kind == "weight_share":
        return f"{statistics.mean(r['term_corrupted_weight_share'] for r in sel):.3f}"
    if kind == "uniform_share":
        return f"{rows[0]['n_corrupted_train'] / rows[0]['n_train']:.3f}"
    if kind == "corrupted_rows":
        return f"{rows[0]['n_corrupted_train']:,}"
    if kind == "train_rows":
        return f"{rows[0]['n_train']:,}"
    raise ValueError(f"unknown source {source}")


def main(path):
    problems = []
    with open(path) as f:
        card = json.load(f)
    for key in ("schema", "package_version", "data_sha256", "claim_ids", "exported_at", "settings", "values"):
        if key not in card:
            problems.append(f"missing field {key}")
    if problems:
        return problems, 0
    data_path = next((os.path.join(PKG, p) for p in DATA_CANDIDATES if os.path.exists(os.path.join(PKG, p))), None)
    if not data_path:
        return ["no built data.json to compare against"], 0
    with open(data_path) as f:
        data = json.load(f)
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    if hashlib.sha256(body.encode()).hexdigest() != data["data_sha256"]:
        problems.append("the built data.json does not match its own sha256")
    if card["data_sha256"] != data["data_sha256"]:
        problems.append("data_sha256 differs from the built data")
    if card["package_version"] != data["package_version"] or card["schema"] != 1:
        problems.append("package version or schema differs from the built data")
    known = {s["id"] for s in data["settings"]}
    if not card["settings"] or any(s not in known for s in card["settings"]):
        problems.append(f"settings {card['settings']} are not settings of this study")
    with open(os.path.join(PKG, "claims.json")) as f:
        claims = {c["id"]: c for c in json.load(f)["claims"]}
    with open(os.path.join(PKG, RECORDS)) as f:
        rows = [r for r in (json.loads(line) for line in f if line.strip()) if r["noise"] == data["noise"]]
    if not card["values"]:
        problems.append("the card holds no values")
    for v in card["values"]:
        cid = v.get("claim")
        if cid not in card["claim_ids"]:
            problems.append(f"{v.get('field')}: claim {cid} not listed in claim_ids")
        if cid not in claims or v.get("value") not in claims[cid]["display_values"]:
            problems.append(f"{v.get('field')}: {v.get('value')} is not a display value of {cid}")
        cond = v.get("source", {}).get("condition")
        if cond and cond not in card["settings"]:
            problems.append(f"{v.get('field')}: condition {cond} is not one of the card's settings")
        try:
            want = recompute(v.get("source", {}), rows)
        except (KeyError, ValueError, IndexError, TypeError) as err:
            problems.append(f"{v.get('field')}: source cannot be resolved ({err})")
            continue
        if want != v.get("value"):
            problems.append(f"{v.get('field')}: card says {v.get('value')}, results give {want}")
    unused = set(card["claim_ids"]) - {v.get("claim") for v in card["values"]}
    if unused:
        problems.append(f"claim_ids lists claims with no value on the card: {sorted(unused)}")
    return problems, len(card["values"])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    found, n = main(sys.argv[1])
    for p in found:
        print("FAIL", p)
    print(f"export check: {n} values,", "FAIL" if found else "PASS")
    sys.exit(1 if found else 0)
