"""Figure 2: change in each matched system's displayed accuracy across three
Terminal-Bench revisions, with the median 95% half-width on version 4.0
shaded for scale.

Usage: python scripts/figure2.py  (writes results/figure2.png)
"""
import csv
import os
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from pairs import DATA, load


def main():
    rows = list(csv.DictReader(open(os.path.join(DATA, "tb20_21.csv"))))
    s21 = [float(r["tb21"]) - float(r["tb20"]) for r in rows]
    v30, v40, v41 = load("tb30.csv"), load("tb40.csv"), load("tb41.csv")
    s40 = [v40[k][0] - v30[k][0] for k in set(v30) & set(v40)]
    s41 = [v41[k][0] - v40[k][0] for k in set(v40) & set(v41)]
    median_half_width = statistics.median(v[1] for v in v40.values())
    series = [("2.0 → 2.1\n28 of 89 tasks fixed\n(14 systems)", s21),
              ("3.0 → 4.0\nresources, 19 fixes, 8 removals\n(8 matched systems)", s40),
              ("4.0 → 4.1\nverifier fixes, regrade\n(35 matched systems)", s41)]
    fig, ax = plt.subplots(figsize=(6.5, 2.9), dpi=200)
    ax.axvspan(-median_half_width, median_half_width, color="0.9", zorder=0)
    ax.axvline(0, color="0.5", lw=0.8)
    for i, (_, shifts) in enumerate(series):
        y = len(series) - 1 - i
        ax.scatter(shifts, [y] * len(shifts), s=18, color="0.15", alpha=0.75, zorder=3)
    ax.set_yticks(range(len(series)))
    ax.set_yticklabels([label for label, _ in series][::-1], fontsize=7.5)
    ax.set_xlabel("Change in displayed accuracy (percentage points)", fontsize=8)
    ax.tick_params(axis="x", labelsize=8)
    for side in ["top", "right"]:
        ax.spines[side].set_visible(False)
    ax.set_ylim(-0.6, 2.5)
    plt.tight_layout()
    plt.savefig(os.path.join(DATA, "..", "results", "figure2.png"))
    print("median 95% half-width on TB 4.0:", median_half_width)


if __name__ == "__main__":
    main()
