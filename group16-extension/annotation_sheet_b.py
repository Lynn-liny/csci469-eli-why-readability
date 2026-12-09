#!/usr/bin/env python3
"""Agreement of the human Sheets B and C with each other, the released labels and the AI reference.

Sheet B was labelled blind by a second group member (Tony Dong) and Sheet C by
a third (Mark Zhang), each from the blank template and the guideline only.
Item 40 is left out of every Sheet C comparison: its published label (the
graduate-intended blue-light explanation, rated high school) was shown on a
talk slide before Sheet C was labelled. Sheet A labels are not in the
repository, so A vs B is reported only once a reviewed A export is supplied:

    python annotation_sheet_b.py [--a path/to/sheet_A.csv]

Writes results/annotation/agreement_sheet_b.json (Sheet B, all 100 items) and
results/annotation/agreement_sheet_c.json (Sheet C, 99 items).
"""
import csv
from collections import Counter, defaultdict
import json
from pathlib import Path

import numpy as np
from sklearn.metrics import cohen_kappa_score, confusion_matrix

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
LEVELS = ["Elementary", "High School", "Graduate"]
C_EXCLUDED = {40: "published label shown on a talk slide before Sheet C was labelled"}


def read(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return {int(r["item"]): r for r in csv.DictReader(handle)}


def quadratic_kappa(a, b, ix):
    joint = np.bincount(3 * a[ix] + b[ix], minlength=9).reshape(3, 3)
    w = np.subtract.outer(np.arange(3), np.arange(3)) ** 2
    expected = np.outer(joint.sum(1), joint.sum(0)) / len(ix)
    denom = np.sum(expected * w)
    return 1 - np.sum(joint * w) / denom if denom else np.nan


def question_bootstrap(items, sheet, reps=2000, seed=469):
    """Resample whole questions, since several items share one question."""
    groups = defaultdict(list)
    for pos, i in enumerate(items):
        groups[sheet[i]["question"]].append(pos)
    groups = list(groups.values())
    rng = np.random.default_rng(seed)
    return groups, [np.concatenate([groups[j] for j in rng.integers(len(groups), size=len(groups))]) for _ in range(reps)]


def compare(raters, pairs, samples):
    for name, labels in raters.items():
        if not set(labels) <= set(LEVELS):
            raise ValueError(f"Unexpected label in {name}")
    enc = {k: np.array([LEVELS.index(v) for v in vals]) for k, vals in raters.items()}
    comparisons = {}
    for x, y in pairs:
        a, b = enc[x], enc[y]
        everything = np.arange(len(a))
        comparisons[f"{x}_vs_{y}"] = dict(
            n=len(a), exact_agreement=float((a == b).mean()),
            quadratic_kappa=float(quadratic_kappa(a, b, everything)),
            group_bootstrap_ci95=np.nanquantile([quadratic_kappa(a, b, s) for s in samples], [0.025, 0.975]).tolist(),
            linear_kappa=float(cohen_kappa_score(a, b, labels=[0, 1, 2], weights="linear")),
            confusion=confusion_matrix(a, b, labels=[0, 1, 2]).tolist())
    return comparisons


def unsure(sheet_rows, items):
    return sum(sheet_rows[i]["notes"].strip().lower() == "unsure" for i in items)


def main():
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--a", help="reviewed Sheet A CSV with item and level columns")
    args = ap.parse_args()
    sheet_b = read(HERE / "results/annotation/sheet_B_human.csv")
    sheet_c = read(HERE / "results/annotation/sheet_C_human.csv")
    ai = read(HERE / "results/annotation/sheet_B_AI_reference.csv")
    key = read(REPO / "annotation/key.csv")
    sheet = read(REPO / "annotation/sheet_B.csv")
    items = sorted(sheet_b)
    if items != list(range(1, 101)) or not set(ai) == set(key) == set(sheet_c) == set(sheet_b):
        raise ValueError("All sources must cover items 1 to 100")

    # Sheet B on all 100 items.
    raters = {
        "B_human": [sheet_b[i]["b_level"] for i in items],
        "B_AI_first": [ai[i]["ai_level"] for i in items],
        "released_perceived": [key[i]["perceived"] for i in items],
        "intended": [key[i]["intended"] for i in items],
    }
    pairs = [("B_human", "released_perceived"), ("B_human", "B_AI_first"), ("B_human", "intended"),
             ("B_AI_first", "released_perceived")]
    if args.a:
        sheet_a = read(args.a)
        raters["A_human"] = [sheet_a[i]["level"].strip() for i in items]
        pairs = [("A_human", "B_human")] + pairs
    groups, samples = question_bootstrap(items, sheet)
    out = dict(
        items=len(items), distinct_questions=len(groups), levels=LEVELS,
        label_counts={k: dict(Counter(v)) for k, v in raters.items()},
        b_items_marked_unsure=unsure(sheet_b, items),
        comparisons=compare(raters, pairs, samples),
        provenance=("B_human was labelled blind by a second group member. B_AI_first is the earlier AI-only reference, "
                    "not a human rater. A vs B is added only when a reviewed Sheet A export is supplied."))
    (HERE / "results/annotation/agreement_sheet_b.json").write_text(json.dumps(out, indent=2) + "\n")

    # Sheet C, with the item its annotator had seen left out; B is recomputed on the same items.
    items_c = [i for i in items if i not in C_EXCLUDED]
    raters_c = {
        "C_human": [sheet_c[i]["c_level"] for i in items_c],
        "B_human": [sheet_b[i]["b_level"] for i in items_c],
        "released_perceived": [key[i]["perceived"] for i in items_c],
        "intended": [key[i]["intended"] for i in items_c],
        "B_AI_first": [ai[i]["ai_level"] for i in items_c],
    }
    pairs_c = [("C_human", "B_human"), ("C_human", "released_perceived"), ("B_human", "released_perceived"),
               ("C_human", "intended"), ("C_human", "B_AI_first")]
    groups_c, samples_c = question_bootstrap(items_c, sheet)
    rank = {level: k for k, level in enumerate(LEVELS)}
    b_departs = [i for i in items_c if sheet_b[i]["b_level"] != key[i]["perceived"]]
    shared = [i for i in b_departs if sheet_c[i]["c_level"] == sheet_b[i]["b_level"]]
    out_c = dict(
        items=len(items_c), distinct_questions=len(groups_c), levels=LEVELS,
        excluded_items={str(k): v for k, v in C_EXCLUDED.items()},
        label_counts={k: dict(Counter(v)) for k, v in raters_c.items()},
        c_items_marked_unsure=unsure(sheet_c, items_c),
        b_items_marked_unsure=unsure(sheet_b, items_c),
        comparisons=compare(raters_c, pairs_c, samples_c),
        b_departures_from_released=dict(
            items=len(b_departs), same_label_in_c=len(shared),
            same_label_in_c_and_lower=sum(rank[sheet_b[i]["b_level"]] < rank[key[i]["perceived"]] for i in shared)),
        provenance=("C_human was labelled blind by a third group member from the blank template and the guideline. "
                    "C_human_vs_B_human is the human-human agreement. B_AI_first is the AI-only reference, "
                    "not a human rater."))
    (HERE / "results/annotation/agreement_sheet_c.json").write_text(json.dumps(out_c, indent=2) + "\n")
    print(json.dumps({"sheet_b": out["comparisons"], "sheet_c": out_c["comparisons"]}, indent=2))


if __name__ == "__main__":
    main()
