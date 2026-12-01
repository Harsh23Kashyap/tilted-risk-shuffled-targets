# Third-party notices

## Unslop (design review checklist)

Unslop by Damir Sokolovsky (https://github.com/heydamir/unslop, https://heydamir.design/unslop), commit 620163e, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Its SKILL.md and references/signs.md were used as the checklist for the website's design direction (website/UI-SPEC.md) and for the screenshot review (website/UNSLOP_REVIEW.md). No Unslop code is in the site; the review quotes sign names from signs.md.

## TERM code (MIT License)

The authors' repository https://github.com/litian96/TERM, commit ac3c01db53b24404459ad3840efc4dcd9328eb26. The clone sits in private/third_party/TERM and is not part of the public files; scripts/original_shim.py runs its robust_regression/regression.py unmodified, and src/term_study.py reimplements its loader, split, corruption and objectives. The license of that repository:

```
MIT License

Copyright (c) 2020 Tian Li

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Paper

Li, Beirami, Sanjabi and Smith, Tilted Empirical Risk Minimization, ICLR 2021, arXiv 2007.01162v2 (https://arxiv.org/abs/2007.01162v2), CC BY 4.0 per the arXiv abstract page. The site describes its method and cites its Table 1; it reproduces no figures or text from it.

## Data

robust_regression/data/qsar.mat from the same repository commit. The paper's Appendix J.1 credits it to Diakonikolas et al. (2019), originally curated by Olier et al. (2018). The repository carries no separate data license and the original terms were not checked; the file stays in private/ and the site ships only summary values computed from it.

## Website build tools

Vite (MIT) and TypeScript (Apache-2.0), installed from npm as development dependencies; exact versions are in website/package-lock.json. The built script in website/dist may include Vite's small module preload helper, which is under Vite's MIT license.
