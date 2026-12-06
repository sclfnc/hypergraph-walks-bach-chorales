"""The pairwise projection of the harmoniser: the same walk, with every window of the model replaced by the pairs of its notes.

QUESTION. Does the walk need windows that bind more than two notes? The projection is the strongest model that uses only pairs of notes and counts only: if
it is as close to Bach as the walk, the hypergraph is not needed for what the measures see; if the walk is closer, the windows that bind three or more
notes carry information that no pair carries.

DEFINITION. harmoniser.py is not changed. Its windows, the sets of voices over a few cells or beats (items 5, 12 of its docstring), are each replaced by
the clique of their notes: a node is a note (voice, cell), an edge is a pair of notes, and the edge's class is the pair's voices and cells, the pitch of the
lower note (the octave kept), the interval to the other, the two attacks (pass 2) and the two fermata flags (pass 2: a flag per cell; pass 1: per beat).
What stays: the grid, the folds and their leave-out, the weights, method C (item 8), the entropy-weighted geometric mean over the edges (item 9), the
back-off without the octave, the walk rules 10 to 18 (groups of one or two voices, the lowest entropy first, the admission with its levels, the two
passes, the register memory, the most probable value at the cadences, the ban on parallels). What changes: the contexts. An edge votes if one of its
notes is written by the group being decided (a cell the candidate sets; a pass 1 beat j) and the other is known (the soprano, the voices written before,
the voices of the group, the cell before the span or the left beat, the beat before, the soprano's beat ahead). The edge between two notes that no candidate
sets does not vote: it would be the same for every candidate. The admission is projected in the same way: a candidate is admitted when every edge of its
two-cell (pass 2) or two-beat (pass 1) windows that it sets is seen in the other folds, on the same three levels as the model (exact class, without the
octave, and in pass 2 without the lowest note). A window that binds three notes or more is never seen whole: only its pairs are.
It is not `ord2` of notebook 13, which keeps the windows that bind at most two notes and so keeps neither the pairs of notes across cells nor the
interval between a voice's cell and another's several cells away.

SEEDS. 0 to 29, the same as the walk; the counts of the other nine folds, as the walk held out.

DECISION RULE (distances from Bach as in notebook 09: eight measures, the paired sign flip on the per-melody distances, 20,000 flips, two tails, Holm over the
one family of notebook 09's superiority tests, with the projection as a third comparator, 24 tests). The walk needs windows of three notes or more if it is
significantly closer to Bach than the projection on at least one of the eight measures. If the projection is as close, or closer on any measure, the report says so,
whatever the outcome; the projection's own distances from Bach (mean, spread, distribution, in the null of Bach against himself) are reported as for the other systems.
The walk is closer, or farther, where the adjusted p is below the level and the difference has that sign.

VARIANT `votes`, a sensitivity analysis. `ord2` of notebook 13 keeps the model's admission, whose windows bind four notes. The variant `votes` keeps the
votes on pairs and gives the admission back to the model's own windows: it separates what the votes and what the admission owe to windows of three notes
or more. The decision rule applies to the projection above, not to the variant.

argv: the file to write (npz, keys {seed}_{bch}_{pitch|attack} as 07's); optionally `votes`, the variant above (default: the projection of the definition).
"""
import os
import sys
from itertools import combinations
from multiprocessing import get_context

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harmoniser as H
from constants import WORKERS as PROCS

SEEDS = range(30)
assert not H.ABLATED, H.ABLATED

# the notes of a pair edge: (voice, cell in the span 0-4) in pass 2, (voice, beat relative to j) in pass 1, (voice, 0 or 1) in the admissions
P2_NOTES = [(v, c) for v in range(4) for c in range(5)]
P1_NOTES = sorted([(v, t) for v in range(4) for t in (-1, 0)] + [(0, 1)])
ADM_NOTES = [(v, r) for v in range(4) for r in (0, 1)]
# an edge is a vote if a lower voice's note that a candidate sets is in it (pass 2 cells 1-4, pass 1 beat 0); an admission edge, if it holds a lower voice
P2_EDGES = [e for e in combinations(P2_NOTES, 2) if any(v >= 1 and c >= 1 for v, c in e)]
P1_EDGES = [e for e in combinations(P1_NOTES, 2) if any(v >= 1 and t == 0 for v, t in e)]
ADM_EDGES = [e for e in combinations(ADM_NOTES, 2) if any(v >= 1 for v, _ in e)]
P2_SET, P1_SET, ADM_SET = set(P2_EDGES), set(P1_EDGES), set(ADM_EDGES)
LOW = 4   # the column of the lowest note in a pair key


