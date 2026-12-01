"""Run the released TERM robust_regression/regression.py unmodified.

Usage: original_shim.py <robust_regression dir> <regression.py arguments...>

regression.py imports cvxpy at module level, and create_datasets.py imports
sklearn.datasets.california_housing, a module path current scikit-learn does not ship. With
--dataset drug and --cvxpy 0 neither is ever called, so both are replaced by empty modules
instead of being installed.
"""
import os
import runpy
import sys
import types


def _unavailable(*_args, **_kwargs):
    raise RuntimeError("fetch_california_housing is not installed in this environment")


def main():
    repo_dir, args = os.path.abspath(sys.argv[1]), sys.argv[2:]
    sys.modules["cvxpy"] = types.ModuleType("cvxpy")
    for name in ("sklearn", "sklearn.datasets", "sklearn.datasets.california_housing"):
        sys.modules[name] = types.ModuleType(name)
    sys.modules["sklearn.datasets.california_housing"].fetch_california_housing = _unavailable
    os.chdir(repo_dir)
    sys.path.insert(0, repo_dir)
    sys.argv = ["regression.py", *args]
    runpy.run_path(os.path.join(repo_dir, "regression.py"), run_name="__main__")


if __name__ == "__main__":
    main()
