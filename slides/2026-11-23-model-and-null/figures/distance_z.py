"""The data of the slide Model Comparison: the z-score of each system's mean against Bach in the null of Bach against himself (notebook 09,
data/interim/09_distance.csv). Writes figures/distance_z.tex, the TikZ commands that the slide inputs: one row per measure, a dot per system
at x = z / 4 (clipped at |z| = 10, the true value written), filled if the system is different from Bach after Holm (p < 0.05), hollow if not,
and on the right the same mark in grey, one column for each system, and under it the number of measures on which it is not distinguishable."""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
d = pd.read_csv(HERE.parents[2] / "data" / "interim" / "09_distance.csv")

ROWS = [("dissonance", "Off-beat dissonance"), ("attacks per cell", "Attacks per cell"), ("eighths share", "Eighth notes"),
        ("after step", "Direction after a step"), ("after leap", "Direction after a leap"), ("range T", "Tenor over a tenth"),
        ("crossing", "Voice crossing"), ("spacing", "Wide spacing"), ("cadence TV", "Cadence TV")]
# system in the data, colour, column of its check; drawn in this order, the walk on top
SYSTEMS = [("DeepBach", "nord0", 6.05), ("HMM", "nord11", 4.9), ("walk held out", "nord10", 3.85)]
CLIP = 10.0
out = []
for i, (m, label) in enumerate(ROWS):
    out.append(rf"\draw[nord3!30!nord6,line width=0.5pt] (-2.7,-{i}) -- (2.7,-{i});")
    out.append(rf"\node[anchor=east,font=\small] at (-2.75,-{i}) {{{label}}};")
    for s, colour, column in SYSTEMS:
        r = d[(d["system"] == s) & (d["measure"] == m)].iloc[0]
        z, different = r["z"], bool(r["p Holm"] < 0.05)
        x = max(-CLIP, min(CLIP, z)) / 4
        style = "dot" if different else "ring"
        out.append(rf"\node[{style}={colour}] at ({x:.3f},-{i}) {{}};")
        if abs(z) > CLIP:   # off the scale: two slanted bars between the dot and the centre of the plot, and its value
            s = 1 if z > 0 else -1
            out.append(rf"\foreach \dx in {{0,{s * 0.09}}} \fill[white] ({x - s * 0.5:.3f}+\dx,-{i}-0.3) -- ({x - s * 0.44:.3f}+\dx,-{i}-0.3) -- ({x - s * 0.38:.3f}+\dx,-{i}+0.3) -- ({x - s * 0.44:.3f}+\dx,-{i}+0.3) -- cycle;")
            out.append(rf"\foreach \dx in {{0,{s * 0.09}}} \draw[{colour},line width=0.6pt] ({x - s * 0.5:.3f}+\dx,-{i}-0.3) -- ({x - s * 0.44:.3f}+\dx,-{i}+0.3);")
            out.append(rf"\node[font=\tiny,text={colour},anchor=south] at ({x:.3f},-{i}+0.12) {{{z:+.1f}}};")
        out.append(rf"\node[{style}=nord3] at ({column},-{i}) {{}};")   # the same mark as the dot of the plot, in grey: no tick, which would read as "alike"
for s, colour, column in SYSTEMS:
    t = d[d["system"] == s]
    n = int((~(t["p Holm"] < 0.05)).sum())
    name = {"walk held out": "Walk", "HMM": "HMM", "DeepBach": "DeepBach"}[s]
    out.append(rf"\node[font=\scriptsize\bfseries,text=nord0,above] at ({column},0.5) {{{name}}};")
    out.append(rf"\node[font=\scriptsize,text=nord0,below] at ({column},-{len(ROWS) - 0.5}) {{{{\tikz[baseline=-0.5ex]\draw[nord3,line width=0.9pt,fill=white] (0,0) circle (2.5pt);\,{n}/9}}}};")
(HERE / "distance_z.tex").write_text("\n".join(out) + "\n")
print("\n".join(out[-8:]))
