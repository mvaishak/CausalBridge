"""Plot the two historical risk–coverage curves from the saved CSV."""

import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with args.csv.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    figure, ax = plt.subplots(figsize=(7.2, 4.2), layout="constrained")
    for panel, label, color, marker in (
        ("pilot17", "Pilot · 17 pairs", "#00685e", "o"),
        ("validation38", "Opened validation · 38 pairs", "#9b422d", "s"),
    ):
        points = [r for r in rows if r["panel"] == panel and r["risk"]]
        ax.plot(
            [float(r["coverage"]) * 100 for r in points],
            [float(r["risk"]) * 100 for r in points],
            color=color,
            marker=marker,
            markersize=3.5,
            label=label,
        )
    ax.set(
        title="Large ANM score gaps behave differently across panels",
        xlabel="Coverage (% of all pairs)",
        ylabel="Wrong directions (% of retained answers)",
        xlim=(0, 100),
        ylim=(-3, 103),
    )
    ax.grid(alpha=0.23)
    ax.legend(frameon=False, loc="upper right")
    figure.savefig(args.output, dpi=180)
    plt.close(figure)


if __name__ == "__main__":
    main()
