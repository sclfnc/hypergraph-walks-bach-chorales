"""The harmoniser on the 137 test melodies, with the piece removed that HARMONISER_ABLATE names (none: the full model), seeds 0 to 29.

argv: held_out | all_data, then the file to write. held_out counts each melody without the folds of its tune; all_data counts all the
chorales. A separate process for each version, because harmoniser reads HARMONISER_ABLATE once, when it is imported.
"""
import sys
from multiprocessing import get_context

import numpy as np
import pandas as pd

import harmoniser
from constants import WORKERS as PROCS

SEEDS = range(30)

if __name__ == "__main__":
    mode, out = sys.argv[1:3]
    assert mode in ("held_out", "all_data")
    melodies = pd.read_csv(harmoniser.INTERIM / "06_test_melodies.csv")
    z = np.load(harmoniser.INTERIM / "06_test_melodies.npz")

    # all_data: every chorale counted, none left out, and the melodies all under one fold label
    if mode == "all_data":
        harmoniser.FOLD = np.zeros(len(harmoniser.corpus), harmoniser.FOLD.dtype)
        harmoniser.T = harmoniser.build_tables(harmoniser.FOLD)
    for m in melodies.itertuples():
        s = z[f"{m.bch}_soprano"]
        harmoniser.add_melody(m.ident, s, z[f"{m.bch}_attack"], z[f"{m.bch}_bar"], np.zeros(len(s), int), z[f"{m.bch}_fermata"], 1 if mode == "all_data" else m.fold)

    # longest first, so the processes stay busy
    bch = dict(zip(melodies["ident"], melodies["bch"]))
    tasks = sorted([(seed, i) for seed in SEEDS for i in bch], key=lambda a: -len(harmoniser.GRID[a[1]]["segment"]))
    with get_context("fork").Pool(PROCS) as pool:
        done = dict(pool.imap_unordered(harmoniser.job, tasks))
    failed = [a for a in tasks if harmoniser.checks(a[1], *done[a]) != (True, True, 0)]
    assert not failed, failed
    np.savez_compressed(out, **{f"{seed}_{bch[i]}_{k}": np.asarray(done[seed, i][n]).astype(np.int64 if n == 0 else bool)
                                for seed, i in tasks for n, k in ((0, "pitch"), (1, "attack"))})
    print(f"{mode}, ablated {sorted(harmoniser.ABLATED) or 'nothing'}: {len(tasks)} runs written to {out}")
