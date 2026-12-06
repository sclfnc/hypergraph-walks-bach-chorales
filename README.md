# Higher-Order Interactions in Musical Style

**Imitating Bach's chorales with a walk on a hypergraph.** Final project for the course *Advanced Laboratory of Complex Network Analysis*, MSc in Data Science and Business Informatics, University of Pisa, academic year 2026/27. Author: Francesco Secoli.

- **Question:** can a hypergraph walk imitate a musical style, and which parts does it need?
- **Corpus:** 352 Bach chorales, from the music21 corpus.
- **Status:** complete, not submitted. The corpus (notebooks 00 to 03), the hypergraph (04), the final model, the harmoniser (05), its tests against the literature and against its own projection on pairs of notes, its ablation, its copying and the baselines (06 to 14 and 16) are done, and so is the report; notebook 15 writes a few chorales to listen to.

## How the repository is organised

Code flows one way: the notebooks read the corpus and write tables and figures; the report and the slides read the figures and quote the numbers the notebooks print. Each folder has its own README with the detail.

| Folder | What it holds | Detail |
|---|---|---|
| [notebooks/](notebooks/) | one notebook per step, 00 to 16, run in order | [notebooks/README.md](notebooks/README.md): the steps, what each reads and writes, how to run them |
| [notebooks/utils/](notebooks/utils/) | the code the notebooks import or launch: the model, the measures, the tests | [notebooks/utils/README.md](notebooks/utils/README.md) |
| [images/](images/) | the figures the notebooks write | [images/README.md](images/README.md): which notebook writes each figure and who uses it |
| [report/](report/) | the project report, in the IEEE conference format | [report/README.md](report/README.md) |
| [slides/](slides/) | the theme and one folder per presentation | [slides/README.md](slides/README.md) |

Next to these, `report.pdf` is the built report; `environment.yml` is the conda environment of the notebooks (`alcna`); `LICENSE` is the GPL-3.0 of the code and `LICENSE-CC-BY-4.0` the licence of the report and the slides. The data are not in the repository: `00_download` and `01_filter` download them into `data/`.

## Start here

1. **Run the notebooks.**

   ```bash
   conda env create -f environment.yml
   conda activate alcna
   ```

   Then follow [notebooks/README.md](notebooks/README.md). Notebooks 00 to 04 run from the environment alone. Notebooks 05 to 13, 15 and 16 also read files that the repository does not distribute (the chorale files of Allan and Williams, the outputs of their hidden Markov model and of DeepBach, the stored runs the notebooks check themselves against); the README of the notebooks lists them notebook by notebook.

2. **Build the report**, from `report/`:

   ```bash
   latexmk -pdf main.tex
   ```

3. **Build a talk**, from its folder in `slides/`: see [slides/README.md](slides/README.md).

## AI assistance

[Claude Code](https://claude.com/product/claude-code), by Anthropic, assisted with the code, the notebooks, the editing of the report and the slides, and the literature review.

## License

Code and notebooks: GNU General Public License v3.0, see [LICENSE](LICENSE). Report and slides: Creative Commons Attribution 4.0 International, see [LICENSE-CC-BY-4.0](LICENSE-CC-BY-4.0); the Beamer theme in `slides/theme/` keeps its own licence, and the corpora that the notebooks download keep theirs: the Bach files of music21 state none, and three are © CCARH; When in Rome is CC BY-SA 4.0; the Bach Chorales Melody-Harmony corpus is CC BY 4.0. The code of the hidden Markov model of Allan and Williams, not distributed here, is GNU GPL v2 or later.
