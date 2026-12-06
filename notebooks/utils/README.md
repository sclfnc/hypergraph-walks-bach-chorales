# Utils

The code the [notebooks](../README.md) import or launch. A notebook imports it as `from utils.constants import *`, `from utils.measures import ...`, `from utils import harmoniser`. Anything that two notebooks need lives here; a function that a second notebook copied is moved here.

## The model

| File | What it is | Who uses it |
|---|---|---|
| [harmoniser.py](harmoniser.py) | the final model: counts only, a sequential walk over groups of voices, scored by the hypergraph of windows. Its docstring lists the 18 items of the model; each switch of the ablation is a name in `ARMS`, set with `HARMONISER_ABLATE` before the import. Three integer loops are compiled with numba | 04 and 05 import it; 07, 13 and 14 reach it through the three scripts below |
| [harmonise_test.py](harmonise_test.py) | the model on the test melodies, one version for each process | launched by 07 |
| [harmonise_variants.py](harmonise_variants.py) | the variants of the ablation in layers, in memory over the model, which it leaves untouched | imported and launched by 13 |
| [harmonise_pairs.py](harmonise_pairs.py) | the walk on pairs of notes (the pairwise projection): its definition, its decision rule and its code. It replaces the walk's scores and admission by the pairs of notes of the windows and writes its own count tables next to the model's | imported and launched by 07 |

## Shared by the notebooks

| File | What it is | Who uses it |
|---|---|---|
| [constants.py](constants.py) | the names that several notebooks use, one name for each thing: paths, processes, seeds, the eight measures and their names, the parts of the ablation, the level and the flips of the tests | every notebook |
| [measures.py](measures.py) | the definitions of the measures: the eight of the family (`family`), the cadences, the chords, the three basic errors, and the lengths, quadruples and tokens of the cells that the copying measures count | 06, 08, 10 to 14 |
| [stats.py](stats.py) | Holm's correction, the sign flips of the paired tests, the distance of a typical run from Bach and the null of Bach against himself (the four distance tests: location, spread, distribution, cadence TV) | 09 to 14 |
| [figures.py](figures.py) | the house style and the plotting helpers (column and page widths, one transparent PDF per figure written to `images/`) | 01, 04, 14 |
| [nord.json](nord.json) | the plot colours (Nord palette) | `figures.py` |

## Two things to know

- The scripts import the model as `harmoniser` and the notebooks as `utils.harmoniser`, so numba's cache, which is keyed by the file name, is switched off: each start compiles the three loops again, for about a second.
- A seed is never shared between meanings: `TEST_SEED` is the seed of the tests, `SEED` stays local to the notebook that needs it.
