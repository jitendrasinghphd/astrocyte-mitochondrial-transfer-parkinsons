"""Convert the published axis positions to approximate means and compare matched arms."""

import json
from pathlib import Path
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

panels = {
    "2B": (
        "Early apoptosis",
        "%",
        "Lower values reflect a smaller early apoptotic fraction.",
    ),
    "2D": (
        "Intracellular calcium",
        "Fluo-4 MFI",
        "Fluo-4 fluorescence is a relative signal, not a calibrated calcium concentration.",
    ),
    "7B": (
        "TH immunoreactivity",
        "TH MFI",
        "Signal intensity in TH-positive regions does not count surviving neurons.",
    ),
    "8A": (
        "Distance traveled",
        "cm / 30 min",
        "Horizontal movement in the open field during a 30-minute session.",
    ),
    "8B": (
        "Rearing activity",
        "counts / 30 min",
        "Vertical exploration in the same open-field session.",
    ),
    "8C": (
        "Rotarod latency",
        "seconds",
        "Longer latency to fall indicates better performance on this task.",
    ),
}
cells = ["Untreated", "6-OHDA", "md-ACM", "mdivi-1", "md-ACM + mito", "mdivi-1 + mito"]
animals = ["Control", "6-OHDA", "Mito", "mdivi-1", "mdivi-1 + mito"]


def calibrate(m):
    d = m.copy()
    if d.isna().any().any() or d.duplicated(["panel", "group"]).any():
        raise ValueError("Missing or duplicate marks")
    if set(d.panel) != set(panels):
        raise ValueError("Panel mismatch")
    for p, g in d.groupby("panel"):
        if sorted(g.group) != list(range(1, 7 if p.startswith("2") else 6)):
            raise ValueError("Group mismatch")
    if not ((d.top < d.y) & (d.y < d.zero) & (d.maximum > 0)).all():
        raise ValueError("Invalid calibration")
    d["label"] = [
        (cells if p.startswith("2") else animals)[i - 1]
        for p, i in zip(d.panel, d.group)
    ]
    d["unit"] = d.panel.map({p: v[1] for p, v in panels.items()})
    d["per_pixel"] = d.maximum / (d.zero - d.top)
    d["estimate"] = (d.zero - d.y) * d.per_pixel
    return d


def gap(d):
    rows = []
    for p in ["7B", "8A", "8B", "8C"]:
        s = d[d.panel == p].set_index("group")
        c, l, t = s.estimate.loc[[1, 2, 3]]
        e = s.per_pixel.iloc[0]
        if c - l <= 2 * e:
            raise ValueError("Unstable denominator")
        values = [
            100 * (t + i * e - l - j * e) / (c + k * e - l - j * e)
            for i in [-1, 1]
            for j in [-1, 1]
            for k in [-1, 1]
        ]
        rows.append([p, 100 * (t - l) / (c - l), min(values), max(values)])
    return pd.DataFrame(rows, columns=["panel", "gap_pct", "low", "high"])


def chart(g):
    navy, teal, gray = "#112f44", "#00786b", "#526b7a"
    fig, ax = plt.subplots(figsize=(11, 5.4))
    fig.subplots_adjust(left=0.25, right=0.88, bottom=0.24, top=0.69)
    fig.text(
        0.05,
        0.9,
        "PARKINSON DISEASE MODELS     /     FIGURES 7B AND 8A–C",
        color=teal,
        weight="bold",
        size=11,
    )
    fig.text(
        0.05,
        0.79,
        "How far did each group mean move toward control?",
        color=navy,
        weight="bold",
        size=19,
    )
    for y, row in g.iterrows():
        v = row.gap_pct
        ax.plot([0, 100], [y, y], color="#e2ebed", lw=9, solid_capstyle="round")
        ax.plot([0, v], [y, y], color=teal, lw=9, solid_capstyle="round")
        ax.plot(
            [row.low, row.high], [y, y], color=navy, lw=2, marker="|", markersize=15
        )
        ax.scatter(v, y, s=48, c=navy, zorder=4)
        ax.text(106, y, f"{v:.0f}%", color=navy, weight="bold", va="center", size=14)
    ax.set(
        yticks=range(4),
        yticklabels=[panels[p][0] for p in g.panel],
        xticks=[0, 25, 50, 75, 100],
        xticklabels=["Lesion  0%", "25%", "50%", "75%", "Control  100%"],
        ylim=(3.5, -0.5),
        xlim=(-2, 102),
    )
    ax.tick_params(length=0, pad=10, labelcolor=navy, labelsize=11)
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.text(
        0.05,
        0.078,
        "Approximate means read from published plots. Whiskers show ±1 pixel sensitivity of the marks, not confidence intervals.",
        color=gray,
        size=10,
    )
    fig.text(
        0.05,
        0.032,
        "Singh et al.   /   iScience 29, 118138 (2026)   /   doi.org/10.1016/j.isci.2026.118138",
        color=gray,
        size=9,
    )
    fig.savefig("overview.png", dpi=155)
    plt.close(fig)


def run():
    d = calibrate(pd.read_csv("marks.csv"))
    g = gap(d)
    d.to_csv("study_data.csv", index=False)
    g.to_csv("comparison.csv", index=False)
    chart(g)
    data = []
    for p, (title, unit, note) in panels.items():
        group = d[d.panel == p]
        data.append(
            dict(
                panel=p,
                title=title,
                unit=unit,
                note=note,
                maximum=int(group.maximum.iloc[0]),
                rows=group[["label", "estimate", "per_pixel"]].to_dict("records"),
            )
        )
    template = Path("template.html").read_text()
    Path("dashboard.html").write_text(template.replace("__PANELS__", json.dumps(data)))
    return g


if __name__ == "__main__":
    print(run().round(1))
