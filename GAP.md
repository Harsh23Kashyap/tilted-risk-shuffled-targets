# Gap: Tilted Empirical Risk Minimization, robust regression (Table 1)

Paper: Li, Beirami, Sanjabi, Smith, "Tilted Empirical Risk Minimization", ICLR 2021, arXiv 2007.01162v2. Code: https://github.com/litian96/TERM at commit ac3c01d (MIT). Written 2026-12-01 at quick depth.

## Demonstrated
- Method (pages 1 to 5): TERM replaces the average loss with (1/t) log of the mean of exp(t times each loss). By Lemma 1 (page 3) its gradient is a weighted average of per-sample gradients with weights proportional to exp(t times the loss), so a negative t gives high-loss samples less weight.
- Evidence for the reproduced claim (Table 1, page 6): linear regression on the Drug Discovery data (4,085 compounds, 411 features, random 80/10/10 split, Appendix J.1). A share of the training targets (20%, 40% or 80%) is replaced by draws from N(5, 5); test targets stay clean. Test RMSE for TERM with t = -2 is 1.08, 1.10 and 1.68, against 1.87, 2.83 and 4.74 for ERM and 1.02, 1.07 and 1.04 for Genie ERM, which trains on the clean rows only.
- Assumptions: the corruption is random and does not depend on the features. The paper states this twice ("random additive noise", page 5; "unstructured with random noise, and not adversarial", page 6). The released code draws the noise with mean 5 and standard deviation 5, and t = -2 is used at every noise level.

## Reproducible here
- Table 1 rows ERM, TERM (t = -2), Genie ERM, L1 and Huber: the released script fits all of them with numpy only (closed form, or 10,000 full-batch gradient steps) on data shipped in the repository. The released code runs here unmodified with two import shims (cvxpy and an old scikit-learn module path, neither used on this data path).
- Not reproduced: STIR and CRR (separate scripts, not read), and the paper's other experiments (classification, fairness, federated, hierarchical).

## Weakness
- Negative tilt can only suppress a corrupted row if that row has a larger loss than the clean rows. Under N(5, 5) noise the corrupted targets are spread with standard deviation 5, so most of them sit far from any reasonable fit and are easy to separate by loss. Every regression noise setting in the paper is of this kind or adversarial: Table 1 (N(5, 5) replacement), Table 5 (features times 100 and targets times 10,000), and Figure 14 (structured noise, where TERM fails at 40% and 80%).
- Untested middle case: corrupted targets drawn from the clean target distribution itself, for example targets shuffled among the corrupted rows (a record-linkage or label-swap error). Those targets are plausible values, so their losses overlap the clean losses. Lemma 1 then predicts that TERM gives the corrupted rows nearly as much weight as clean rows and keeps less of its advantage. The paper does not report this case for regression.
- Secondary: t = -2 is fixed for all noise levels, and Appendix J.2 says the "RMSE changed by only 0.08 on average across t" without a per-level breakdown. With `--corrupt 1` the code also corrupts the validation targets, so tuning t on that split would favour fitting the noise. Neither point is tested here.

## Prior work
- Within the paper: Section 5.3 (read from LaTeX source lines 464 to 470 during this stage) uses "labels associated with 30% of the samples randomly reshuffled" on the HIV-1 data, but that is binary classification with hierarchical TERM, where a reshuffled label is a class flip. The regression experiments do not use shuffled targets.
- Other work named in the reading: CRR (Bhatia, Jain, Kamalaruban, Kar, "Consistent robust regression", NeurIPS 2017) and STIR (Mukhoty, Gopakumar, Jain, Kar, AISTATS 2019), which the paper calls methods "specifically designed for label noise in robust regression" (page 5). Whether they or later work evaluate TERM under in-distribution target noise was not searched at quick depth.

## Outcomes
- Useful: a paired, per-split measure of how much of TERM's edge over L1 (the strongest equally informed robust loss in the released code) survives when the corrupted targets come from the clean target distribution, with the mechanism check (TERM's weight on corrupted rows) moving in the predicted direction. A large shrink and no shrink are both informative, provided the confidence interval clears the precision floor in PROTOCOL.md.
- Tie: the change in TERM's edge over L1 lies inside the 0.10 RMSE equivalence margin, meaning loss separability is not what gives TERM its edge at this noise share.
- Failure: the baseline cannot reproduce Table 1's ordering on the development slice, a fit diverges, or the confidence interval is wider than the precision floor (reported as inconclusive). The first endpoint (closure of the ERM-to-Genie gap) already failed the pre-seal power check and was replaced; see IDEAS.md.
