# Sources

All checked or downloaded on 2026-12-01.

## Profile
- Bio page, https://www.cs.cmu.edu/~smithv/bio.html (snapshot in private/sources/). Used to confirm the title.
- CMU College of Engineering directory, https://engineering.cmu.edu/directory/bios/smith-virginia.html (snapshot in private/sources/). Used for the title wording, office, phone and email.
- MLD core faculty page, https://www.ml.cmu.edu/people/core-faculty.html. Fetched (HTTP 200); her name did not appear in the static HTML, so it was not used.

## Chosen paper
- Li, Beirami, Sanjabi, Smith. "Tilted Empirical Risk Minimization." ICLR 2021. arXiv 2007.01162v2, https://arxiv.org/abs/2007.01162v2, license CC BY 4.0 (arXiv abstract page). PDF sha256 b46ffa1681aa32e38faa6c043197ef59f5f40eb79d0fd930b1a727519a3c463e, 44 pages (private/paper/term-2007.01162v2.pdf). LaTeX source bundle https://arxiv.org/e-print/2007.01162v2 (private/paper/src/). Used for the method, the Table 1 evaluation, Appendix I.2 and J, the limitations and the reported numbers.
- OpenReview forum https://openreview.net/forum?id=K5YasWXZT3O, cited by the repository README as the ICLR 2021 record. Not fetched.

## Chosen code and data
- https://github.com/litian96/TERM, commit ac3c01db53b24404459ad3840efc4dcd9328eb26 (2023-11-10), MIT License (Copyright (c) 2020 Tian Li). Shallow clone in private/third_party/TERM (30 MB). Read: LICENSE, README.md lines 1 to 80, robust_regression/regression.py, robust_regression/create_datasets.py.
- Drug Discovery data, robust_regression/data/qsar.mat in the same commit. Per Appendix J.1 of the paper: extracted from Diakonikolas et al. (2019), originally curated by Olier et al. (2018), 4,085 samples with 411 features. No separate data license in the repository; original terms not checked.

## Rejected candidate
- Li, Sahu, Zaheer, Sanjabi, Talwalkar, Smith. "Federated Optimization in Heterogeneous Networks." MLSys 2020. arXiv 1812.06127v5, https://arxiv.org/abs/1812.06127. Used for authors, affiliations (page 1) and the abstract.
- https://github.com/litian96/FedProx, default branch read through raw.githubusercontent.com (commit not recorded): LICENSE (MIT, Copyright (c) 2019. Tian Li.) and requirements.txt (`tensorflow-gpu==1.10`).
- PyPI metadata, https://pypi.org/pypi/tensorflow-gpu/1.10.0/json. Used for the list of 7 released files (Linux x86_64 and Windows only).
