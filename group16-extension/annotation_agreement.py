#!/usr/bin/env python3
"""Evaluate the 100-item annotation pilot without treating AI as a human rater."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import unicodedata

import numpy as np
from sklearn.metrics import accuracy_score, cohen_kappa_score, confusion_matrix

LEVELS = ["Elementary", "High School", "Graduate"]


def load(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def norm(value):
    return " ".join(unicodedata.normalize("NFC", value).split())


def unique(rows, field):
    named = {r[field]: r for r in rows}
    if len(named) != len(rows):
        raise ValueError(f"Duplicate {field}")
    return named


def compute(raters, qs):
    rng = np.random.default_rng(469)
    groups = defaultdict(list)
    for i, q in enumerate(qs):
        groups[q].append(i)
    groups = list(groups.values())
    samples = [np.concatenate([groups[i] for i in rng.integers(len(groups), size=len(groups))]) for _ in range(2000)]
    scores = {}
    for x, y in [("A", "B_AI"), ("A", "released"), ("B_AI", "released")]:
        a, b = (np.array([LEVELS.index(v) for v in raters[r]]) for r in (x, y))
        # Quadratic weights are proportional to squared ordinal distance.
        def kap(ix):
            ai, bi = a[ix], b[ix]
            joint = np.bincount(3 * ai + bi, minlength=9).reshape(3, 3)
            w = np.subtract.outer(np.arange(3), np.arange(3)) ** 2
            expected = np.outer(joint.sum(1), joint.sum(0)) / len(ix)
            denom = np.sum(expected * w)
            return 1 - np.sum(joint * w) / denom if denom else np.nan
        ci = np.nanquantile([kap(s) for s in samples], [0.025, 0.975])
        scores[f"{x}_vs_{y}"] = dict(
            n=len(a), exact_agreement=float(accuracy_score(a, b)),
            quadratic_kappa=float(kap(np.arange(len(a)))), group_bootstrap_ci95=ci.tolist(),
            linear_kappa=float(cohen_kappa_score(a, b, labels=[0, 1, 2], weights="linear")),
            confusion=confusion_matrix(a, b, labels=[0, 1, 2]).tolist(),
        )
    return scores


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--a", required=True, help="A JSONL with item, question, text, a_level")
    p.add_argument("--b", required=True, nargs="+", help="One or more B JSONLs with item, ai_level, ai_rationale")
    p.add_argument("--released", required=True, help="Official perceived-label companion raw JSONL")
    p.add_argument("--splits", required=True, help="Original split map of literal question text")
    p.add_argument("--output", required=True, type=Path)
    args = p.parse_args()
    a, b = unique(load(args.a), "item"), unique(sum((load(f) for f in args.b), []), "item")
    if set(a) != set(b) or set(a) != set(range(1, 101)):
        raise ValueError("A and B must cover precisely items 1 to 100")
    q_split = {norm(q): s for s, qs in json.loads(Path(args.splits).read_text()).items() for q in qs}
    official = {}
    for row in load(args.released):
        k = norm(row["Question"]), norm(row["Explanation"])
        if k in official:
            raise ValueError(f"Ambiguous released text for {k[0]}")
        official[k] = row["Perceived Educational Background"]
    raters = {r: [] for r in ["A", "B_AI", "released"]}
    questions, splits = [], []
    for i in sorted(a):
        q, t = (norm(a[i][k]) for k in ("question", "text"))
        qs = q_split[q]
        if qs not in ("train", "dev"):
            raise ValueError(f"Item {i} is not train/dev")
        questions.append(q)
        splits.append(qs)
        for r, label in zip(raters, (a[i]["a_level"], b[i]["ai_level"], official[q, t])):
            if label not in LEVELS:
                raise ValueError(f"Bad label {label!r} for {r}, item {i}")
            raters[r].append(label)
    out = dict(items=len(a), distinct_questions=len(set(questions)), split_items=dict(Counter(splits)),
               levels=LEVELS, label_counts={k: dict(Counter(v)) for k, v in raters.items()},
               comparisons=compute(raters, questions),
               provenance="A is participant-reviewed, B is AI-only, released is published human majority. A vs B is not inter-human agreement.")
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "agreement.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
    (args.output / "b_ai_annotations.jsonl").write_text("".join(json.dumps(b[i], ensure_ascii=False) + "\n" for i in sorted(b)))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
