"""The data of the slide Pairs of Notes: the distribution across the melodies of three of the eight measures for Bach,
the walk and its pairwise projection (data/interim/08_measures.csv: the 136 test melodies; Bach's value on each melody; for the walk and the projection the values of the thirty runs pooled). A
Gaussian kernel density with Silverman's bandwidth, drawn as a closed path of TikZ coordinates, filled lightly; one height scale for the three curves of a panel. Writes figures/pairs_density_0.tex, _1 and _2, the commands that the slide inputs, one file for each panel (a card of its own), the baseline of the curves at y = 0. Three panels: the direction after a step and the eighth notes, where the pairs lie far from Bach and the walk near, and the direction after a leap, where the three curves overlap.
Run with the environment of the notebooks: /home/francesco/miniconda3/envs/alcna/bin/python pairs_density.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
INTERIM = ROOT / "data" / "interim"
measures = pd.read_csv(INTERIM / "08_measures.csv")
names = pd.read_csv(INTERIM / "06_test_melodies.csv").query("compared")["bch"].tolist()
assert len(names) == 136

SYSTEMS = [("Bach", "nord3"), ("walk held out", "nord10"), ("pairwise projection", "nord15")]
PANELS = [("after step", 0.0, 1.0, "Direction after a step", "walk\\\\closer"), ("eighths share", 0.0, 1.0, "Eighth notes", "walk\\\\closer"),
          ("after leap", 0.0, 1.0, "Direction after a leap", "pairs\\\\closer")]   # measure, x range (share: 0 to 100% for the three, one scale), title, who is closer
WIDTH, HEIGHT = 5.0, 0.62   # cm of the panel: the x range and the tallest curve


def values(system, m):
    g = measures[measures["system"] == system].set_index("bch")
    v = g.loc[names, m] if system == "Bach" else g.loc[g.index.isin(names), m]
    return v.dropna().to_numpy()


def kde(v, grid):
    h = 0.9 * min(v.std(ddof=1), (np.percentile(v, 75) - np.percentile(v, 25)) / 1.34) * len(v) ** -0.2
    return np.exp(-0.5 * ((grid[:, None] - v[None, :]) / h) ** 2).sum(1) / (len(v) * h * np.sqrt(2 * np.pi))


for k, (m, lo, hi, title, note) in enumerate(PANELS):
    out = []
    grid = np.linspace(lo, hi, 120)
    curves = [(kde(values(s, m), grid), colour) for s, colour in SYSTEMS]
    top = max(c.max() for c, _ in curves)
    y0 = 0.0
    out.append(rf"\node[anchor=west,font=\small\bfseries] at (-0.6,{y0 + 0.85:.2f}) {{{title}}};")
    out.append(rf"\node[font=\scriptsize,text=nord3,anchor=east,align=right] at ({WIDTH},{y0 + 0.4:.2f}) {{{note}}};")
    out.append(rf"\draw[nord3!55!nord6,line width=0.5pt] (0,{y0}) -- ({WIDTH},{y0});")
    for share in np.arange(np.ceil(lo * 5) / 5, hi + 1e-9, 0.2):
        x = (share - lo) / (hi - lo) * WIDTH
        out.append(rf"\node[font=\scriptsize,text=nord3,below] at ({x:.3f},{y0}) {{{share * 100:.0f}\%}};")
    for (c, colour), (s, _) in zip(curves, SYSTEMS):
        pts = " -- ".join(f"({(g - lo) / (hi - lo) * WIDTH:.3f},{y0 + v / top * HEIGHT:.3f})" for g, v in zip(grid, c))
        out.append(rf"\fill[{colour},opacity=0.35] ({0:.3f},{y0}) -- {pts} -- ({WIDTH:.3f},{y0}) -- cycle;")
        out.append(rf"\draw[{colour},line width=1pt] {pts};")
    (HERE / f"pairs_density_{k}.tex").write_text("\n".join(out) + "\n")
for m, lo, hi, *_ in PANELS:
    print(m, {s: round(float(np.mean(values(s, m))), 3) for s, _ in SYSTEMS}, {s: round(float(np.std(values(s, m), ddof=1)), 3) for s, _ in SYSTEMS})
