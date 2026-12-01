#!/usr/bin/env python3
"""Agreement of the human Sheet B labels with the released labels and the AI reference.

Sheet B was labelled blind by a second group member (Tony Dong) from the blank
template and the guideline only. Sheet A labels are not in the repository, so
human-human (A vs B) agreement is reported only once a reviewed A export is
supplied:

    python annotation_sheet_b.py [--a path/to/sheet_A.csv]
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


def read(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return {int(r["item"]): r for r in csv.DictReader(handle)}


def quadratic_kappa(a, b, ix):
    joint = np.bincount(3 * a[ix] + b[ix], minlength=9).reshape(3, 3)
    w = np.subtract.outer(np.arange(3), np.arange(3)) ** 2
    expected = np.outer(joint.sum(1), joint.sum(0)) / len(ix)
    denom = np.sum(expected * w)
    return 1 - np.sum(joint * w) / denom if denom else np.nan


def main():
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--a", help="reviewed Sheet A CSV with item and level columns")
    args = ap.parse_args()
    sheet_b = read(HERE / "results/annotation/sheet_B_human.csv")
    ai = read(HERE / "results/annotation/sheet_B_AI_reference.csv")
    key = read(REPO / "annotation/key.csv")
    sheet = read(REPO / "annotation/sheet_B.csv")
    items = sorted(sheet_b)
    if items != list(range(1, 101)) or set(ai) != set(sheet_b) or set(key) != set(sheet_b):
        raise ValueError("All sources must cover items 1 to 100")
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
    for name, labels in raters.items():
        if not set(labels) <= set(LEVELS):
            raise ValueError(f"Unexpected label in {name}")
    groups = defaultdict(list)
    for pos, i in enumerate(items):
        groups[sheet[i]["question"]].append(pos)
    groups = list(groups.values())
    rng = np.random.default_rng(469)
    samples = [np.concatenate([groups[j] for j in rng.integers(len(groups), size=len(groups))]) for _ in range(2000)]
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
    out = dict(
        items=len(items), distinct_questions=len(groups), levels=LEVELS,
        label_counts={k: dict(Counter(v)) for k, v in raters.items()},
        b_items_marked_unsure=sum(sheet_b[i]["notes"].strip().lower() == "unsure" for i in items),
        comparisons=comparisons,
        provenance=("B_human was labelled blind by a second group member. B_AI_first is the earlier AI-only reference, "
                    "not a human rater. A vs B is added only when a reviewed Sheet A export is supplied."))
    (HERE / "results/annotation/agreement_sheet_b.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
