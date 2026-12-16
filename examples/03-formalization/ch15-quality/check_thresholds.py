"""Recompute the six-document example without a ranking service."""
import argparse
import json
from fractions import Fraction

SCORES = {"A": 94, "B": 86, "C": 71, "D": 69, "E": 30, "F": 22}
RELEVANT = set("ACDF")


def sweep(scores, miss_minutes):
    rows = []
    for threshold in (80, 70, 60, 20):
        selected = {key for key, value in scores.items() if value >= threshold}
        hits = len(selected & RELEVANT)
        extra = len(selected - RELEVANT)
        missed = len(RELEVANT - selected)
        rows.append({
            "threshold": threshold / 100,
            "selected": sorted(selected),
            "precision": str(Fraction(hits, len(selected))),
            "recall": str(Fraction(hits, len(RELEVANT))),
            "F1": str(Fraction(2 * hits, 2 * hits + extra + missed)),
            "minutes": 4 * extra + miss_minutes * missed,
        })
    return rows


def verify(cases):
    expected = {
        "baseline": [7, 6, 5, 8],
        "costlier_miss": [19, 14, 9, 8],
        "lower_score_B": [3, 2, 1, 8],
    }
    for key, minutes in expected.items():
        if [row["minutes"] for row in cases[key]] != minutes:
            raise ValueError(f"Wrong time cost in {key}")
    baseline = cases["baseline"]
    if [row["F1"] for row in baseline] != ["1/3", "4/7", "3/4", "4/5"]:
        raise ValueError("Check F1 denominators")
    if cases["lower_score_B"][2]["F1"] != "6/7":
        raise ValueError("Moving B across the threshold should improve precision")
    for left, right in zip(baseline, cases["costlier_miss"], strict=True):
        if left | {"minutes": right["minutes"]} != right:
            raise ValueError("Changing only cost must preserve scores and membership")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    result = {
        "baseline": sweep(SCORES, 1),
        "costlier_miss": sweep(SCORES, 5),
        "lower_score_B": sweep({**SCORES, "B": 59}, 1),
    }
    if parser.parse_args().check:
        verify(result)
    print(json.dumps(result, indent=2))
