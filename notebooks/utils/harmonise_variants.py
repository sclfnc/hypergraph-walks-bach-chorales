"""The harmoniser on the 137 test melodies, held out by tune, seeds 0 to 29, for one variant of the ablation of notebook 13.

A variant removes pieces of the walk (as harmonise_test.py does with HARMONISER_ABLATE; the others are put back one by one on the counts alone), keeps only the windows that bind few notes, takes
away a window shape, or counts fewer chorales. harmoniser.py is not changed: its constants are replaced here, in memory, before the tables are counted.

argv: the name of a variant (VARIANTS), then the file to write.
"""
import os
import sys
from multiprocessing import get_context

import numpy as np
import pandas as pd

# the notebooks import this file as utils.harmonise_variants: the folder of the scripts must be on the path for the constants and the model
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from constants import WORKERS as PROCS

SEEDS = range(30)
RULES = ["A1", "ADM", "L2", "P2", "Min", "M1", "Fa", "Fb", "R2", "PAR"]
# the windows of the walk: pass 1 (beats back, beats ahead), pass 2 (first cell, cells)
BEAT, SPAN = ((0, 0), (0, 1), (1, 0)), ((0, 5), (0, 3), (2, 3))
# the small windows of pass 2: one cell of a voice or of two, and two consecutive cells of a voice; the windows of the model are kept
SMALL = tuple((o, 1) for o in range(1, 5)) + tuple((o, 2) for o in range(4))
NODES = 99
# a variant: pieces removed (arms), pass 1's windows, pass 2's windows, the most notes a window may bind, the voting sets that stay, the share of chorales counted
VARIANTS = {
    "full": {},
    # the rules, removed together
    "counts_only": dict(arms=RULES),
    "pair_FaFb": dict(arms=["Fa", "Fb"]), "pair_OCTBO": dict(arms=["OCT", "BO"]), "pair_MinM1": dict(arms=["Min", "M1"]), "pair_L2P2": dict(arms=["L2", "P2"]),
    # one rule added to the counts, the others still removed; the admission with its refinements (L2, P2) removed, and with the ban on parallels
    **{f"add_{r}": dict(arms=[x for x in RULES if x != r]) for r in ("A1", "Min", "M1", "Fa", "Fb", "R2")},
    "add_ADM": dict(arms=[x for x in RULES if x != "ADM"]), "add_ADMPAR": dict(arms=[x for x in RULES if x not in ("ADM", "PAR")]),
    # the shapes of the windows
    "no5": dict(span=((0, 3), (2, 3))), "no3": dict(span=((0, 5),)), "no_first3": dict(span=((0, 5), (2, 3))), "no_last3": dict(span=((0, 5), (0, 3))),
    "no_beat": dict(beat=((0, 1), (1, 0))), "no_ahead": dict(beat=((0, 0), (1, 0))), "no_back": dict(beat=((0, 0), (0, 1))),
    "no_one": dict(no_one=True),
    # the order: the windows that bind at most k notes (a window of v voices over c cells binds v * c), the small windows included
    "ord2": dict(span=SMALL + SPAN, nodes=2), "ord3": dict(span=SMALL + SPAN, nodes=3), "ord6": dict(span=SMALL + SPAN, nodes=6), "ord15": dict(span=SMALL + SPAN, nodes=15),
    "ord2_norules": dict(span=SMALL + SPAN, nodes=2, arms=RULES),
    # the data: a quarter and a half of the chorales in the counts, drawn at random once
    "data25": dict(keep=0.25), "data50": dict(keep=0.5),
}

if __name__ == "__main__":
    name, out = sys.argv[1:3]
    spec = VARIANTS[name]
    # harmoniser reads HARMONISER_ABLATE when it is imported
    os.environ["HARMONISER_ABLATE"] = ",".join(spec.get("arms", []))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import harmoniser as H

    assert (H.BEAT_WINDOWS, H.SPAN_WINDOWS) == (BEAT, SPAN) and not (H.ABLATED - set(spec.get("arms", [])))
    # a window votes only if it binds at most NODES notes
    H.BEAT_WINDOWS, H.SPAN_WINDOWS, H.NODES = spec.get("beat", BEAT), spec.get("span", SPAN), spec.get("nodes", NODES)

    if spec.get("no_one"):
        orig = H.voting_sets
        H.voting_sets = lambda G, known: (V for V in orig(G, known) if len(V) > 1)

    # fewer chorales in the counts: a chorale of weight 0 adds nothing to any table
    if "keep" in spec:
        drop = np.random.default_rng(0).permutation(len(H.corpus))[int(spec["keep"] * len(H.corpus)):]
        H.WEIGHT = H.WEIGHT.copy()
        H.WEIGHT[drop] = 0
    H.T = H.build_tables(H.FOLD)

    melodies = pd.read_csv(H.INTERIM / "06_test_melodies.csv")
    z = np.load(H.INTERIM / "06_test_melodies.npz")
    for m in melodies.itertuples():
        s = z[f"{m.bch}_soprano"]
        H.add_melody(m.ident, s, z[f"{m.bch}_attack"], z[f"{m.bch}_bar"], np.zeros(len(s), int), z[f"{m.bch}_fermata"], m.fold)

    # longest first, so the processes stay busy
    bch = dict(zip(melodies["ident"], melodies["bch"]))
    tasks = sorted([(seed, i) for seed in SEEDS for i in bch], key=lambda a: -len(H.GRID[a[1]]["segment"]))
    with get_context("fork").Pool(PROCS) as pool:
        done = dict(pool.imap_unordered(H.job, tasks))
    failed = [a for a in tasks if H.checks(a[1], *done[a]) != (True, True, 0)]
    assert not failed, failed
    np.savez_compressed(out, **{f"{seed}_{bch[i]}_{k}": np.asarray(done[seed, i][n]).astype(np.int64 if n == 0 else bool)
                                for seed, i in tasks for n, k in ((0, "pitch"), (1, "attack"))})
    print(f"{name}: {len(tasks)} runs written to {out}")
