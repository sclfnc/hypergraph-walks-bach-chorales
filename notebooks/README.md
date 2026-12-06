# Notebooks

Seventeen notebooks, numbered 00 to 16, one step each. Each one reads the tables of the notebooks before it from `../data/interim/` and writes its own; the shared code is in [utils/](utils/README.md) and what was cut from a notebook is in [extra/](extra/). The notebooks are kept without outputs: the numbers they print are the ones the [report](../report/README.md) quotes.

## Run them

Use the `alcna` kernel (`../environment.yml`, see the [root README](../README.md)); run the notebooks in numeric order. The model compiles three integer loops with numba (`environment.yml`); each start compiles them again, for about a second (there is no cache, because the scripts and the notebooks import the model under two names). A run that exists in 07 or 13 is not written again, except in 07 with `REDO` set.

Outside the environment: notebook 04 needs `latexmk`, MusiXTeX, TikZ with `tikzmark`, `pdfcrop` and the poppler tools (`pdfinfo`, `pdftoppm`); notebook 15 needs `fluidsynth` (of the `gen` environment), the soundfont `default-GM.sf2` and `ffmpeg` with libmp3lame.

To run one headless and keep its outputs elsewhere, from this folder (`alcna` has no `nbconvert`: use an environment that has it):

```bash
jupyter nbconvert --to notebook --execute --ExecutePreprocessor.kernel_name=alcna --ExecutePreprocessor.timeout=-1 --output-dir <folder> 01_filter.ipynb
```

## The notebooks

Files in `data/interim/` unless stated. Times are rough, on 21 processes. The shared code is in `utils/`: the model `harmoniser.py` with its runners `harmonise_test.py`, `harmonise_variants.py` and `harmonise_pairs.py`, `constants.py`, `measures.py`, `stats.py` and `figures.py`.

| # | Notebook | Serves | What it does | Reads | Writes | Time |
|---|---|---|---|---|---|---|
| 00 | [download](00_download.ipynb) | data | downloads the chorales from music21 and describes them | the music21 corpus on GitHub (tag `v10.5.0`) | `data/raw/bach/`, `00_pieces.csv` | under 1 min |
| 01 | [filter](01_filter.ipynb) | data | filters the files and labels them: key, transposition, copies from published sources | `00_pieces.csv`; When in Rome on GitHub (fixed commit) | `data/raw/when_in_rome/`, `01_corpus.csv`, `images/01_grid.pdf` | under 1 min |
| 02 | [group](02_group.ipynb) | data | repeats, weights, tune groups and folds of the corpus the model counts | `00_pieces.csv`, `01_corpus.csv`, the raw scores, `data/raw/when_in_rome/` | `02_corpus.csv` | under 1 min |
| 03 | [describe](03_describe.ipynb) | data | length, rhythm, texture, fermatas and ranges of the filtered corpus | `00_pieces.csv`, `01_corpus.csv`, the raw scores | nothing: prints the numbers of the report's Section II | under 1 min |
| 04 | [hypergraph](04_hypergraph.ipynb) | the hypergraph | from the corpus to the hypergraph: grid, nodes, and the model's hyperedges in numbers | `00_pieces.csv`, `02_corpus.csv`, the raw scores, `utils/harmoniser.py` | `04_hypergraph_bach.npz` (the grids and nodes the model reads), `images/04_novelty.pdf`, `images/04_hyperedges.pdf` | 1 min |
| 05 | [harmonise](05_harmonise.ipynb) | the model | the final model under a given soprano, checked against its stored run | `04_hypergraph_bach.npz`, `02_corpus.csv`, through the model | nothing: prints the checks | 20 s |
| 06 | [melodies](06_melodies.ipynb) | the test set | the 137 test melodies of Allan and Williams, the tune of each in our corpus and the fold left out; the check that no development chorale shares a tune with them | `02_corpus.csv`, `04_hypergraph_bach.npz`, `utils/measures.py` | `06_test_melodies.npz` (soprano, attacks, bar positions and fermatas of each melody), `06_test_melodies.csv` (one row per melody) | |
| 07 | [generate](07_generate.ipynb) | generation | the model on the test melodies: the full model, the whole corpus and each of the 14 parts removed, thirty seeds; and the same walk with every window replaced by the pairs of its notes (the pairwise projection) and its variant with the model's admission, with the checks of its tables | `06_test_melodies.*`; the model through `utils/harmonise_test.py` and `utils/harmonise_pairs.py` | `07_held_out_full.npz`, `07_all_data.npz`, `07_held_out_without_<part>.npz`, `07_pairwise.npz`, `07_pairwise_votes.npz` | about 1 h (1 to 2 min per version of the model, 21 and 13 min for the two runs of the projection) |
| 08 | [measure](08_measure.ipynb) | measures | the measures on Bach, the hidden Markov model, DeepBach and every version of the walk | `06_test_melodies.*`, the runs of 07, `utils/measures.py` | `08_measures.csv` (one row per system, run and melody), `08_cadences.csv` (one row per fermata) | a couple of min |
| 09 | [tests](09_tests.ipynb) | Imitation, Pairs, Parts | distance from Bach as a z-score against Bach compared with himself, equivalence, superiority, the parts | `06_test_melodies.csv`, `08_measures.csv`, `08_cadences.csv` | `09_distance.csv`, `09_superiority.csv`, `09_sensitivity.csv`, `09_equivalence.csv`, `09_parts.csv`, `images/09_against_bach.pdf` | about 6 min |
| 10 | [copying](10_copying.ipynb) | descriptive support | how much each system copies, the parallels, the cadences against a constant guess and Bach's other settings, the rhythm | `02_corpus.csv`, `04_hypergraph_bach.npz`, `06_test_melodies.*`, the runs of 07, `08_measures.csv`, `08_cadences.csv`, `utils/measures.py`, `utils/stats.py` | nothing: prints the numbers on copying, parallels and cadences of the report's Section 5 | 2 to 10 min |
| 11 | [hmm](11_hmm.ipynb) | Imitation, exploratory | the walk against the hidden Markov model retrained on our folds, on the development chorales | `04_hypergraph_bach.npz`, `utils/measures.py`, `utils/stats.py` | nothing: prints the comparison | 10 s |
| 12 | [errors](12_errors.ipynb) | descriptive support | notes outside any chord, clashes on the beat and odd leaps, in each system | `06_test_melodies.*`, the runs of 07, `utils/measures.py`, `utils/stats.py` | nothing: prints the three counts, their distance from Bach and the superiority tests | about 2 min |
| 13 | [ablation](13_ablation.ipynb) | Parts, exploratory | the ablation in layers: the rules together, window shapes, order, data, the rules added to the counts | `06_test_melodies.*`, the runs of 07 (through `08_measures.csv` and `08_cadences.csv`), `09_parts.csv`, `utils/harmonise_variants.py` | `13_<variant>.npz` (28 variants, thirty seeds each), `13_tests.csv` (read by the slides), `images/13_layers.pdf`, `images/13_rules.pdf`; prints the layers and the intervals | about 1 h; 2 min when the variants exist |
| 14 | [pairwise](14_pairwise.ipynb) | Pairs | the walk read against its pairwise projection: the tests of the decision rule (written in `utils/harmonise_pairs.py`), the comparison with `ord2` and `ord3`, and the figure | `06_test_melodies.*`, `07_pairwise.npz`, `07_pairwise_votes.npz`, `13_ord2.npz`, `13_ord3.npz`, `08_measures.csv` and `09_*.csv`, which must be newer than the runs (the notebook asserts it) | `images/14_projection_difference.pdf`; prints the walk against its projection | under 1 min |
| 15 | [listening](15_listening.ipynb) | illustration | ten test melodies as Bach harmonised them and as the walk does, to listen to: an illustration, not a listening test | `06_test_melodies.*`, `07_held_out_full.npz` | `data/audio/test_bach_vs_walk/`: `.mid` and `.mp3` for woodwinds, Bach and the walk's seed 0 (not redistributed; written once) | 10 s |
| 16 | [baselines](16_baselines.ipynb) | Imitation, Pairs, Parts: checks added last | baselines on the distance of a typical run and the fair CRPS, Bach's other settings, the tests with one sign per tune group, the agreement of the chords | `02_corpus.csv`, `04_hypergraph_bach.npz`, `06_test_melodies.*`, `07_held_out_full.npz`, `07_pairwise.npz`, `08_measures.csv`, `09_superiority.csv`, `utils/measures.py`, `utils/stats.py` | nothing: prints the checks | under 1 min |

