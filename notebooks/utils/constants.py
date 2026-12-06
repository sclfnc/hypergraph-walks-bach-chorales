"""Constants that more than one notebook uses, under one name each: paths, processes, seeds, measures."""
import os
from pathlib import Path

# what `from utils.constants import *` brings in: the constants and not os or Path
__all__ = ["ROOT", "RAW", "INTERIM", "ANALYSES", "ARCHIVE", "VOICEGROUPS", "MUSIC21_TAG", "MUSIC21_API", "MUSIC21_FILES", "WORKERS", "WALK_SEEDS", "DEV_SEEDS", "FAMILY", "NAMES", "PARTS", "BEAT", "NAME12", "FLIPS", "TEST_SEED", "ALPHA", "NULL_INSTANCES"]

# the repository, wherever the notebook is run from
ROOT = Path(__file__).resolve().parent.parent.parent

# raw scores, read-only
RAW = ROOT / "data" / "raw"

# tables passed between notebooks
INTERIM = ROOT / "data" / "interim"

# the When in Rome analyses of the chorales, downloaded by 01_filter
ANALYSES = RAW / "when_in_rome"

# the old runs and inputs; not in the repository
ARCHIVE = ROOT / "archive"

# the development chorales, the stored runs of the final model and the outputs of the earlier scripts
VOICEGROUPS = ARCHIVE / "voicegroups"

# music21 version, as in environment.yml
MUSIC21_TAG = "v10.5.0"

# the listing of the music21 corpus on GitHub, at that tag
MUSIC21_API = f"https://api.github.com/repos/cuthbertLab/music21/git/trees/{MUSIC21_TAG}:music21/corpus"

# the download of its files, at that tag
MUSIC21_FILES = f"https://raw.githubusercontent.com/cuthbertLab/music21/{MUSIC21_TAG}/music21/corpus"

# two thirds of the threads (21 on the 32 of this machine): the generation takes the memory of one model per process, and the machine stays usable
WORKERS = os.cpu_count() * 2 // 3

# the seeds of the walk in each of its versions, on the test melodies (0 to 29)
WALK_SEEDS = 30

# the seeds of the runs on the development chorales
DEV_SEEDS = (50, 51, 52, 53, 54)

# the eight measures of the family of tests, in this order
FAMILY = ["dissonance", "attacks per cell", "after step", "after leap", "range T", "crossing", "spacing", "eighths share"]

# the name of each measure in the tables and figures
NAMES = {"dissonance": "Off-beat dissonance", "attacks per cell": "Attacks per cell", "after step": "Direction after a step", "after leap": "Direction after a leap",
         "range T": "Tenor over a tenth", "crossing": "Voice crossing", "spacing": "Wide spacing", "eighths share": "Eighth notes", "cadence TV": "Cadence TV"}

# the parts of the walk that the ablation removes, one at a time (the names of harmoniser.ARMS)
PARTS = ["A1", "ADM", "L2", "P2", "Fa", "Fb", "Min", "M1", "R2", "PAR", "OCT", "BO", "F1", "F3"]

# the beat in quarter notes
BEAT = 1

# the names of the twelve pitch classes, flats and sharps as the notebooks print them
NAME12 = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]

# the tests of notebooks 09 to 14: the random sign flips of a paired test, the seed of the tests (of the flips, the swaps and the bootstrap), the level
FLIPS = 20_000
TEST_SEED = 2026
ALPHA = 0.05
NULL_INSTANCES = 1_000   # instances of the null of Bach against himself
