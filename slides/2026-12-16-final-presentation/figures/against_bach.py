"""Figure 3 of the report (images/09_against_bach.pdf, notebook 09, cell 19) as TikZ, in the slides' font, with the walk's verdicts.

From data/interim/09_equivalence.csv: for each system and measure, the mean difference from Bach in his spreads and its 90% bootstrap
interval; the margin of the equivalence test, one spread, as a band, half of it as dashed lines; one row per measure, the walk and the
two models as a dot on its interval, the walk on top and thicker (the projection is shown only in Pairs, user 2026-12-13). Over the plot,
each system's measures equivalent within one spread. At its right, from data/interim/09_superiority.csv, row by row the walk against
each model (closer, farther or no difference), with the totals under each column. Writes figures/against_bach.tex."""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
e = pd.read_csv(HERE.parents[2] / "data" / "interim" / "09_equivalence.csv").set_index(["system", "measure"])

MEASURES = [("dissonance", "Off-beat dissonance"), ("attacks per cell", "Attacks per cell"), ("after step", "Direction after a step"),
            ("after leap", "Direction after a leap"), ("range T", "Tenor over a tenth"), ("crossing", "Voice crossing"),
            ("spacing", "Wide spacing"), ("eighths share", "Eighth notes")]
# system in the data, name, colour (those of the report), line width, dot diameter
SYSTEMS = [("walk held out", "Walk", "nord10", 1.5, 4.5), ("HMM", "Hidden Markov model", "nord7", 0.8, 3.4),
           ("DeepBach", "DeepBach", "nord15", 0.8, 3.4)]

# in pt: the right edge of the labels, the axis from -2.15 to 2.15 spreads, a row, the legend above the rows
LABEL, LEFT, WIDTH, ROW, LEGEND = 92.0, 98.0, 170.0, 13.0, 29.0
X0, X1 = -2.15, 2.15


def x(v):
    return LEFT + (v - X0) / (X1 - X0) * WIDTH


bottom = LEGEND + ROW * len(MEASURES)
out = [r"\begin{tikzpicture}[x=1pt,y=-1pt,lab/.style={anchor=east,font=\scriptsize,text=nord0,inner sep=0pt},"
       r"tick/.style={anchor=north,font=\scriptsize,text=nord3,inner sep=0pt}]"]
for i in range(0, len(MEASURES), 2):   # shaded rows, the first at the top
    out.append(rf"\fill[nord4,fill opacity=0.5] (0,{LEGEND + ROW * i:.2f}) rectangle ({LEFT + WIDTH:.2f},{LEGEND + ROW * (i + 1):.2f});")
for i in range(0, len(MEASURES), 2):
    out.append(rf"\fill[nord4,fill opacity=0.5] (280,{LEGEND + ROW * i:.2f}) rectangle (364,{LEGEND + ROW * (i + 1):.2f});")
out.append(rf"\fill[nord4,fill opacity=0.6] ({x(-1):.2f},{LEGEND:.2f}) rectangle ({x(1):.2f},{bottom:.2f});")
for v in (-0.5, 0.5):
    out.append(rf"\draw[nord3,line width=0.6pt,dash pattern=on 2.4pt off 1.8pt] ({x(v):.2f},{LEGEND:.2f}) -- ({x(v):.2f},{bottom:.2f});")
out.append(rf"\draw[nord3,line width=0.6pt] ({x(0):.2f},{LEGEND:.2f}) -- ({x(0):.2f},{bottom:.2f});")
for i, (m, name) in enumerate(MEASURES):
    y = LEGEND + ROW * (i + 0.5)
    out.append(rf"\node[lab] at ({LABEL:.2f},{y:.2f}) {{{name}}};")
    for k, (s, _, colour, lw, dot) in reversed(list(enumerate(SYSTEMS))):   # the walk drawn last, on top
        r = e.loc[(s, m)]
        yy = y + ROW * 0.2 * (k - (len(SYSTEMS) - 1) / 2)
        out.append(rf"\draw[{colour},line width={lw}pt] ({x(r['low']):.2f},{yy:.2f}) -- ({x(r['high']):.2f},{yy:.2f});")
        out.append(rf"\filldraw[{colour},draw=white,line width=0.4pt] ({x(r['difference']):.2f},{yy:.2f}) circle ({dot / 2:.2f});")
out.append(rf"\draw[nord3,line width=0.6pt] ({x(X0):.2f},{bottom:.2f}) -- ({x(X1):.2f},{bottom:.2f});")
for v in range(-2, 3):
    out.append(rf"\node[tick] at ({x(v):.2f},{bottom + 3:.2f}) {{{'$-$' if v < 0 else ''}{abs(v)}}};")
# over the plot, the equivalent measures of each system; beside it, row by row, the walk against each model
s = pd.read_csv(HERE.parents[2] / "data" / "interim" / "09_superiority.csv").set_index(["against", "measure"])
MODELS = [("HMM", r"Hidden\\Markov", "nord7", 301.0), ("DeepBach", "DeepBach", "nord15", 343.0)]

def node(at, text, anchor="center", size=r"\scriptsize", colour="nord0", more=""):
    out.append(rf"\node[anchor={anchor},font={size},text={colour},inner sep=0pt{more}] at {at} {{{text}}};")

node("(0,5)", "Equivalent to Bach, inside the band:", "west", colour="nord3")
for cx, (sy, name, colour, lw, dot) in zip((0.0, 72.0, 180.0), SYSTEMS):
    out.append(rf"\draw[{colour},line width={lw}pt] ({cx:.2f},17) -- ({cx + 12:.2f},17);")
    out.append(rf"\filldraw[{colour},draw=white,line width=0.4pt] ({cx + 6:.2f},17) circle ({dot / 2:.2f});")
    node(f"({cx + 15:.2f},17)", rf"{name.replace(' model', '')} \textbf{{{int(e.loc[sy]['equivalent'].sum())} of 8}}\strut", "west")
node("(322,3)", "Walk against")
for against, name, colour, cx in MODELS:
    node(f"({cx},19)", name, more=",align=center")
    won = lost = 0
    for i, (m, _) in enumerate(MEASURES):
        r = s.loc[(against, m)]
        y = LEGEND + ROW * (i + 0.5)
        if r["closer"]:
            won += 1; node(f"({cx},{y:.2f})", r"\faCheck", colour="nord14!75!black")
        elif r["farther"]:
            lost += 1; node(f"({cx},{y:.2f})", r"\faTimes", colour="nord11")
        else:
            node(f"({cx},{y:.2f})", r"\faMinus", colour="nord4!60!nord3")
    node(f"({cx},{bottom + 8:.2f})", f"{won} -- {lost}", size=r"\small\bfseries")
    print(f"walk against {against}: {won} closer, {lost} farther")
out.append(r"\end{tikzpicture}")
(HERE / "against_bach.tex").write_text("% Written by against_bach.py from data/interim/09_equivalence.csv; do not edit.\n" + "\n".join(out) + "\n")
walk = e.loc["walk held out"]
print(f"walk equivalent on {int(walk['equivalent'].sum())} of {len(walk)}; step {walk.loc['after step', 'difference']:+.2f}")
