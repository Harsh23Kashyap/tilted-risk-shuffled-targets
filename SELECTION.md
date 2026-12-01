# Selection: Virginia Smith, CMU

Checked 2026-12-01. Speed-first rule (Harsh, 1 Dec): at most 2 candidates, take the first that passes the feasibility gate. The gate here is: she is an author, the paper is open access, the code installs with pip or npm on this machine (Apple arm64, CPU only, Python 3.14.6, no Docker, no source builds), the data is public, and the primary experiment plus its clean rerun fits in about 30 minutes of CPU (about 15 minutes each, estimated conservatively).


The sheet lists "SAEs Can Improve Unlearning" (arXiv 2504.08192), "Position: LLM Unlearning Benchmarks are Weak Measures of Progress" (arXiv 2410.02879) and "Semantic Agreement Enables Efficient Open-Ended LLM Cascades" (arXiv 2509.21837v3). By their titles all 3 concern large language models, and the stage card rules out local LLM generation of hundreds of completions. They were not opened, so nothing else is claimed about them.

## Candidate 1: Federated Optimization in Heterogeneous Networks (FedProx)
- Venue and year: MLSys 2020 (arXiv comment "MLSys 2020"; first page reads "Proceedings of the 3rd MLSys Conference, Austin, TX, USA").
- Authors, from page 1 of arXiv 1812.06127v5: Tian Li (Carnegie Mellon University), Anit Kumar Sahu (Bosch Center for Artificial Intelligence), Manzil Zaheer (Google Research), Maziar Sanjabi (Facebook AI), Ameet Talwalkar (Carnegie Mellon University, Determined AI), Virginia Smith (Carnegie Mellon University). She is author 6 of 6 (last).
- Open access: https://arxiv.org/abs/1812.06127
- Code: https://github.com/litian96/FedProx, LICENSE read: "MIT License, Copyright (c) 2019. Tian Li."
- Data and license: not checked, because the candidate failed the artifact gate first.
- Feasibility gate:
  - Authorship: pass.
  - Access: pass.
  - Artifact: FAIL. requirements.txt pins `tensorflow-gpu==1.10`. PyPI lists 7 files for tensorflow-gpu 1.10.0: manylinux1_x86_64 wheels for CPython 2.7, 3.3, 3.4, 3.5 and 3.6, and win_amd64 wheels for CPython 3.5 and 3.6. There is no macOS wheel, so running the released code here needs an emulated x86 Linux environment or a TensorFlow source build, both outside the gate.
  - Data, compute fit, scale: not assessed after the artifact failure.
- Substance scores (judgment from the abstract only, not used for the decision): scientific value 25/30 (a proximal-term generalization of FedAvg with convergence guarantees under statistical and systems heterogeneity; the abstract reports a 22% average gain in absolute test accuracy in highly heterogeneous settings), centrality 25/25 (federated optimization is her central area), headroom 10/20 (widely followed up since 2018), scale invariance 10/15, application and fit 7/10. Total 77/100.
- Verdict: fails the gate.

## Candidate 2: Tilted Empirical Risk Minimization (TERM)
- Venue and year: ICLR 2021 (arXiv comment "Accepted by ICLR 2021"; OpenReview forum https://openreview.net/forum?id=K5YasWXZT3O, cited in the repository README).
- Authors, from the arXiv v2 LaTeX source: Tian Li (CMU, equal contribution), Ahmad Beirami (Facebook AI, equal contribution), Maziar Sanjabi (Facebook AI), Virginia Smith (CMU). She is author 4 of 4 (last).
- Open access: https://arxiv.org/abs/2007.01162v2 (license CC BY 4.0 per the arXiv abstract page).
- Code: https://github.com/litian96/TERM, commit ac3c01db53b24404459ad3840efc4dcd9328eb26 (2023-11-10). LICENSE read: "MIT License, Copyright (c) 2020 Tian Li." The reproduced path (robust_regression/regression.py, create_datasets.py) imports only numpy, scipy, scikit-learn and cvxpy.
- Data and license: the primary experiment uses robust_regression/data/qsar.mat, shipped in the repository (4,085 samples, 411 features per Appendix J.1). The paper says the data was extracted from Diakonikolas et al. (2019) and originally curated by Olier et al. (2018). The repository has no separate data license file; it falls under the repository's MIT notice as distributed, and the original curators' terms were not checked (open question in READ_COVERAGE.json).
- Feasibility gate:
  - Authorship: pass.
  - Access: pass.
  - Artifact: pass. pip-installable pure-Python dependencies; two changes are expected at setup: `sklearn.datasets.california_housing` is an old module path that current scikit-learn does not ship, and cvxpy is imported at the top of regression.py even when the cvxpy solver is off. Both are noted for the environment stage, not yet tested.
  - Data: pass (public, in the repository, 4,085 rows).
  - Compute fit: pass on an estimate, not a measurement. Table 1 needs 6 objectives at 3 noise levels. ERM and Genie ERM are closed form. L1, Huber and TERM run 10,000 full-batch gradient steps on a 3,268 x 412 matrix: 3 objectives x 3 noise levels x 5 trials = 45 fits. At an assumed 1 to 2 ms per step that is about 7.5 to 15 minutes per full run. CRR and STIR are separate scripts and were not read. If a timing probe shows more than 15 minutes, the run drops to 3 trials.
  - Scale: full scale. The dataset is small, so no down-scaling is needed for the effect to show.
- Substance scores (judgment): scientific value 24/30 (one tilt parameter covers robustness, fairness and class imbalance, with theory for generalized linear models), centrality 18/25 (fairness and robustness are in her stated area; the primary experiment is not federated, though the paper has a federated fairness result in the appendix), headroom 15/20 (the paper fixes t = -2 after initial runs where RMSE "changed by only 0.08 on average across t", tests only random noise, and shows a failure under structured noise in Figure 14), scale invariance 14/15, application and fit 9/10 (numpy linear regression on CPU). Total 80/100.
- Verdict: passes the gate.

## Chosen paper
Chosen paper: Tilted Empirical Risk Minimization (Li, Beirami, Sanjabi, Smith; ICLR 2021; arXiv 2007.01162v2).

Why it won: it is the first of the 2 shortlisted candidates to pass the feasibility gate, which is the speed-first rule. FedProx scores close on substance but its released code needs TensorFlow 1.10, which has no macOS wheel. The primary result to reproduce is Table 1: test RMSE on the Drug Discovery data with 20%, 40% and 80% of training targets replaced by noise drawn from N(5, 5), where TERM (t = -2) reports 1.08, 1.10 and 1.68 against ERM's 1.87, 2.83 and 4.74.
