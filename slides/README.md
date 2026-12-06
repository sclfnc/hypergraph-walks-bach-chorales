# Slides

The presentations of the project: the Beamer theme in `theme/` and one folder for each talk, named by date and purpose. The bibliography is the one of the [report](../report/README.md), `../../report/references`; the figures the notebooks write are read from [../images/](../images/README.md).

| Folder | Talk |
|---|---|
| `theme/` | the SimplePlusNord Beamer theme, shared by the talks (its own `LICENSE`) |
| `2026-10-19-research-question/` | the path to the research question, 15 minutes; delivered. It keeps its Palestrina excerpt on purpose |
| `2026-11-23-model-and-null/` | the model, its rules, the comparisons and the question of the null model, 10 minutes and 10 of discussion; delivered. `HGBach_20261130_final.pdf` is the file presented, `talk.pdf` its build |
| `2026-12-16-final-presentation/` | the final presentation, with the title of the report |

## Build a talk

From the talk's folder, with LuaLaTeX:

```bash
lualatex talk.tex
bibtex talk
lualatex talk.tex
lualatex talk.tex
```

Each folder holds `talk.tex`, `info.tex` (title and authors), `sections/` (one file per slide group) and `figures/` (the talk's own figures).

## Figures made by a script

In `2026-11-23-model-and-null/figures/`, three scripts write the TikZ and PDF files that the slides include. They read the tables the notebooks write in `data/interim/`, so they need those notebooks run first, and they find the repository from their own location, so they must be run from the repository itself, not from a copy.

| Script | Reads | Writes |
|---|---|---|
| `distance_z.py` | `09_distance.csv` (notebook 09) | `distance_z.tex`, the dots of the Model Comparison slide |
| `ablation_matrix.py` | `13_tests.csv` (notebook 13) and `09_parts.csv` (notebook 09) | `ablation_matrix.tex`, the matrix of the Ablation slide |
| `make_a_nodes.py` | the model, through [notebooks/utils/harmoniser.py](../notebooks/utils/harmoniser.py) | `hyperedge_shapes_a_nodes.pdf` and `_b_nodes.pdf` |

The talk of 2026-10-19 has its own script, `figures/make_musix.py`, for the music excerpts.