Notebooks 00 to 04 run from the environment alone.

## Files that are not in the repository

Notebooks 05 to 13, 15 and 16 also read files from `archive/`, which the repository does not distribute: the chorale files of Allan and Williams, the outputs of their hidden Markov model (released and retrained), of DeepBach, and the stored runs the notebooks check themselves against.

| Notebook | From `archive/` |
|---|---|
| 05 | the stored run of seed 50 of the final model, the list of development chorales |
| 06 | the list of development chorales; Allan and Williams' chorale files (through `hmm_baseline/hoernel.py`), `hmm_baseline/tunes.csv`, `hmm_baseline/hmm_outputs.npz` and `.csv` (Bach's and the hidden Markov model's chorales on our grid) |
| 07 | `voicegroups/final_T1_parallel_rule.npz`, `final_ALL_parallel_rule.npz`, `final_T1_ablation_<part>.npz` (16 stored runs, for the check) |
| 08 | `hmm_baseline/hmm_outputs.npz`, `shape_tree/generated/deepbach_s0.npz` to `s4.npz`, `voicegroups/imitation_test.csv` and `ablation_test.csv` (for the check) |
| 09 | `voicegroups/imitation_test_imitation_tests.csv`, `ablation_test_ablation_tests.csv`, `ablation_test_ablation_summary.csv` (for the check) |
| 10 | `hmm_baseline/hmm_outputs.npz`, `shape_tree/generated/deepbach_s0.npz` to `s4.npz`, `hmm_baseline/match.csv` (the file that equals Bach's harmonisation of each melody), `voicegroups/imitation_test.csv` |
| 11 | `voicegroups/gen_G21_s50_parallel_rule_dev.npz` to `s54`, `hmm_folds/hmm_vit.npz`, `hmm_s50.npz` to `hmm_s54.npz`, `hmm_folds/targets.csv`, `hmm_folds/eval_folds_family_parallel_rule.csv` |
| 12 | `hmm_baseline/hmm_outputs.npz`, `shape_tree/generated/deepbach_s0.npz` to `s4.npz` |
| 13 | `voicegroups/ablation_test_ablation_tests.csv` (for the check) |
| 15 | `hmm_baseline/hmm_outputs.npz`, `hmm_baseline/tunes.csv` |
| 16 | the list of development chorales, `hmm_baseline/hmm_outputs.npz`, `shape_tree/generated/deepbach_s0.npz` to `s4.npz` |