def pair_key(tag, p1, p2, a=None, extra=None):
    """Class of a pair of notes: the voices and cells (tag), the lower pitch (the octave kept), the interval of each note from it, the attacks, the flags."""
    n = len(p1)
    p = np.stack([p1, p2], 1)
    sounding = p >= 0
    low = np.where(sounding, p, 999).min(1)
    has = low < 999
    ref = np.where(has, low, 0)
    parts = [np.broadcast_to(np.array([tag[0], tag[1] + 1, tag[2], tag[3] + 1]), (n, 4)), np.where(has, ref, H.NO_LOWEST)[:, None],
             np.where(sounding, p - ref[:, None] + H.OFFSET, H.SILENT)]
    parts += [x for x in (a, extra) if x is not None]
    return H.void(np.concatenate(parts, 1).astype(np.uint8))


def drop_low(k):
    # the class without the lowest note
    return H.void(np.ascontiguousarray(np.delete(k.view(np.uint8).reshape(len(k), -1), LOW, axis=1)))


def without_octave(k):
    # the class without the octave, the back-off of the exact class: the lowest note becomes its pitch class, no-note kept
    u = np.array(k.view(np.uint8).reshape(len(k), -1))
    u[:, LOW] = np.where(u[:, LOW] == H.NO_LOWEST, H.NO_LOWEST, u[:, LOW] % 12)
    return H.void(u)


def add_cols(k, x):
    # the class k with the columns x appended (a bar position, the flags)
    return H.void(np.concatenate([k.view(np.uint8).reshape(len(k), -1), np.asarray(x, np.uint8).reshape(len(k), -1)], 1))


def counts(name, k, f):
    # the weight in the other folds of the pair classes k of the table `name`
    return H.lookup(H.T.win[name], k, f)


def vote(tag, cnt):
    # one window's prediction from its counts (levels by candidates): (p, H / H_max)
    K = cnt.shape[1]
    p = H.probs(tag, cnt, np.array([K]))
    return p, max(-(p * np.log(p)).sum() / np.log(K), 1e-6)


def look(name, k, flags, f, bar):
    # a pass-1 table of pairs (every position, bar position, flags): the weight at the bar position, at every position and with the flags of the pair's beats
    return counts((name, 1), add_cols(k, np.full(len(k), bar)), f), counts((name, 0), k, f), counts((name, 2), add_cols(k, np.broadcast_to(flags, (len(k), 2))), f)


def add_pair_tables(T, fold):
    """The counts of the pair classes by fold, as (keys, counts, totals): T.win['pair2'] (pass 2 votes), 'pair1' (pass 1 votes, three tables: at every bar
    position, at the bar position, with the flags), 'adm2' and 'adm1' (the admissions), each with its twin without the octave and, for adm2, without the lowest note."""
    joined = {i: H.spans(g) for i, g in H.GRID.items()}
    v2, v1, v1b, v1f, a1, a2 = [], [], [], [], [], []
    for i, g in H.GRID.items():
        beats, ok = joined[i]
        n = len(beats)
        P, A, F, bar = g["pitch"].astype(int), g["attack"].astype(np.uint8), H.FERM[i], g["bar_cell"].astype(int)
        L = beats[:-1][ok]
        if len(L):
            v2.append((i, np.concatenate([pair_key((*n1, *n2), P[n1[0], L + n1[1]], P[n2[0], L + n2[1]], np.stack([A[n1[0], L + n1[1]], A[n2[0], L + n2[1]]], 1),
                                                    np.stack([F[L + n1[1]], F[L + n2[1]]], 1)) for n1, n2 in P2_EDGES])))
            R = beats[1:][ok]
            ends = (L, R)
            a1.append((i, np.concatenate([pair_key((*n1, *n2), P[n1[0], ends[n1[1]]], P[n2[0], ends[n2[1]]]) for n1, n2 in ADM_EDGES])))
            later = (L[:, None] + np.arange(1, 5)).ravel()
            phase = (bar[later] % 4)[:, None]
            a2.append((i, np.concatenate([pair_key((*n1, *n2), P[n1[0], later - 1 + n1[1]], P[n2[0], later - 1 + n2[1]],
                                                    np.stack([A[n1[0], later - 1 + n1[1]], A[n2[0], later - 1 + n2[1]]], 1), phase) for n1, n2 in ADM_EDGES])))
        ks, fs, bs = [], [], []
        for n1, n2 in P1_EDGES:
            js = np.flatnonzero(H.links(ok)[:, min(n1[1], n2[1]) + 1:max(n1[1], n2[1]) + 1].all(1))
            if len(js):
                c1, c2 = beats[js + n1[1]], beats[js + n2[1]]
                k = pair_key((*n1, *n2), P[n1[0], c1], P[n2[0], c2])
                ks.append(k); fs.append(add_cols(k, np.stack([F[c1], F[c2]], 1))); bs.append(add_cols(k, bar[beats[js]]))
        if ks:
            v1.append((i, np.concatenate(ks))); v1f.append((i, np.concatenate(fs))); v1b.append((i, np.concatenate(bs)))
    pc = lambda chunks: [(i, without_octave(k)) for i, k in chunks]
    T.win["pair2"], T.win["pair2", "pc"] = H.count_table(fold, v2), H.count_table(fold, pc(v2))
    for lv, v in enumerate((v1, v1b, v1f)):
        T.win["pair1", lv], T.win[("pair1", "pc"), lv] = H.count_table(fold, v), H.count_table(fold, pc(v))
    T.win["adm1"], T.win["adm1", "pc"] = H.count_table(fold, a1), H.count_table(fold, pc(a1))
    T.win["adm2"], T.win["adm2", "pc"] = H.count_table(fold, a2), H.count_table(fold, pc(a2))
    T.win["adm2", "0"] = H.count_table(fold, [(i, drop_low(k)) for i, k in a2])


