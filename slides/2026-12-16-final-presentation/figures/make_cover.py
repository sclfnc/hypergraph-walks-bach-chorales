"""The picture of the cover: images/hyperedge_shapes_b.pdf (the score and the four hyperedges of BWV 316, Figure 2 of the report) recoloured
for the dark ground of the title slide and faded out towards the top left: the picture shows at the bottom right, where the hyperedges are. The ink of the figure
becomes the alpha channel (white paper is transparent), its colour is lightened towards nord5, and the alpha is multiplied by a
smooth ramp and by a distance from the text of the cover, so that the shading follows the lines of the title, the subtitle and the author. Writes cover_grid.png in this folder; images/ is not touched."""
import subprocess, tempfile
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
SRC = HERE.parents[2] / "images/hyperedge_shapes_b.pdf"
PEAK = 0.7      # the largest opacity of the score, at the bottom right of the picture
SLOPE = 1.2     # how much faster the opacity rises down the picture than across it: the visible part is narrow at the top and wide at the bottom
FROM, OVER = 0.25, 0.45   # the opacity starts at this value of the slope and is full OVER later (a smooth step)
LEFT = 0.12     # the share of the width at the left that always fades out, so that the text on the left stays clear
# where talk.tex puts the picture on the page (points; its width, its left edge from the left of the page, its bottom edge below the page)
# and the lines of text of the cover (x0, y0, x1, y1, from the top left of the page; measured on page 1 of talk.pdf)
WIDTH, LEFT_AT, BELOW, PAGE_H = 400, 220, 50, 283.465
TEXT = [(28, 66, 345, 94), (28, 102, 224, 129), (28, 135, 72, 139), (28, 147, 261, 164),
        (28, 208, 108, 221), (28, 222, 209, 246), (28, 247, 95, 257)]
PAGE_W, EDGE = 453.543, 28.5   # the picture fades out over the last EDGE points before every edge of the page, into the colour of the ground
CLEAR, SOFT = 6, 55   # no picture within CLEAR points of a line of text, full opacity SOFT points further
NORD5 = np.array([0xE5, 0xE9, 0xF0]) / 255

with tempfile.TemporaryDirectory() as tmp:
    subprocess.run(["pdftoppm", "-r", "300", "-png", "-singlefile", str(SRC), f"{tmp}/fig"], check=True)
    rgb = np.asarray(Image.open(f"{tmp}/fig.png").convert("RGB"), dtype=float) / 255

ink = 1 - rgb.min(axis=2)                                   # how much of the pixel is ink
colour = np.clip((rgb - (1 - ink[..., None])) / np.maximum(ink[..., None], 1e-6), 0, 1)   # the ink's own colour, black for black
sat = np.clip(3 * (colour.max(axis=2) - colour.min(axis=2)), 0, 1)[..., None]   # 0 for the black of the score, 1 for the coloured hyperedges
colour = (1 - sat) * (0.35 * colour + 0.65 * NORD5) + sat * (0.75 * colour + 0.25 * NORD5)   # black becomes light grey, the colours stay
h, w = ink.shape
smooth = lambda t: t * t * (3 - 2 * t)
u = np.linspace(0, 1, w)[None, :]                           # 0 at the left, 1 at the right
v = np.linspace(0, 1, h)[:, None]                           # 0 at the top, 1 at the bottom
x = LEFT_AT + np.linspace(0, WIDTH, w)[None, :]             # the page coordinates of each pixel, in points
y = PAGE_H + BELOW - WIDTH * h / w + np.linspace(0, WIDTH * h / w, h)[:, None]
dist = np.full((h, w), np.inf)
for x0, y0, x1, y1 in TEXT:
    dist = np.minimum(dist, np.hypot(np.maximum(np.maximum(x0 - x, x - x1), 0), np.maximum(np.maximum(y0 - y, y - y1), 0)))
near_text = smooth(np.clip((dist - CLEAR) / SOFT, 0, 1))
to_edge = np.minimum(np.minimum(x, PAGE_W - x), np.minimum(y, PAGE_H - y))     # the distance to the nearest edge of the page
edge_fade = smooth(np.clip(to_edge / EDGE, 0, 1))
fade = smooth(np.clip(((u + SLOPE * v) / (1 + SLOPE) - FROM) / OVER, 0, 1)) * smooth(np.clip(u / LEFT, 0, 1)) * near_text * edge_fade
alpha = np.clip(ink * PEAK * (1 + 0.8 * sat[..., 0]), 0, 1) * fade   # the hyperedges a little stronger than the score
out = np.dstack([colour, alpha])
Image.fromarray((out * 255).round().astype(np.uint8), "RGBA").save(HERE / "cover_grid.png")
print("cover_grid.png", w, "x", h)
