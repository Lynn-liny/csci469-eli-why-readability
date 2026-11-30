"""Analyze the frozen SmolLM2 holdout predictions without further inference."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import re

import numpy as np
from scipy.stats import spearmanr

from judge import LABELS, row_id


FIELDS = {"perceived": "Perceived Educational Background", "intended": "Intended Educational Background"}
LEVELS = list(LABELS.values())
LEVEL_ID = {name: i for i, name in enumerate(LEVELS)}


def word_count(row):
    return len(re.findall(r"\b[\w]+(?:['’-][\w]+)*\b", row["Explanation"]))


def fit_word_thresholds(train, field):
    """Reproduce the team's train-only raw accuracy threshold search."""
    by_length = defaultdict(Counter)
    for row in train:
        by_length[word_count(row)][row[field]] += 1
    lengths = sorted(by_length)
    counts = np.array([[by_length[k][l] for l in LEVELS] for k in lengths])
    prefix = np.vstack([np.zeros(3, dtype=int), counts.cumsum(axis=0)])
    best_correct, best_pair = -1, None
    for i, lo in enumerate(lengths[:-2], 1):
        for j in range(i + 1, len(lengths)):
            correct = prefix[i, 0] + prefix[j, 1] - prefix[i, 1] + prefix[-1, 2] - prefix[j, 2]
            if correct > best_correct:
                best_correct, best_pair = correct, (lo, lengths[j - 1])
    if best_pair is None:
        raise ValueError("Need at least three distinct word counts")
    return best_pair


def metrics(gold, pred):
    table = np.bincount(3 * gold + pred, minlength=9).reshape(3, 3)
    d = np.diag(table)
    support = table.sum(axis=1)
    pred_count = table.sum(axis=0)
    denom = support + pred_count
    per_f1 = np.divide(2 * d, denom, out=np.zeros(3), where=denom != 0)
    acc = d.sum() / table.sum()
    f1 = per_f1.mean()
    mae = np.mean(np.abs(gold - pred))
    return np.array([acc, f1, mae])


def rel_summary(gold, pred):
    table = np.bincount(3 * gold + pred, minlength=9).reshape(3, 3)
    return {
        "per_class": {
            level: {
                "support": int(table[i, :].sum()),
                "predicted": int(table[:, i].sum()),
                "precision": float(table[i, i] / table[:, i].sum()) if table[:, i].sum() else None,
                "recall": float(table[i, i] / table[i, :].sum()) if table[i, :].sum() else None,
            } for i, level in enumerate(LEVELS)
        },
        "elementary_false_discovery_fraction": float(table[1:, 0].sum() / table[:, 0].sum())
                                                if table[:, 0].sum() else None,
        "adjacent_errors": int(np.sum(np.abs(gold - pred) == 1)),
        "distant_errors": int(np.sum(np.abs(gold - pred) == 2)),
    }


def ci(values):
    return np.percentile(values, [2.5, 97.5], axis=0).T.tolist()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--predictions", required=True, type=Path)
    p.add_argument("--perceived", required=True, type=Path)
    p.add_argument("--splits", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--bootstrap", type=int, default=2000)
    args = p.parse_args()
    if args.bootstrap < 1:
        p.error("--bootstrap must be positive")
    splits = {k: set(v) for k, v in json.loads(args.splits.read_text()).items()}
    rows = [json.loads(x) for x in args.perceived.read_text().splitlines() if x.strip()]
    train = [r for r in rows if r["Question"] in splits["train"]]
    test = [r for r in rows if r["Question"] in splits["test"]]
    test_keys = [row_id(r["Question"], r["Explanation"]) for r in test]
    with args.predictions.open(newline="") as file:
        records = list(csv.DictReader(file))
    by_id = {r["row_id"]: r for r in records}
    if len(records) != len(test_keys) or len(set(test_keys)) != len(test_keys) or set(by_id) != set(test_keys):
        raise ValueError("Predictions are incomplete, duplicate, or not for this split.")
    pred = np.array([LEVEL_ID[by_id[key]["prediction"]] for key in test_keys])
    score = np.array([float(by_id[key]["expected_ordinal_score"]) for key in test_keys])
    length = np.array([word_count(row) for row in test])
    group = defaultdict(list)
    for i, row in enumerate(test):
        group[row["Question"]].append(i)
    group_idx = np.array(list(group.values()))
    rng = np.random.default_rng(469)
    draws = rng.integers(0, len(group_idx), size=(args.bootstrap, len(group_idx)))
    metrics_keys = ("accuracy", "macro_f1", "ordinal_mae")
    out = {"n": len(test), "n_questions": len(group_idx), "draws": args.bootstrap, "seed": 469,
           "statistics_order": list(metrics_keys)}
    for target, field in FIELDS.items():
        gold = np.array([LEVEL_ID[row[field]] for row in test])
        lo, hi = fit_word_thresholds(train, field)
        length_pred = (length > lo).astype(int) + (length > hi).astype(int)
        rho = float(spearmanr(gold, score).statistic)
        rgl = float(spearmanr(gold, length).statistic)
        rsl = float(spearmanr(score, length).statistic)
        partial_rho = (rho - rgl * rsl) / ((1 - rgl ** 2) * (1 - rsl ** 2)) ** .5
        judge, delta, sp = [], [], []
        for draw in draws:
            idx = group_idx[draw].ravel()
            a = metrics(gold[idx], pred[idx])
            b = metrics(gold[idx], length_pred[idx])
            judge.append(a)
            delta.append(a - b)
            sp.append(spearmanr(gold[idx], score[idx]).statistic)
        measure_metric = metrics(gold, pred)
        length_metric = metrics(gold, length_pred)
        out[target] = {
            **rel_summary(gold, pred), **dict(zip(metrics_keys, measure_metric.tolist())),
            "judge_95_ci": dict(zip(metrics_keys, ci(judge))),
            "spearman": rho,
            "spearman_95_ci": ci(sp),
            "length_controlled_spearman": partial_rho,
            "word_count_cutoffs": [lo, hi],
            "word_count": dict(zip(metrics_keys, length_metric.tolist())),
            "delta_vs_word_count": dict(zip(metrics_keys, (measure_metric - length_metric).tolist())),
            "delta_vs_word_count_95_ci": dict(zip(metrics_keys, ci(delta))),
        }
    input_intended = np.array([LEVEL_ID[r[FIELDS["intended"]]] for r in test])
    ordered = []
    for idx in group_idx:
        ord_idx = idx[np.argsort(input_intended[idx])]
        ordered.append(bool(np.all(np.diff(score[ord_idx]) > 0)))
    out["intended_strict_triplet_order_fraction"] = float(np.mean(ordered))
    out["intended_strict_triplet_order_count"] = sum(ordered)
    args.out.write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
