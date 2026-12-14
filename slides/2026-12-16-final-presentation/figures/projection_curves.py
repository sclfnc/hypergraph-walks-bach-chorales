"""Walk Against Projection, step 1: the distributions of Figure 4 of the report on three measures, one for each verdict.

From data/interim/08_measures.csv (one share per system, run and melody; the runs pooled) with the density of notebook 14, cell 13 (a
Gaussian kernel reflected at 0 and 1, Silverman's bandwidth of Bach's values), and data/interim/09_superiority.csv for the verdicts.
Writes figures/projection_curves.tex."""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
DATA = HERE.parents[2] / "data" / "interim"
m8 = pd.read_csv(DATA / "08_measures.csv")
sup = pd.read_csv(DATA / "09_superiority.csv")
sup = sup[sup["against"] == "pairwise projection"].set_index("measure")
SHOWN = [("Bach", "nord3"), ("walk held out", "nord10"), ("pairwise projection", "nord12")]


def density(m, system, at):
    b = m8.loc[m8["system"] == "Bach", m].dropna().to_numpy()
    h = 0.9 * min(b.std(ddof=1), np.subtract(*np.percentile(b, [75, 25])) / 1.34) * len(b) ** -0.2
    x = m8.loc[m8["system"] == system, m].dropna().to_numpy()
    mirrored = np.r_[x, -x, 2 - x]
    return np.exp(-0.5 * ((at[:, None] - mirrored) / h) ** 2).sum(1) / (len(x) * h * np.sqrt(2 * np.pi))


# in pt: three panels in a column, one for each outcome: the walk closer, no difference, the projection closer
W, H, PITCH, TOP = 206.0, 29.0, 51.0, 14.0
PANELS = [("eighths share", "Eighth notes", (0.0, 0.85), (0, 20, 40, 60, 80), "closer"),
          ("dissonance", "Off-beat dissonance", (0.0, 0.5), (0, 10, 20, 30, 40, 50), "none"),
          ("after leap", "Direction after a leap", (0.0, 0.5), (0, 10, 20, 30, 40, 50), "farther")]
MARK = {"closer": (r"\faCheck", "nord14!75!black", "walk closer"), "none": (r"\faMinus", "nord4!60!nord3", "no difference"),
        "farther": (r"\faTimes", "nord11", "walk farther")}
out = [r"\begin{tikzpicture}[x=1pt,y=-1pt]"]


def node(at, text, anchor="center", size=r"\scriptsize", colour="nord0"):
    out.append(rf"\node[anchor={anchor},font={size},text={colour},inner sep=0pt] at {at} {{{text}}};")


# the legend, centred
out.append(r"\fill[nord3!25,rounded corners=1pt] (14,0) rectangle (26,7);")
node("(29,3.5)", "Bach", "west")
for x0, colour, name in ((66, "nord10", "Walk"), (112, "nord12", "Pairwise projection")):
    out.append(rf"\draw[{colour},line width=1.2pt] ({x0},3.5) -- ({x0 + 12},3.5);")
    node(f"({x0 + 15},3.5)", name, "west")
for i, (m, name, (lo, hi), ticks, expected) in enumerate(PANELS):
    r = sup.loc[m]
    assert ("closer" if r["closer"] else "farther" if r["farther"] else "none") == expected, m
    y0 = TOP + i * PITCH
    base = y0 + 10 + H
    at = np.linspace(lo, hi, 161)
    ys = {s: density(m, s, at) for s, _ in SHOWN}
    top = max(y.max() for y in ys.values())
    mark, colour, word = MARK[expected]
    node(f"(0,{y0 + 4})", rf"\textbf{{{name}}}", "west")
    node(f"({W},{y0 + 4})", rf"{{\color{{{colour}}}{mark}}}\ {word}", "east")
    for s, colour in SHOWN:
        pts = " -- ".join(f"({(a - lo) / (hi - lo) * W:.2f},{base - y / top * H:.2f})" for a, y in zip(at, ys[s]))
        if s == "Bach":
            out.append(rf"\fill[nord3!25] (0,{base}) -- {pts} -- ({W},{base}) -- cycle;")
        else:
            out.append(rf"\draw[{colour},line width=1.2pt,line join=round] {pts};")
    out.append(rf"\draw[nord3,line width=0.6pt] (0,{base}) -- ({W},{base});")
    for t in ticks:
        node(f"({(t / 100 - lo) / (hi - lo) * W:.2f},{base + 2})", rf"{t}\%", "north", colour="nord3")
out.append(r"\end{tikzpicture}")
(HERE / "projection_curves.tex").write_text("% Written by projection_curves.py from data/interim; do not edit.\n" + "\n".join(out) + "\n")
for m, *_ in PANELS:
    print(m, {s: round(float(m8.loc[m8["system"] == s, m].mean()) * 100, 1) for s, _ in SHOWN})
