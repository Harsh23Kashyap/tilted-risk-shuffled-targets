# Substance

## What an expert learns

On the Drug Discovery regression task, TERM with t = -2 beats L1 when 40% of training targets are replaced with N(5, 5) draws (0 of 22 splits worse) but loses to L1 when the same rows get each other's targets (21 of 22 splits worse), and its weight on those rows rises from 0.079 to 0.260, which is what Lemma 1 predicts once corrupted rows stop having larger losses.

## Strongest objection

Both methods ran at the released default learning rate of 0.1 with no tuning, and L1 at 40% came out stronger here (1.361) than in Table 1 (1.70), so a tuned TERM or a different tilt might keep part of its edge under shuffling; this study tested one tilt, one control and one dataset.

## Auditor verdict

Accept. All 17 claims in claims.json trace to their evidence: every JSON pointer resolves to the value shown, and the record-based counts (21 of 22 shuffled splits with TERM worse than L1, 0 of 22 under N(5, 5), weight shares 0.079 and 0.260 against a uniform 0.400) were recomputed from the 132 records in results/runs/main/records.jsonl. The study is not thin: a frozen endpoint, a control given the same data and step budget, a mechanism check through the weights, a separately written validator that rejected 7 of 7 planted corruptions, and a rerun that matched 132 of 132 records. What it does not show: a rebuilt environment (the rerun used the same installed one), any tuned learning rate, a second tilt, a second dataset or a second control.
