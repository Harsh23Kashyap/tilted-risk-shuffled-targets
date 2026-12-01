"""Data loading, label corruption and model fitting for the TERM robust regression study.

The drug loader, the 80/10/10 split, the N(5, 5) corruption and the gradient formulas reproduce
robust_regression/create_datasets.py and robust_regression/regression.py from
https://github.com/litian96/TERM at commit ac3c01db53b24404459ad3840efc4dcd9328eb26
(MIT License, Copyright (c) 2020 Tian Li). The call order on numpy's global random state is kept
identical to the released code so that a split and its Gaussian noise match it draw for draw.
"""
import time

import numpy as np
from scipy.io import loadmat

GAMMA = 1e-8
HUBER_DELTA = 1.0
CONDITIONS = ("gaussian", "shuffle")


def load_drug(path, seed):
    mat = loadmat(path)
    x = np.concatenate((mat["X_train"], mat["X_test"]), axis=0)
    y = np.concatenate((mat["y_train"], mat["y_test"]), axis=0).flatten()
    x = np.concatenate((x, np.ones((x.shape[0], 1))), axis=1)
    np.random.seed(seed)
    perm = np.random.permutation(len(y))
    return x[perm], y[perm]


def split(x, y):
    n = len(y)
    a, b = int(n * 0.8), int(n * 0.9)
    return (x[:a], y[:a].copy()), (x[a:b], y[a:b].copy()), (x[b:], y[b:].copy())


def corrupt(train_y, val_y, ratio, condition, seed):
    """Replace the first `ratio` share of training and validation targets.

    gaussian: draws from N(mean 5, sd 5) on the global stream, as the released code does.
    shuffle: the same rows get their own targets permuted among themselves, so the corrupted
    targets keep the clean target distribution but lose their link to the features.
    """
    k_train, k_val = int(len(train_y) * ratio), int(len(val_y) * ratio)
    if condition == "gaussian":
        train_y[:k_train] = np.random.normal(5, 5, k_train)
        val_y[:k_val] = np.random.normal(5, 5, k_val)
    elif condition == "shuffle":
        rng = np.random.default_rng([seed, 7201])
        train_y[:k_train] = train_y[:k_train][rng.permutation(k_train)]
        val_y[:k_val] = val_y[:k_val][rng.permutation(k_val)]
    else:
        raise ValueError(f"unknown condition {condition!r}")
    return k_train, k_val


def fit_erm(x, y, gamma=GAMMA):
    return np.dot(np.dot(np.linalg.inv(np.dot(x.T, x) + gamma * np.identity(len(x[0]))), x.T), y)


def grad_tilt(theta, x, y, t):
    loss = (np.dot(x, theta) - y) ** 2
    if t > 0:
        loss = loss - max(loss)
    grad = (np.dot(np.multiply(np.exp(loss * t), (np.dot(x, theta) - y)).T, x)) / y.size
    return grad / np.mean(np.exp(t * loss))


def grad_l1(theta, x, y, gamma=GAMMA):
    return (np.dot(x.T, np.sign(np.dot(x, theta) - y))) / y.size + gamma * theta


def grad_huber(theta, x, y, delta=HUBER_DELTA, gamma=GAMMA):
    pred = np.dot(x, theta)
    ind = np.where(abs(pred - y) <= delta)[0]
    grad1 = np.dot(x[ind].T, pred[ind] - y[ind])
    ind_ = np.where(abs(pred - y) > delta)[0]
    grad2 = np.dot(delta * x[ind_].T, np.sign(pred[ind_] - y[ind_]))
    return (grad1 + grad2) / y.size + gamma * theta


def gradient_descent(grad_fn, dim, lr, num_iters):
    theta = np.zeros(dim)
    steps = 0
    for _ in range(num_iters):
        g = grad_fn(theta)
        if np.linalg.norm(g, ord=2) < 1e-10:
            break
        theta = theta - lr * g
        steps += 1
    return theta, steps


def rmse(x, y, theta):
    return float(np.sqrt(np.mean((np.dot(x, theta) - y) ** 2)))


def tilted_weights(theta, x, y, t):
    loss = (np.dot(x, theta) - y) ** 2
    z = t * loss
    w = np.exp(z - z.max())
    return w / w.sum()


def closure(erm, method, genie):
    """Share of the ERM-to-Genie test RMSE gap that a method removes (1 = reaches Genie ERM)."""
    gap = erm - genie
    return float((erm - method) / gap) if gap > 0 else float("nan")


def run_split(data_path, seed, ratio, condition, methods=("erm", "genie", "term", "l1"),
              t=-2.0, lr=0.1, num_iters=10000):
    """All methods on one split and one noise condition; returns a JSON-ready record."""
    x, y = load_drug(data_path, seed)
    (tr_x, tr_y), (va_x, va_y), (te_x, te_y) = split(x, y)
    clean_tr_y = tr_y.copy()
    k_train, _ = corrupt(tr_y, va_y, ratio, condition, seed)
    out = {"seed": seed, "noise": ratio, "condition": condition, "n_train": len(tr_y),
           "n_corrupted_train": k_train, "n_test": len(te_y), "t": t, "lr": lr, "num_iters": num_iters,
           "test_rmse": {}, "val_rmse": {}, "steps": {}, "seconds": {}}
    for m in methods:
        start = time.perf_counter()
        steps = None
        if m == "erm":
            theta = fit_erm(tr_x, tr_y)
        elif m == "genie":
            theta = fit_erm(tr_x[k_train:], clean_tr_y[k_train:])
        elif m == "term":
            theta, steps = gradient_descent(lambda th: grad_tilt(th, tr_x, tr_y, t), tr_x.shape[1], lr, num_iters)
            w = tilted_weights(theta, tr_x, tr_y, t)
            out["term_corrupted_weight_share"] = float(w[:k_train].sum())
        elif m == "l1":
            theta, steps = gradient_descent(lambda th: grad_l1(th, tr_x, tr_y), tr_x.shape[1], lr, num_iters)
        elif m == "huber":
            theta, steps = gradient_descent(lambda th: grad_huber(th, tr_x, tr_y), tr_x.shape[1], lr, num_iters)
        else:
            raise ValueError(f"unknown method {m!r}")
        out["seconds"][m] = round(time.perf_counter() - start, 3)
        out["test_rmse"][m] = rmse(te_x, te_y, theta)
        out["val_rmse"][m] = rmse(va_x, va_y, theta)
        out["steps"][m] = steps
    r = out["test_rmse"]
    if {"erm", "genie", "term"} <= r.keys():
        out["term_closure"] = closure(r["erm"], r["term"], r["genie"])
    if {"erm", "genie", "l1"} <= r.keys():
        out["l1_closure"] = closure(r["erm"], r["l1"], r["genie"])
    return out
