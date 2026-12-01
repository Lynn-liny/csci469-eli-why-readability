"""M4 learned measures, trained on train and selected on dev.

m4_logreg      multinomial logistic regression over the M1-M3 scores
               (standardized on train). The regularization strength C is
               chosen from C_GRID by log-loss on dev, then the model is
               refit on train. It gives a level directly (most probable
               class) and an expected level as its score.
m4_logreg_len  the same with log word count added, to see how much of the
               learned measure is length.
unigram_lm     a smoothed unigram language model per level, in the spirit
               of Collins-Thompson and Callan (2004). Score = mean per-token
               log-likelihood ratio between the hardest and the easiest
               level's model, so the score does not grow with length.
               Treated like any other score: cutoffs are fit on train,
               using cross-fitted train scores.

Each learned measure is trained separately for each corpus and label target
(P perceived, P intended, G intended, OSE level): it sees only that train
split and those labels.
"""

import math
import random
from collections import Counter

import numpy as np

from m1_flesch_kincaid import WORDS

SEED = 469
FOLDS = 5
C_GRID = (0.01, 0.03, 0.1, 0.3, 1.0, 3.0, 10.0)
LM_MU = 1000.0


# ---- logistic regression ---------------------------------------------------

def _matrix(rows, features, names):
    return np.array([[features[r["id"]][n] for n in names] for r in rows], dtype=float)


def fit_logreg(train, dev, target, features, names):
    """Fit on train, pick C on dev. Returns predict(rows) -> (probs, info)."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import log_loss
    from sklearn.preprocessing import StandardScaler

    x_train = _matrix(train, features, names)
    y_train = np.array([r[target] for r in train])
    scaler = StandardScaler().fit(x_train)
    x_train = scaler.transform(x_train)
    x_dev = scaler.transform(_matrix(dev, features, names))
    y_dev = np.array([r[target] for r in dev])
    losses = {}
    for c in C_GRID:
        model = LogisticRegression(C=c, max_iter=5000).fit(x_train, y_train)
        losses[c] = log_loss(y_dev, model.predict_proba(x_dev), labels=[0, 1, 2])
    best = min(C_GRID, key=lambda c: (losses[c], c))
    model = LogisticRegression(C=best, max_iter=5000).fit(x_train, y_train)

    def predict(rows):
        return model.predict_proba(scaler.transform(_matrix(rows, features, names)))

    # Out-of-fold probabilities for the train rows (same C), so that anything
    # later fit on train scores (cutoffs) never sees in-sample predictions.
    groups = sorted({r["group"] for r in train})
    random.Random(SEED).shuffle(groups)
    fold_of = {g: i % FOLDS for i, g in enumerate(groups)}
    folds = np.array([fold_of[r["group"]] for r in train])
    oof = np.zeros((len(train), 3))
    for fold in range(FOLDS):
        held = folds == fold
        fold_model = LogisticRegression(C=best, max_iter=5000).fit(x_train[~held], y_train[~held])
        oof[held] = fold_model.predict_proba(x_train[held])
    info = {"C": best, "dev_log_loss": losses,
            "coefficients": {n: model.coef_[:, i].tolist() for i, n in enumerate(names)}}
    return predict, {r["id"]: p for r, p in zip(train, oof)}, info


# ---- unigram language model ---------------------------------------------------

def _tokens(text):
    return [w.lower().replace("’", "'") for w in WORDS.findall(text)]


class UnigramLM:
    """Dirichlet-smoothed unigram models for the easiest and hardest level."""

    def __init__(self, rows, target, low=0, high=2, mu=LM_MU):
        counts = {low: Counter(), high: Counter()}
        pooled = Counter()
        for r in rows:
            tokens = _tokens(r["text"])
            pooled.update(tokens)
            if r[target] in counts:
                counts[r[target]].update(tokens)
        vocab = len(pooled) + 1
        total = sum(pooled.values())
        self.background = lambda w: (pooled[w] + 1) / (total + vocab)
        self.counts, self.totals = counts, {k: sum(c.values()) for k, c in counts.items()}
        self.low, self.high, self.mu = low, high, mu

    def _logp(self, level, word):
        return math.log((self.counts[level][word] + self.mu * self.background(word))
                        / (self.totals[level] + self.mu))

    def score(self, text):
        tokens = _tokens(text)
        return sum(self._logp(self.high, w) - self._logp(self.low, w) for w in tokens) / len(tokens)


def unigram_scores(train, others, target):
    """Cross-fitted scores for train rows, full-train model for the others."""
    groups = sorted({r["group"] for r in train})
    random.Random(SEED).shuffle(groups)
    fold_of = {g: i % FOLDS for i, g in enumerate(groups)}
    scores = {}
    for fold in range(FOLDS):
        model = UnigramLM([r for r in train if fold_of[r["group"]] != fold], target)
        for r in train:
            if fold_of[r["group"]] == fold:
                scores[r["id"]] = model.score(r["text"])
    model = UnigramLM(train, target)
    for r in others:
        scores[r["id"]] = model.score(r["text"])
    return scores


def main():
    import run_all

    run_all.quick_report(["m4_logreg", "m4_logreg_len", "unigram_lm"])


if __name__ == "__main__":
    main()
