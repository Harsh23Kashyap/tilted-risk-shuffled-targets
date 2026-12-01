import json
import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import term_study as ts  # noqa: E402
import run_extension as rx  # noqa: E402
import analyze_extension as ax  # noqa: E402

DATA = os.path.join(PKG, rx.DATA_REL)
needs_data = pytest.mark.skipif(not os.path.exists(DATA), reason="qsar.mat not present")


@needs_data
def test_split_sizes_match_released_code():
    x, y = ts.load_drug(DATA, 0)
    (tr_x, tr_y), (va_x, _), (te_x, _) = ts.split(x, y)
    assert x.shape == (4085, 411) and np.all(x[:, -1] == 1.0)
    assert (len(tr_x), len(va_x), len(te_x)) == (3268, 408, 409)


@needs_data
def test_gaussian_noise_follows_released_draw_order():
    x, y = ts.load_drug(DATA, 3)
    (_, tr_y), (_, va_y), _ = ts.split(x, y)
    ts.corrupt(tr_y, va_y, 0.4, "gaussian", 3)

    from scipy.io import loadmat
    mat = loadmat(DATA)
    labels = np.concatenate((mat["y_train"], mat["y_test"]), axis=0).flatten()
    np.random.seed(3)
    labels = labels[np.random.permutation(len(labels))]
    ref_tr, ref_va = labels[:3268].copy(), labels[3268:3676].copy()
    ref_tr[:int(3268 * 0.4)] = np.random.normal(5, 5, int(3268 * 0.4))
    ref_va[:int(408 * 0.4)] = np.random.normal(5, 5, int(408 * 0.4))
    assert np.array_equal(tr_y, ref_tr) and np.array_equal(va_y, ref_va)


def test_shuffle_keeps_target_values_and_untouched_rows():
    tr = np.arange(100, dtype=float)
    va = np.arange(10, dtype=float)
    k, kv = ts.corrupt(tr, va, 0.4, "shuffle", 5)
    assert (k, kv) == (40, 4)
    assert sorted(tr[:40]) == list(range(40)) and not np.array_equal(tr[:40], np.arange(40))
    assert np.array_equal(tr[40:], np.arange(40, 100)) and np.array_equal(va[4:], np.arange(4, 10))
    again = np.arange(100, dtype=float)
    ts.corrupt(again, np.arange(10, dtype=float), 0.4, "shuffle", 5)
    assert np.array_equal(tr, again)


def test_unknown_condition_is_rejected():
    with pytest.raises(ValueError):
        ts.corrupt(np.zeros(10), np.zeros(10), 0.5, "flip", 0)


def test_tilt_gradient_is_half_the_tilted_risk_gradient():
    rng = np.random.default_rng(0)
    x, y, theta = rng.normal(size=(50, 4)), rng.normal(size=50), rng.normal(size=4) * 0.3
    for t in (-2.0, 0.5):
        def risk(th):
            return np.log(np.mean(np.exp(t * (x @ th - y) ** 2))) / t
        eps = 1e-6
        numeric = np.array([(risk(theta + eps * e) - risk(theta - eps * e)) / (2 * eps) for e in np.eye(4)])
        assert np.allclose(2 * ts.grad_tilt(theta, x, y, t), numeric, rtol=1e-5, atol=1e-7)


def test_tilted_weights_downweight_large_losses():
    x = np.ones((4, 1))
    y = np.array([0.0, 0.1, 0.2, 3.0])
    w = ts.tilted_weights(np.zeros(1), x, y, -2.0)
    assert np.isclose(w.sum(), 1.0) and w[3] < 1e-6 and w[0] > w[1] > w[2]
    assert np.allclose(ts.tilted_weights(np.zeros(1), x, y, -1e-12), 0.25)


def test_closure_definition():
    assert ts.closure(3.0, 1.0, 1.0) == 1.0
    assert ts.closure(3.0, 3.0, 1.0) == 0.0
    assert ts.closure(3.0, 2.0, 1.0) == 0.5
    assert np.isnan(ts.closure(1.0, 1.0, 1.0))


def test_preflight_refuses_without_seal_or_on_change(tmp_path):
    assert rx.preflight(str(tmp_path), "main") == ["no seal: results/freeze.json is missing"]
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text("v1")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"PROTOCOL.md": "0" * 64}}))
    problems = rx.preflight(str(tmp_path), "main")
    assert "seal broken: changed: PROTOCOL.md" in problems
    assert any("missing data" in p for p in problems)
    assert rx.preflight(str(tmp_path), "../x") == ["bad run name '../x'"]


def test_preflight_refuses_existing_run(tmp_path):
    from prt import integrity
    (tmp_path / "PROTOCOL.md").write_text("v1")
    integrity.seal(str(tmp_path), ["PROTOCOL.md"])
    (tmp_path / "results" / "runs" / "main").mkdir(parents=True)
    assert any("never overwritten" in p for p in rx.preflight(str(tmp_path), "main"))


def _records(deltas, share_up=True, genie=1.0):
    """Synthetic records whose (TERM - L1, shuffle) - (TERM - L1, Gaussian) equals each delta."""
    out = []
    for i, d in enumerate(deltas):
        for cond, edge, share in (("gaussian", -0.3, 0.1), ("shuffle", -0.3 + d, 0.3 if share_up else 0.1)):
            l1 = 1.5
            term = l1 + edge
            out.append({"seed": 100 + i, "noise": 0.4, "condition": cond,
                        "test_rmse": {"erm": 2.5, "genie": genie, "term": term, "l1": l1},
                        "term_closure": ts.closure(2.5, term, genie), "l1_closure": ts.closure(2.5, l1, genie),
                        "term_corrupted_weight_share": share})
    return out


def test_primary_endpoint_value():
    p = ax.analyze(_records([0.2] * 21 + [0.4]))["primary"]
    assert np.isclose(p["delta_shuffle_minus_gaussian"]["mean"], (0.2 * 21 + 0.4) / 22)
    assert p["splits_delta_above_eps"] == 22


def test_decision_rules():
    rng = np.random.default_rng(1)
    big = list(0.3 + rng.normal(0, 0.05, 22))
    tie = list(rng.normal(0, 0.03, 22))
    noisy = list(rng.normal(0.3, 1.0, 22))
    assert ax.analyze(_records(big))["primary"]["outcome"] == "A"
    assert ax.analyze(_records(big, share_up=False))["primary"]["outcome"] == "C"
    assert ax.analyze(_records(tie))["primary"]["outcome"] == "B"
    assert ax.analyze(_records([-d for d in big]))["primary"]["outcome"] == "B-reversed"
    assert ax.analyze(_records(noisy))["primary"]["outcome"] == "inconclusive"
    assert ax.analyze(_records(list(0.1 + rng.normal(0, 0.02, 22))))["primary"]["outcome"] == "inconclusive"


def test_nan_fit_is_inconclusive():
    recs = _records([0.3] * 22)
    recs[0]["test_rmse"]["term"] = float("nan")
    assert ax.analyze(recs)["primary"]["outcome"] == "inconclusive"


def test_closure_reported_undefined_when_genie_beats_nothing():
    p = ax.analyze(_records([0.3] * 22, genie=3.0))["primary"]
    assert p["term_closure_mean"].startswith("undefined")


def test_analysis_rejects_incomplete_cohort():
    recs = _records([0.3] * 22)
    with pytest.raises(ValueError):
        ax.analyze(recs[:-1])
    with pytest.raises(ValueError):
        ax.analyze(recs[:-2])
