"""All-pairs analysis of Terminal-Bench releases (paper Section 5.1 and the
square-root check in Section 5.3).

For every pair of systems that appear on both versions, report how many
pairwise orders stayed the same, reversed, or gained or lost a tie, how many
comparisons held before the change at margins of 0, 3 and 6 points, and how
many of those stopped holding afterwards (and how many now hold in the
opposite direction). A comparison "A scores above B"
holds when A's lower bound exceeds B's upper bound by more than the margin.
Bounds are combined by adding half-widths (main analysis) or by the square
root of the sum of their squares (exploratory check).

Usage: python scripts/pairs.py > results/pairs_output.txt
"""
import csv
import itertools
import math
import os

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
MARGINS = [0, 3, 6]


def load(name):
    """Map (agent, model, effort) to (accuracy, 95% half-width)."""
    with open(os.path.join(DATA, name)) as f:
        return {(r["agent"].lower(), r["model"].replace(" ", "-").lower(), r["effort"]):
                (float(r["acc"]), float(r["ci95"])) for r in csv.DictReader(f)}


def holds(a, ha, b, hb, m, combine):
    """True if A scores above B beyond the bounds and the margin."""
    h = ha + hb if combine == "sum" else math.hypot(ha, hb)
    return (a - b) - h > m + 1e-9


def compare(before, after, label):
    v0, v1 = load(before), load(after)
    keys = sorted(set(v0) & set(v1))
    pairs = list(itertools.combinations(keys, 2))
    same = rev = tie = 0
    for x, y in pairs:
        d0 = round(v0[x][0] - v0[y][0], 1)
        d1 = round(v1[x][0] - v1[y][0], 1)
        if (d0 == 0) != (d1 == 0):
            tie += 1
        elif d0 * d1 < 0:
            rev += 1
        else:
            same += 1
    shifts = sorted(round(v1[k][0] - v0[k][0], 1) for k in keys)
    print(f"\n## {label}: {len(keys)} matched systems, {len(pairs)} comparisons")
    print(f"orders unchanged {same}, reversed {rev}, tie gained or lost {tie}")
    print(f"score shifts: {shifts[0]} to {shifts[-1]}")
    for combine in ["sum", "sqrt"]:
        row = []
        for m in MARGINS:
            held = lost = reverse = 0
            for x, y in pairs:
                a, b = (x, y) if v0[x][0] >= v0[y][0] else (y, x)
                if holds(*v0[a], *v0[b], m, combine):
                    held += 1
                    if not holds(*v1[a], *v1[b], m, combine):
                        lost += 1
                        reverse += holds(*v1[b], *v1[a], m, combine)
            row.append(f"m={m}: held {held}, stopped holding {lost}, now hold in reverse {reverse}")
        print(f"bounds combined by {combine}: " + " | ".join(row))


def main():
    rows = list(csv.DictReader(open(os.path.join(DATA, "tb20_21.csv"))))
    pairs = list(itertools.combinations(rows, 2))
    rev = sum((float(a["tb20"]) - float(b["tb20"])) * (float(a["tb21"]) - float(b["tb21"])) < 0
              for a, b in pairs)
    shifts = sorted(round(float(r["tb21"]) - float(r["tb20"]), 1) for r in rows)
    print(f"## TB 2.0 -> 2.1: {len(rows)} systems, {len(pairs)} comparisons, "
          f"reversed {rev}, score shifts {shifts[0]} to {shifts[-1]} (no bounds published)")
    compare("tb30.csv", "tb40.csv", "TB 3.0 -> 4.0")
    compare("tb40.csv", "tb41.csv", "TB 4.0 -> 4.1")


if __name__ == "__main__":
    main()
