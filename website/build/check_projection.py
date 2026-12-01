"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import statistics
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")
RECORDS = "results/runs/main/records.jsonl"


def resolve(pointer):
    rel, _, path = pointer.partition("#")
    with open(os.path.join(PKG, rel)) as f:
        node = json.load(f)
    for part in path.strip("/").split("/"):
        node = node[int(part)] if isinstance(node, list) else node[part]
    return node


def derive(source, rows):
    kind = source["derived"]
    sel = [r for r in rows if r["condition"] == source.get("condition", r["condition"])]
    if kind == "worse_splits":
        return str(sum(r["test_rmse"]["term"] > r["test_rmse"]["l1"] for r in sel)), None
    if kind == "split_count":
        return str(len({r["seed"] for r in sel})), None
    if kind == "weight_share":
        share = statistics.mean(r["term_corrupted_weight_share"] for r in sel)
        return f"{share:.3f}", share
    if kind == "uniform_share":
        return f"{rows[0]['n_corrupted_train'] / rows[0]['n_train']:.3f}", None
    if kind == "corrupted_rows":
        return f"{rows[0]['n_corrupted_train']:,}", None
    if kind == "train_rows":
        return f"{rows[0]['n_train']:,}", None
    raise ValueError(f"unknown derived kind {kind}")


def entries(node):
    if isinstance(node, dict):
        if "field" in node and "value" in node:
            yield node
        else:
            for v in node.values():
                yield from entries(v)
    elif isinstance(node, list):
        for v in node:
            yield from entries(v)


def main():
    with open(DIST) as f:
        data = json.load(f)
    with open(os.path.join(PKG, "claims.json")) as f:
        claims = {c["id"]: c for c in json.load(f)["claims"]}
    with open(os.path.join(PKG, RECORDS)) as f:
        rows = [r for r in (json.loads(line) for line in f if line.strip()) if r["noise"] == data["noise"]]
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if {c["id"] for c in data["claims"]} != set(claims):
        problems.append("data.json does not carry every claim")
    checked = 0
    for e in entries({"settings": data["settings"], "compare": data["compare"]}):
        checked += 1
        if e["value"] not in claims.get(e["claim"], {}).get("display_values", []):
            problems.append(f"{e['field']}: {e['value']} not a display value of {e['claim']}")
        if "pointer" in e["source"]:
            raw = resolve(e["source"]["pointer"])
            want = f"{raw:.3f}" if isinstance(raw, float) else str(raw)
            if want != e["value"] or ("raw" in e and e["raw"] != raw):
                problems.append(f"{e['field']}: {e['value']} differs from {e['source']['pointer']} ({raw})")
        else:
            want, raw = derive(e["source"], rows)
            if want != e["value"] or ("raw" in e and e["raw"] != raw):
                problems.append(f"{e['field']}: {e['value']} differs from records.jsonl ({want})")
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    if hashlib.sha256(body.encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data")
    for p in problems:
        print("FAIL", p)
    print(f"projection check: {len(data['claims'])} claims and {checked} values compared,", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
