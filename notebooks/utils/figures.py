"""House style and plotting helpers shared by the notebooks: Nord colours, Nimbus Roman, figures at the report's sizes."""
import json
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgba

ROOT = Path(__file__).resolve().parent.parent.parent
palette = json.load(open(ROOT / "notebooks" / "utils" / "nord.json"))
ink = muted = "#000000"   # text and lines: the black of the report's body text; the series keep the Nord colours
grid = palette["roles"]["grid"]

# Figures are drawn at their printed size, so LaTeX includes them unscaled and the text stays 8-9 pt
COLUMN = 252 / 72.27   # one column of the report in inches: \columnwidth of IEEEtran (conference, US letter) is 252 pt
PAGE = 516 / 72.27   # the full text width in inches, for figures across both columns (figure* in LaTeX): \textwidth is 516 pt
CAPTION = 8 * 72 / 72.27   # the captions' size, \footnotesize: 8 TeX points are 7.97 of matplotlib's points (1/72 inch)
SMALL = 7 * 72 / 72.27   # the table notes' size, \scriptsize: for labels that must stay below the caption
# Times, as the report's text: pdfLaTeX sets IEEEtran in Nimbus Roman No9 L, and Nimbus Roman is the same URW design
plt.rcParams.update({"font.family": "Nimbus Roman",
                     "font.size": 9, "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8})

FIGURES = ROOT / "images"   # read by the report and by the slides


def save(fig, name):
    """Save the figure as images/<name>.pdf, transparent, so it reads on the report's white page and on a light slide."""
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / f"{name}.pdf", transparent=True, metadata={"CreationDate": None})   # no date: the same figure gives the same file
