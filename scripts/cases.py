"""Ten-case test of the two-question screen (paper Table 2, Appendix B, and
the exploratory checks in Section 5.3).

Each case is one conclusion before and after a benchmark change. The screen
refers a case when Question 1 flags it (a comparison that held before fails
or becomes unresolved), when Question 2 flags it (the change exposed a
defect in tasks behind a cited score), or when neither can be answered
("cannot determine"). The script compares the screen with reviewing every
change and with reviewing only when versioning calls for new runs, against
the Code-required decisions fixed on November 12, 2026
(configs/protocol_2026-11-12.md, section 4).

Usage: python scripts/cases.py > results/cases_output.txt
"""
import math

MARGINS = [0, 3, 6]

# form "S": N scores no higher than R within the margin (values N, hN, R, hR)
# form "G": A scores above B beyond the margin (values A, hA, B, hB)
# None as a half-width means the source gives no defined bound.
# Fields: form, before, after, defect exposed (None = cannot tell),
#         maintainer calls for new runs, corrected post-change scores available
CASES = {
    "R1": ("S", (73.3, None, 76.0, None), (79.1, None, 77.3, None), True, True, False),
    "R2": ("S", (34.0, 3.4, 34.6, 3.1), (44.5, 3.8, 37.3, 3.8), True, True, True),
    "R3": ("S", (61.8, 2.9, 64.8, 3.1), (63.9, 3.0, 65.8, 3.1), True, False, True),
    "R4": ("G", (58, None, 54, None), (61, None, 70, None), None, False, False),
    "R5": ("G", (20.8, 2.7, 18.6, 3.0), (20.8, 2.7, 3.51, None), True, False, False),
    "C1": ("S", (50, 3, 60, 3), (50, 3, 60, 3), False, False, True),
    "C2": ("S", (50, 3, 60, 3), (58, 3, 60, 3), False, True, True),
    "C3": ("S", (50, 3, 60, 3), (50, 3, 60, 3), True, True, True),
    "C4": ("S", (50, 3, 60, 3), (55, 3, 65, 3), False, True, True),
    "C5": ("G", (52, 3, 50, 3), (50, 3, 52, 3), False, False, True),
}
# 1 = the Code requires a review on the author's reading (fixed before scoring)
REQUIRED = {"R1": 1, "R2": 1, "R3": 0, "R4": 1, "R5": 0,
            "C1": 0, "C2": 1, "C3": 1, "C4": 0, "C5": 0}


def holds(form, a, ha, b, hb, m, combine="sum"):
    """Whether the comparison holds; None if a bound is undefined."""
    if ha is None or hb is None:
        return None
    h = ha + hb if combine == "sum" else math.hypot(ha, hb)
    if form == "G":
        return (a - b) - h > m + 1e-9
    return (a - b) + h <= m + 1e-9


def screen(case, m, combine="sum", use_q1=True, refined=False):
    """Return (refer, explanation) for one case at margin m."""
    form, before, after, defect, _, corrected = CASES[case]
    held_before = holds(form, *before, m, combine)
    held_after = holds(form, *after, m, combine)
    q1 = use_q1 and held_before is True and held_after is not True
    if defect is None and held_before is None and held_after is None:
        return True, "cannot determine"
    q2 = bool(defect)
    if refined and q2 and corrected and held_before is not None and held_after is not None:
        q2 = False  # exploratory: corrected scores with bounds exist, so Question 1 decides
    note = f"held before {held_before}, after {held_after}; Q1 {'flag' if q1 else '-'}; Q2 {'flag' if q2 else '-'}"
    return q1 or q2, note


def tally(required, refer):
    caught = [c for c in CASES if required[c] and refer(c)]
    missed = [c for c in CASES if required[c] and not refer(c)]
    extra = [c for c in CASES if not required[c] and refer(c)]
    return f"caught {len(caught)} of {len(caught) + len(missed)}, missed {missed}, extra {len(extra)} {extra}"


def report(title, required):
    print(f"\n## {title}")
    for m in MARGINS:
        print(f"screen, m={m}: " + tally(required, lambda c: screen(c, m)[0]))
    print("every-change rule: " + tally(required, lambda c: True))
    print("rerun rule: " + tally(required, lambda c: CASES[c][4]))


def main():
    print("## Screen decisions per case")
    for c in CASES:
        print(c, " | ".join(f"m={m}: {'REFER' if screen(c, m)[0] else 'no'} ({screen(c, m)[1]})"
                            for m in MARGINS))
    report("Code-required decisions (Table 2)", REQUIRED)
    print("\n## Exploratory checks (Section 5.3)")
    for m in MARGINS:
        print(f"refined Question 2, m={m}: " + tally(REQUIRED, lambda c: screen(c, m, refined=True)[0]))
    for m in MARGINS:
        print(f"without Question 1, m={m}: " + tally(REQUIRED, lambda c: screen(c, m, use_q1=False)[0]))
    for m in MARGINS:
        print(f"square-root bounds, m={m}: " + tally(REQUIRED, lambda c: screen(c, m, combine="sqrt")[0]))
    report("R3 relabeled as Code-required", dict(REQUIRED, R3=1))


if __name__ == "__main__":
    main()
