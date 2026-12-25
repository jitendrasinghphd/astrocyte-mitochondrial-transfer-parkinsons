"""Audit hand-located horizontal marks against the cover-inclusive iScience PDF."""

import sys
import fitz
import numpy as np
import pandas as pd

# Points in an 875 x 1136 rendering, origin at upper left. Horizontal bar centres,
# visual y estimates, baseline, top tick, axis maximum and half-width.
panels = {
    "2B": (
        6,
        [487, 514, 541, 568, 595, 622],
        [479, 412, 423, 385, 464, 442],
        484,
        366,
        50,
        7,
    ),
    "2D": (
        6,
        [493, 520, 548, 575, 602, 629],
        [670, 611, 615, 593, 642, 658],
        685,
        573,
        10000,
        7,
    ),
    "7B": (
        13,
        [221, 261, 301, 341, 381],
        [693, 803, 742, 791, 755],
        819.5,
        664,
        10000,
        11,
    ),
    "8A": (
        14,
        [148, 184, 220, 256, 293],
        [216, 264, 227, 263, 226],
        282.5,
        169.5,
        200,
        11,
    ),
    "8B": (14, [385, 420, 456, 491, 527], [233, 269, 237, 266, 236], 283, 169, 40, 11),
    "8C": (
        14,
        [621, 655, 688, 721, 755],
        [194, 250, 209, 235, 198],
        283.5,
        172,
        300,
        10,
    ),
}


def extract(path):
    doc = fitz.open(path)
    rows = []
    for panel, (page, xs, ys, zero, top, maximum, w) in panels.items():
        pix = doc[page - 1].get_pixmap(
            matrix=fitz.Matrix(5.8, 5.8), colorspace=fitz.csGRAY
        )
        img = np.frombuffer(pix.samples, dtype="uint8").reshape(pix.height, pix.width)
        for i, (x, y) in enumerate(zip(xs, ys)):
            strip = img[4 * y - 10 : 4 * y + 11, 4 * (x - w) : 4 * (x + w)]
            coverage = (strip < 100).mean(1)
            hits = np.flatnonzero(coverage > 0.78)
            if not len(hits):
                raise ValueError((panel, i, coverage.max()))
            # Read the top edge of a bar or the centre of a horizontal mean line.
            edge = hits[0] if page != 14 else np.median(hits)
            row = y + (edge - 10 + 0.5) / 4
            rows.append([panel, page, i + 1, x, row, zero, top, maximum])
    return pd.DataFrame(rows, columns="panel page group x y zero top maximum".split())


if __name__ == "__main__":
    data = extract(sys.argv[1])
    data.to_csv("marks.csv", index=False)
