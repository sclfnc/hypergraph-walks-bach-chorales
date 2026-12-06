# Images

The figures the [notebooks](../notebooks/README.md) write, one transparent PDF each, named `<notebook number>_<name>.pdf`. The [report](../report/README.md) and the [slides](../slides/README.md) read them from here, unscaled; the house style is in [notebooks/utils/figures.py](../notebooks/utils/figures.py).

| Figure | Written by | Used in |
|---|---|---|
| `01_grid.pdf` | [01_filter](../notebooks/01_filter.ipynb) | not used in the report or the slides (notes and files off each grid; the report gives the numbers in Section II) |
| `04_hyperedges.pdf` | [04_hypergraph](../notebooks/04_hypergraph.ipynb) | report, Section III (the hyperedge figure) |
| `04_novelty.pdf` | [04_hypergraph](../notebooks/04_hypergraph.ipynb) | not used in the report or the slides (the share of unseen windows per fold) |
| `09_against_bach.pdf` | [09_tests](../notebooks/09_tests.ipynb) | report, Section VI (every system against Bach, at two margins) |
| `13_layers.pdf` | [13_ablation](../notebooks/13_ablation.ipynb) | report, Section VII (four walks, with and without the rules) |
| `13_rules.pdf` | [13_ablation](../notebooks/13_ablation.ipynb) | report, Section VII (each rule removed from the walk and added to the counts) |
| `hyperedge_shapes_a.pdf`, `hyperedge_shapes_b.pdf` | no notebook: kept as they are for the slides | slides of 2026-11-23 (two panels of the same bar) |
| `14_projection_difference.pdf` | [14_pairwise](../notebooks/14_pairwise.ipynb) | report, Section VI (the eight measures for Bach, the walk and its pairwise projection) |

All nine are committed, so that the report builds from a clean clone. A new figure that the report includes must be whitelisted in `.gitignore`, which ignores `*.pdf` otherwise. The two `hyperedge_shapes` files are added with `git add -f`. The bytes of `04_hyperedges.pdf` change at every run of notebook 04 (pdfTeX writes a date); the rendered figure does not.
