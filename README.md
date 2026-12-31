# TERM against L1 when corrupted regression targets are shuffled

[Open the interactive study](https://harsh23kashyap.github.io/tilted-risk-shuffled-targets/)

An independent study of Tilted Empirical Risk Minimization (Li, Beirami, Sanjabi and Smith, ICLR 2021, arXiv 2007.01162v2); not affiliated with or endorsed by its authors. Built by Harsh Kashyap.

## What this is

The paper's Table 1 reports that TERM with tilt t = -2 gets much lower test RMSE than ordinary least squares (ERM) on the Drug Discovery linear regression task when part of the training targets are replaced with N(5, 5) draws. TERM down-weights samples with large losses, so it works when corrupted rows have larger losses than clean rows (the paper's Lemma 1). This study asks what happens when that assumption fails.

## The question

At 40% target corruption, does TERM keep its test RMSE advantage over the L1 loss when the corrupted rows' own targets are shuffled among themselves, instead of replaced with N(5, 5) draws? Shuffled targets follow the clean target distribution, so the corrupted rows no longer stand out by their loss.

## The finding

- Over 22 of 22 evaluation splits (seeds 100 to 121), TERM's edge over L1 shrank by a mean of 0.296 test RMSE under shuffling, 95% t interval 0.255 to 0.336. The target frozen before the run was a shrink above 0.10; the whole interval lies above it. The shrink was above 0.01 on 22 of 22 splits (exact two-sided sign test p = 4.8e-7). The frozen analysis labels the outcome A.
- The control, L1 loss with the same data, optimizer and 10,000-step budget: TERM minus L1 was -0.190 (95% interval -0.225 to -0.154) under N(5, 5) noise, with TERM worse on 0 of 22 splits, and 0.106 (0.071 to 0.141) under shuffling, with TERM worse on 21 of 22 splits. The edge reversed rather than only shrinking.
- Mean test RMSE over the same 22 splits at 40%:

| method | N(5, 5) replacement | shuffled targets |
|---|---|---|
| ERM | 2.816 | 1.200 |
| TERM, t = -2 | 1.158 | 1.205 |
| L1 | 1.348 | 1.099 |
| Genie ERM (oracle, clean rows only) | 1.080 | 1.080 |

- Mechanism check: the 1,307 corrupted rows (of 3,268 training rows) received 0.079 of TERM's total weight under N(5, 5) noise and 0.260 under shuffling; uniform weights would give 0.400.
- Main limit: one dataset, one tilt (t = -2), one control (L1) and the released learning rate of 0.1 with no tuning for either method.

Full numbers, with every claim traced to a results file: FINDINGS.md, CLAIMS.md and claims.json.

## What was reproduced, extended and built

- Reproduced: Table 1, Drug Discovery rows for ERM, TERM, Genie ERM and L1, on 2 development splits. The authors' released script (MIT, commit ac3c01d) and our reimplementation in src/term_study.py agree on 20 of 20 test RMSE values (largest difference 0.0). TERM and ERM land within 0.20 RMSE of Table 1 at all 3 noise shares (TERM 1.094 at 40% against the paper's 1.10). Two cells differ under the released defaults: L1 at 40% (1.361 against 1.70) and Genie ERM at 80% (1.772 against 1.04). BASELINE_FIDELITY.md has the full table.
- Extended and measured: the shuffled-target condition, run once on the frozen evaluation cohort of 22 splits at noise shares 0.2, 0.4 and 0.8 under both corruptions (132 of 132 fits exited 0). PROTOCOL.md fixed the endpoint, cohort and decision rules before the run (results/freeze.json).
- The site (website/): one page with the question, the paper's own setting and the shuffled-target setting at 40%, a compare toggle, a slope chart of the mean test RMSE values, a 3-step playback and an evidence-card export that carries its own provenance.

## How to run it

Every command runs from this folder. Python work uses the locked environment in environment/ (uv, CPython 3.13.14, numpy 2.3.5, scipy 1.16.3).

```bash
# environment
cd environment && uv python install 3.13.14 && uv sync --frozen --python 3.13.14 && cd ..

# released code and data (not redistributed here), then check the data hash
git clone https://github.com/litian96/TERM private/third_party/TERM
git -C private/third_party/TERM checkout ac3c01db53b24404459ad3840efc4dcd9328eb26
shasum -a 256 private/third_party/TERM/robust_regression/data/qsar.mat   # b3cabe8fd388f5d44d6675e32b061fa4b134f64c1ac0c781d3313ef92653dd72

# unit tests (14 tests)
environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests

# a new run of the frozen extension (132 worker calls; they summed to 1,084 s and 1,265 s in the two runs here), its analysis and its checks
environment/.venv/bin/python -B scripts/run_extension.py rerun-2
environment/.venv/bin/python -B scripts/analyze_extension.py rerun-2
environment/.venv/bin/python -B validate/compare_rerun.py rerun-2
environment/.venv/bin/python -B validate/validate_extension.py rerun-2

# site
cd website && npm ci && npm run build && npm run check && npm run preview
```

scripts/run_extension.py refuses an existing run directory and checks the seal and the data hash first, so pick a new run name each time. `npm run preview` serves on 127.0.0.1 only.

## Evidence labels

- actual local execution: the baseline, the extension run and its analysis, on one laptop on 2026-12-01.
- locally frozen: PROTOCOL.md, the code and the lockfile were hashed into results/freeze.json before the evaluation run; nothing was pre-registered in public.
- separately implemented local validation: validate/validate_extension.py, written from the protocol and the raw outputs and importing nothing from src/ or scripts/, passed 9 of 9 checks and rejected 7 of 7 planted corruptions (results/main-validation.json).
- clean rerun: a second full run (rerun-1) matched 132 of 132 records with a largest difference of 0.0 over 25 compared fields, the 4 timing fields excluded (results/rerun.json). It ran in the same installed environment, not a rebuilt one.
- authored diagnostic: the power check that replaced the first planned endpoint (results/dev/power.json).
- locally QA checked: the site passed 40 of 40 QA checks on a local build.
- unrun: a rerun in a freshly built environment, the Huber, STIR and CRR rows of Table 1, other tilts and learning rates.

Nothing here is labelled fresh reproduced.

## Limits

- One dataset (4,085 compounds, 411 features including the intercept column), one tilt, one control and the released learning rate of 0.1, with no tuning; a tuned TERM or another tilt might keep part of its edge.
- Shuffling among corrupted rows is one model of plausible-value label errors, not every kind.
- The protocol was frozen locally, not pre-registered in public.
- The rerun shows identical numbers inside one installed environment, not after a rebuild.
- The baseline check used 2 development splits.
- Nothing here bears on the paper's classification, fairness, hierarchical or federated experiments.

## Licenses and credits

- Our code and text: MIT (LICENSE).
- TERM code: MIT, Copyright (c) 2020 Tian Li, https://github.com/litian96/TERM. It is not copied into this folder; scripts/original_shim.py runs it unmodified from a local clone.
- Paper: CC BY 4.0 per its arXiv page. The site cites Table 1 and reproduces no figures or text.
- Data: qsar.mat from the same repository; the paper credits it to Diakonikolas et al. (2019), curated by Olier et al. (2018). It is not redistributed here.
- Design checklist: Unslop by Damir Sokolovsky, CC BY 4.0. Build tools: Vite (MIT) and TypeScript (Apache-2.0).
- Details: THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.
