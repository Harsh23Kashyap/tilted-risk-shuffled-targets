# Data and licenses

| item | source | license | in the public files? |
|---|---|---|---|
| Our code and text (src/, scripts/, tests/, validate/, website/ sources, all .md files we wrote) | this study | MIT (LICENSE) | yes |
| TERM code, robust_regression/ | https://github.com/litian96/TERM at commit ac3c01db53b24404459ad3840efc4dcd9328eb26 | MIT, Copyright (c) 2020 Tian Li | no; fetched into private/third_party/TERM and run unmodified by scripts/original_shim.py |
| qsar.mat (4,085 rows, 410 features plus an intercept column) | same repository and commit, robust_regression/data/qsar.mat, sha256 b3cabe8fd388f5d44d6675e32b061fa4b134f64c1ac0c781d3313ef92653dd72 | no separate data license in the repository; the paper's Appendix J.1 credits Diakonikolas et al. (2019), originally curated by Olier et al. (2018); original terms not checked | no; only summary values computed from it (results/, website/) |
| Paper, Tilted Empirical Risk Minimization, arXiv 2007.01162v2 | https://arxiv.org/abs/2007.01162v2 | CC BY 4.0 per the arXiv abstract page | no; cited, with no figures or text reproduced |
| Unslop design checklist, commit 620163e | https://github.com/heydamir/unslop | CC BY 4.0 | no; used as a review checklist, credited in THIRD_PARTY_NOTICES.md |
| Vite, TypeScript | npm, versions in website/package-lock.json | MIT; Apache-2.0 | build tools only; website/dist may include Vite's MIT module preload helper |
| numpy 2.3.5, scipy 1.16.3, pytest 9.2.0, and pytest's dependencies colorama, iniconfig, packaging, pluggy and pygments | PyPI, versions and hashes in environment/uv.lock | BSD-3-Clause (numpy, scipy), MIT (pytest); the dependencies carry their own licenses, not checked one by one here | no; installed by uv |

Results files (results/) are outputs of our code on qsar.mat and are released under MIT with the rest of our work. Getting the code and data: environment/README.md.
