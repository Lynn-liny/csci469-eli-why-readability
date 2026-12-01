"""Shared evaluation: cutoffs, metrics, ordering, bootstrap and rank agreement.

Every measure is reduced to one number per text, oriented so that larger
means harder ("score"). A measure turns into a level predictor with two
cutoffs fit on the training split only (the pair that maximizes training
accuracy, as in M0/M1). Classifier-type measures (M4, LLM judge) give a
level directly and also an expected level as their score.

Metrics on an evaluation split:
  accuracy, macro-F1, per-level F1, mean absolute ordinal error (MAE),
  confusion matrix (rows gold, columns predicted), Spearman rho between
  score and gold level, and rho with word count partialled out
  ("what the measure tells us beyond length").
Uncertainty: percentile bootstrap over the split unit (questions or
articles), so all versions of a question move together.
"""

import numpy as np
from scipy.stats import kendalltau, rankdata

LEVELS = ("Elementary", "High School", "Graduate")


# ---- cutoffs and predictions ------------------------------------------------

def fit_cutoffs(scores, gold):
    """Two cutoffs (low, high) maximizing training accuracy.

    A text is Elementary if score <= low, Graduate if score > high, else
    High School. Candidate cutoffs are the distinct training scores; ties
    are broken by the first (lowest) best pair, as in the original M1 code.
    """
    scores = np.asarray(scores, dtype=float)
    gold = np.asarray(gold, dtype=int)
    values = np.unique(scores)
    if len(values) < 3:
        raise ValueError("Need at least three distinct training scores.")
    # counts[i, k]: number of texts of level k with score == values[i]
    index = np.searchsorted(values, scores)
    counts = np.zeros((len(values), 3))
    np.add.at(counts, (index, gold), 1)
    prefix = np.vstack([np.zeros(3), np.cumsum(counts, axis=0)])  # prefix[i] = rows < i
    total = prefix[-1]
    best, best_pair = -1, None
    # low = values[a-1] (a in 1..n-2), high = values[b-1] (b in a+1..n-1)
    n = len(values)
    for a in range(1, n - 1):
        elementary = prefix[a][0]
        b = np.arange(a + 1, n)
        correct = elementary + (prefix[b, 1] - prefix[a][1]) + (total[2] - prefix[b, 2])
        j = int(np.argmax(correct))
        if correct[j] > best:
            best, best_pair = correct[j], (values[a - 1], values[b[j] - 1])
    return best_pair


def fit_quantile_cutoffs(scores, gold):
    """Cutoffs that give the same level proportions as the training labels.

    Used where a measure estimates how often texts reach their level
    (generator ranking, over/under-estimation): accuracy-maximizing cutoffs
    almost never predict the rarest level, which would turn every estimate
    into a statement about base rates instead of about the texts.
    """
    scores = np.asarray(scores, dtype=float)
    share = np.bincount(np.asarray(gold, dtype=int), minlength=3) / len(gold)
    return (float(np.quantile(scores, share[0])), float(np.quantile(scores, share[0] + share[1])))


def predict(scores, cutoffs):
    low, high = cutoffs
    scores = np.asarray(scores, dtype=float)
    return (scores > low).astype(int) + (scores > high).astype(int)


# ---- metrics ------------------------------------------------------------------

def spearman(x, y):
    x, y = rankdata(x), rankdata(y)
    x, y = x - x.mean(), y - y.mean()
    denom = np.sqrt((x * x).sum() * (y * y).sum())
    return float((x * y).sum() / denom) if denom else 0.0


def partial_spearman(x, y, z):
    rxy, rxz, ryz = spearman(x, y), spearman(x, z), spearman(y, z)
    denom = np.sqrt((1 - rxz ** 2) * (1 - ryz ** 2))
    return float((rxy - rxz * ryz) / denom) if denom else 0.0


def confusion(gold, pred):
    matrix = np.zeros((3, 3), dtype=int)
    np.add.at(matrix, (np.asarray(gold, int), np.asarray(pred, int)), 1)
    return matrix


def classification(gold, pred):
    gold, pred = np.asarray(gold, int), np.asarray(pred, int)
    matrix = confusion(gold, pred)
    f1 = []
    for k in range(3):
        denom = matrix[k].sum() + matrix[:, k].sum()
        f1.append(2 * matrix[k, k] / denom if denom else 0.0)
    return {
        "n": int(len(gold)),
        "accuracy": float((gold == pred).mean()),
        "macro_f1": float(np.mean(f1)),
        "per_level_f1": dict(zip(LEVELS, map(float, f1))),
        "mae": float(np.abs(gold - pred).mean()),
        "confusion": matrix.tolist(),
        "predicted_share": dict(zip(LEVELS, (np.bincount(pred, minlength=3) / len(pred)).tolist())),
    }


def full_metrics(gold, pred, score, length):
    result = classification(gold, pred)
    result["rho"] = spearman(score, gold)
    result["rho_given_length"] = partial_spearman(score, gold, length)
    return result


# ---- within-group ordering ----------------------------------------------------------

def ordering(groups, gold, score):
    """Pairwise ordering inside each group (one question x generator).

    For every pair of texts in a group with different gold levels, 1 if the
    harder one has the larger score, 0.5 on a tie, 0 otherwise. Returns the
    mean for adjacent and distant level pairs and the share of groups with
    three texts in the fully correct order (chance 0.5, 0.5 and 1/6).
    """
    by_group = {}
    for g, y, s in zip(groups, gold, score):
        by_group.setdefault(g, []).append((y, s))
    adjacent, distant, full = [], [], []
    for items in by_group.values():
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                (yi, si), (yj, sj) = items[i], items[j]
                if yi == yj:
                    continue
                (lo, slo), (hi, shi) = sorted([(yi, si), (yj, sj)])
                value = 1.0 if slo < shi else 0.5 if slo == shi else 0.0
                (adjacent if hi - lo == 1 else distant).append(value)
        levels = sorted(y for y, _ in items)
        if levels == [0, 1, 2]:
            s = {y: v for y, v in items}
            full.append(float(s[0] < s[1] < s[2]))
    mean = lambda v: float(np.mean(v)) if v else float("nan")
    return {"adjacent": mean(adjacent), "distant": mean(distant), "fully_ordered": mean(full),
            "n_adjacent": len(adjacent), "n_distant": len(distant), "n_groups": len(full)}


# ---- bootstrap -------------------------------------------------------------------------

def bootstrap_draws(groups, resamples=1000, seed=469):
    """Index arrays of bootstrap resamples over the distinct groups."""
    groups = np.asarray(groups)
    unique, inverse = np.unique(groups, return_inverse=True)
    members = [np.flatnonzero(inverse == g) for g in range(len(unique))]
    rng = np.random.default_rng(seed)
    for _ in range(resamples):
        chosen = rng.integers(0, len(unique), len(unique))
        yield np.concatenate([members[g] for g in chosen])


def interval(values, alpha=0.05):
    values = np.asarray(values, dtype=float)
    return [float(np.quantile(values, alpha / 2)), float(np.quantile(values, 1 - alpha / 2))]


# ---- generator rankings ------------------------------------------------------------------

def kendall(a, b):
    """Kendall tau-b between two score vectors over the same items."""
    tau, _ = kendalltau(a, b)
    return float(tau)


def ranks_desc(values):
    """1 = best (largest value); ties share the mean rank."""
    return list(rankdata(-np.asarray(values, dtype=float)))