class PairWalk(H.Walk):
    """The walk with the windows replaced by the pairs of their notes (see the docstring of the module)."""

    # ----- the admission -----

    def note(self, tag, w, cell, G, cp, ca):
        """The (pitch, attack) of voice w at a cell of the span (pass 2) or a beat of the pair (pass 1: 0 the beat before, 1 beat j), for each candidate."""
        K, a = len(cp), self.beats[self.j]
        if tag == "p2":
            if w in G and cell:
                return cp[:, G.index(w), cell - 1], ca[:, G.index(w), cell - 1].astype(np.uint8)
            return np.full(K, self.pitch[w, a + cell]), np.full(K, self.attack[w, a + cell], np.uint8)
        if w in G and cell:
            return cp[:, G.index(w), 0], None
        return np.full(K, self.pitch[w, self.beats[self.j - 1 + cell]]), None

    def unseen(self, kind, tag, j, G, cp, ca, known):
        """For each candidate of group G, the number of its edges that are not in the other folds' tables `kind`: the edges inside the two-cell windows
        (pass 2: the four passages of the span; pass 1: the two beats) that hold a note the candidate sets, of the voices the model's windows would hold."""
        self.j = j
        K, a, f = len(cp), self.beats[j], self.f
        edges = set()
        for V in ([tuple(sorted((u, G[0]))) for u in known] if len(G) == 1 else [G]):
            edges.update(combinations([(w, r) for w in V for r in (0, 1)], 2))
        total = np.zeros(K, int)
        for n1, n2 in sorted(tuple(sorted(e)) for e in edges):
            cs = [c for c in (range(4) if tag == "p2" else [0]) if (n1[0] in G and c + n1[1] >= 1) or (n2[0] in G and c + n2[1] >= 1)]
            if not cs:
                continue
            assert (n1, n2) in ADM_SET, (n1, n2)
            x1 = [self.note(tag, n1[0], c + n1[1], G, cp, ca) for c in cs]
            x2 = [self.note(tag, n2[0], c + n2[1], G, cp, ca) for c in cs]
            p1, p2 = np.concatenate([x[0] for x in x1]), np.concatenate([x[0] for x in x2])
            if tag == "p2":
                k = pair_key((*n1, *n2), p1, p2, np.stack([np.concatenate([x[1] for x in x1]), np.concatenate([x[1] for x in x2])], 1),
                             np.repeat(self.bar[a + 1 + np.array(cs)] % 4, K)[:, None])
                count = [lambda: counts("adm2", k, f), lambda: counts(("adm2", "pc"), without_octave(k), f), lambda: counts(("adm2", "0"), drop_low(k), f)][kind]()
            else:
                k = pair_key((*n1, *n2), p1, p2)
                count = counts("adm1", k, f) if kind == 0 else counts(("adm1", "pc"), without_octave(k), f)
            total += (count == 0).reshape(len(cs), K).sum(0)
        return total

    # ----- the scores -----

    def b1_votes(self, j, G, known, cp):
        """Pass 1: the predictions of the edges between the beat-j note of a voice of G and a known note: (p, H / H_max)."""
        K, b = len(cp), self.beats
        back, ahead = self.link[j]

        def pitch(v, t):
            return cp[:, G.index(v), 0] if t == 0 and v in G else np.full(K, self.pitch[v, b[j + t]])

        mine = [(g, 0) for g in G]
        others = [(u, 0) for u in known] + ([(v, -1) for v in list(G) + list(known)] if back else []) + ([(0, 1)] if ahead else [])
        bar = int(self.bar[b[j]])
        for n1, n2 in map(lambda e: tuple(sorted(e)), list(combinations(mine, 2)) + [(x, y) for x in mine for y in others]):
            assert (n1, n2) in P1_SET, (n1, n2)
            k = pair_key((*n1, *n2), pitch(*n1), pitch(*n2))
            flags = [self.F[b[j + n1[1]]], self.F[b[j + n2[1]]]]
            at, ev, lab = look("pair1", k, flags, self.f, bar)
            if not ev.sum():   # the exact class has no count at any position: the class without the octave
                at, ev, lab = look(("pair1", "pc"), without_octave(k), flags, self.f, bar)
            if ev.sum():
                yield vote("b1", np.stack([ev, at, lab]))

    def p2_votes(self, j, G, known, cp, ca):
        """Pass 2: the predictions of the edges between a cell that a voice of G sets (cells 1 to 4) and any note of the voices known or of G: (p, H / H_max)."""
        self.j = j
        K, a = len(cp), self.beats[j]
        mine = [(g, c) for g in G for c in range(1, 5)]
        others = [(g, 0) for g in G] + [(u, c) for u in known for c in range(5)]
        for n1, n2 in map(lambda e: tuple(sorted(e)), list(combinations(mine, 2)) + [(x, y) for x in mine for y in others]):
            assert (n1, n2) in P2_SET, (n1, n2)
            (p1, a1), (p2, a2) = self.note("p2", n1[0], n1[1], G, cp, ca), self.note("p2", n2[0], n2[1], G, cp, ca)
            k = pair_key((*n1, *n2), p1, p2, np.stack([a1, a2], 1), np.broadcast_to(self.F[[a + n1[1], a + n2[1]]], (K, 2)))
            n = counts("pair2", k, self.f)
            if not n.sum():   # no candidate seen on the exact class: the class without the octave
                n = counts(("pair2", "pc"), without_octave(k), self.f)
            if n.sum():
                yield vote("p2", n[None])

    def seen(self, kind, tag, j, Gs, Xs, known):
        # the model's batch is replaced: one group after the other
        return [self.unseen(kind, tag, j, G, X[:, :, 0], X[:, :, 1], known) == 0 for G, X in zip(Gs, Xs)]

    def scores(self, tag, j, groups, cands, known):
        return [self.combined(tag, j, G, known, cands[G][:, :, 0], cands[G][:, :, 1]) for G in groups]

    def combined(self, tag, j, G, known, cp, ca):
        """Pearce's mean over every edge that holds a note of group G, and its H / H_max; with the register memory in pass 1."""
        K = len(cp)
        if (r := H.trivial(K)):
            return r
        ps, ws = [], []
        for q, hn in (self.b1_votes(j, G, known, cp) if tag == "b1" else self.p2_votes(j, G, known, cp, ca)):
            ps.append(np.log(q)); ws.append(1 / hn)
        pr, hn = H.pearce(ps, ws, K)
        if tag == "b1" and self.mem is not None and self.link[j, 0] and j not in self.argmax_beats:
            pr, hn = self.with_memory(j, G, cp, pr, hn)
        return pr, hn


class PairVotesWalk(PairWalk):
    """The votes on pairs, the admission of the model (windows of up to four notes)."""
    seen = H.Walk.seen


def install(variant="pairs"):
    """The pair tables next to the model's, and the pair walk in its place (variant `votes`: only the votes are on pairs)."""
    add_pair_tables(H.T, H.FOLD)
    H.Walk = {"pairs": PairWalk, "votes": PairVotesWalk}[variant]


if __name__ == "__main__":
    out, variant = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "pairs")
    install(variant)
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
    print(f"pairwise projection ({variant}): {len(tasks)} runs written to {out}")
