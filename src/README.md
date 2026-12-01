# src

term_study.py is the study library: the qsar.mat loader, the seeded train, validation and test split, both corruptions (N(5, 5) replacement and shuffling among the corrupted rows), the objectives (closed-form ERM and Genie ERM, TERM with t = -2, L1, Huber), TERM's sample weights and the gap-closure measure. It reimplements the released MIT code at commit ac3c01d; tests/test_term_study.py checks its split sizes and noise draw order against that code.

It has no command line. scripts/fit_split.py and the runners import it, using the Python in ../environment/.venv.
