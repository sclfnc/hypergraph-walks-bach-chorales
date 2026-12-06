# Report

The project report, in the IEEE conference format (IEEEtran, US letter, two columns). The template was free; nothing here implies an IEEE publication.

## Build

From this folder, with pdfLaTeX, as IEEE builds it:

```bash
latexmk -pdf main.tex
```

`latexmkrc` pins pdfLaTeX, because the system's latexmk defaults to LuaLaTeX, which cannot load the Times fonts of the template, and after a successful build copies `main.pdf` to `report.pdf` at the root of the repository, the committed copy; `main.pdf` stays uncommitted. The figures are read from [../images/](../images/README.md); the bibliography is `references.bib`, the one shared with the [slides](../slides/README.md).

## What is in it

| File | Content |
|---|---|
| `main.tex` | the document: packages, title, the order of the sections |
| `abstract.tex` | the abstract |
| `sections/1_intro.tex` | the question, what has been done about it and the contributions |
| `sections/2_dataset.tex` | the corpus: where it comes from, how it was filtered, grouped and described (notebooks 00 to 03) |
| `sections/3_representation.tex` | the hypergraph and its size, the walk and its nine rules (notebooks 04 and 05) |
| `sections/4_hypotheses_and_methodology.tex` | Section IV, Experimental Setup: training, validation and test data, the systems compared, the measures |
| `sections/4b_validation.tex` | Section V, Tests and Claims: the distances and the tests, their calibration, and how each claim (Imitation, Pairs, Necessity) is decided |
| `sections/5_comparison.tex` | Section VI: the comparison with the hidden Markov model, DeepBach and the pairwise projection (Imitation, Pairs, the check by tune group, cadences; notebooks 06 to 10, 14 and 16) |
| `sections/5b_other.tex` | other results: chords, basic errors, copying and parallels (notebooks 10, 12 and 16) |
| `sections/6_ablation.tex` | Section VII: the ablation of the rules of the walk and of the hypergraph, with the two-note walk (notebooks 09 and 13) |
| `sections/7_conclusion.tex` | discussion and limits |
| `references.bib` | the bibliography |
| `bstctl.bib` | settings of the IEEE bibliography style: more than six authors become the first one and "et al." |

Every number of the report comes from a notebook (see [notebooks/README.md](../notebooks/README.md)); every figure makes one claim, stated in its caption.
