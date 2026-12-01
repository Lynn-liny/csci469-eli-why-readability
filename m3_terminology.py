"""M3 terminology measure: term density and defined-term ratio.

Run: python m3_terminology.py   (needs the M2 requirements)

Term inventory. Candidates are noun and adjective unigrams plus noun-chunk
n-grams (2-3 words, determiners removed) from the M2 chunker. A candidate
must contain at least one word of three or more letters that is not on the
Dale-Chall list of words familiar to 4th graders, so everyday words that
happen to be commoner in Graduate texts ("such", "due", "high", "use") are
not terms. (Filter added after inspecting the first G-train inventory.) Termhood is a
log-likelihood ratio (Dunning's G2) on document frequency, contrasting the
explanations written for Graduate readers (foreground) with those written for
Elementary readers (background). Because every question has one explanation
per intended level, topic words appear on both sides and cancel; what remains
is vocabulary that the generators reserve for expert readers. A candidate is
a term when G2 >= 10.83 (p < 0.001), it is more frequent in the foreground,
and it occurs in at least MIN_DOCS foreground texts.

Which texts build the inventory: the train split of the corpus being scored
(P-train for the perceived set, G-train for the generator sample, OSE-train
for OneStopEnglish; Advanced vs Elementary there). The human-calibrated
generator ranking applies the P-train inventory to G texts, so that its
cutoffs (fit on P-train) and the G scores are on the same scale. A dev
comparison of the two ELI-Why inventories is in the paper: the large
G-train inventory (849 terms, much general academic vocabulary) tracks the
intended level as well as the small P-train one (41 terms) but tracks the
perceived level clearly worse.

Leakage control. The inventory is built from train only. Train scores, which
are used to fit cutoffs, are cross-fitted: each train text is scored with an
inventory built from the other folds of train questions, so a text never
helps choose its own terms. Dev and test use the full-train inventory.

Scores per explanation:
  term_density             share of tokens inside an inventory term
  rare_term_density        inventory terms plus any noun or adjective rarer
                           than Zipf 3.0, so domain words unseen in train
                           (e.g. a dev-only topic) still count
  defined_term_ratio       share of distinct terms that the text defines at
                           least once, via patterns such as "X is a ...",
                           "X, which means ...", "X (...)", "called X"
                           (higher = easier). Revised after the first dev
                           pass: smoothed as (defined + 1) / (terms + 2), so
                           a text without terms scores 0.5 instead of 1.0
                           and one undefined term no longer means 0.0.
  undefined_term_density   rare_term_density counting only undefined terms
"""

import json
import math
import random
import re
from collections import Counter
from functools import lru_cache

from m1_dale_chall import easy_words
from m2_features import _zipf, noun_chunks, tagged

SEED = 469
G2_CUTOFF = 10.83
MIN_DOCS = 3
RARE_TERM_ZIPF = 3.0
FOLDS = 5

AFTER_TERM = re.compile(
    r"^(?:"
    r"\s+(?:is|are|was|were)\s+(?:a|an|the|when|how|what|basically|just|like|called|kind|type|where)\b"
    r"|\s+(?:refers?\s+to|means?|describes?|stands\s+for)\b"
    r"|\s*,?\s+(?:which|that|who)\s+(?:is|are|means?|refers?)\b"
    r"|\s*\("
    r"|\s*,\s+(?:or|also\s+called|also\s+known\s+as|meaning|i\.e\.|a|an|the)\b"
    r"|\s*[:—–]|\s+-\s"
    r")",
    re.IGNORECASE,
)
BEFORE_TERM = re.compile(
    r"\b(?:called|known\s+as|termed|named|term|word|concept\s+of)\s+(?:an?\s+|the\s+)?[\"'“‘]?$",
    re.IGNORECASE,
)


def _norm(word):
    return word.lower().replace("’", "'")


@lru_cache(maxsize=None)
def candidates(text):
    """Distinct candidate terms (tuples of lowercased words) in one text."""
    familiar = easy_words()
    is_term_word = lambda w: w.isalpha() and len(w) >= 3 and w not in familiar
    found = set()
    for sent in tagged(text):
        for word, tag in sent:
            if tag.startswith(("NN", "JJ")) and is_term_word(_norm(word)):
                found.add((_norm(word),))
    for chunk in noun_chunks(text):
        words = tuple(_norm(w) for w, t in chunk if t != "DT")
        for n in (2, 3):
            for i in range(len(words) - n + 1):
                gram = words[i:i + n]
                if any(map(is_term_word, gram)):
                    found.add(gram)
    return frozenset(found)


def g2(a, b, n_fg, n_bg):
    """Dunning log-likelihood for a term in a of n_fg and b of n_bg documents."""
    cells = ((a, n_fg - a), (b, n_bg - b))
    total = n_fg + n_bg
    present = a + b
    score = 0.0
    for (k_in, k_out), n in zip(cells, (n_fg, n_bg)):
        for observed, column in ((k_in, present), (k_out, total - present)):
            expected = n * column / total
            if observed:
                score += observed * math.log(observed / expected)
    return 2 * score


def build_inventory(rows):
    """Terms whose document frequency is significantly higher at level 2 than level 0."""
    fg = [r for r in rows if r["intended"] == 2]
    bg = [r for r in rows if r["intended"] == 0]
    df_fg = Counter(t for r in fg for t in candidates(r["text"]))
    df_bg = Counter(t for r in bg for t in candidates(r["text"]))
    inventory = {}
    for term, a in df_fg.items():
        b = df_bg[term]
        if a < MIN_DOCS or a / len(fg) <= b / len(bg):
            continue
        score = g2(a, b, len(fg), len(bg))
        if score >= G2_CUTOFF:
            inventory[term] = score
    return inventory


def _term_spans(words, tags, inventory, include_rare):
    """Greedy longest-match spans (start, end) of terms in a token list."""
    spans, i = [], 0
    while i < len(words):
        for n in (3, 2, 1):
            gram = tuple(words[i:i + n])
            if len(gram) == n and gram in inventory:
                spans.append((i, i + n))
                i += n
                break
        else:
            if (include_rare and tags[i].startswith(("NN", "JJ")) and words[i].isalpha()
                    and _zipf(words[i]) < RARE_TERM_ZIPF):
                spans.append((i, i + 1))
            i += 1
    return spans


def _is_defined(sentence_text, term):
    """True if this sentence defines the term with one of the patterns."""
    pattern = r"\b" + r"[\s-]+".join(map(re.escape, term)) + r"\b"
    for match in re.finditer(pattern, sentence_text, re.IGNORECASE):
        if AFTER_TERM.match(sentence_text[match.end():]) or BEFORE_TERM.search(
            sentence_text[:match.start()]
        ):
            return True
    return False


def score_text(text, inventory):
    from m1_flesch_kincaid import SENTENCE_END

    raw_sentences = [s for s in SENTENCE_END.split(text) if s.strip()]
    sentences = tagged(text)
    total = sum(len(s) for s in sentences)
    inv_tokens = rare_tokens = 0
    terms = {}
    for sent in sentences:
        words = [_norm(w) for w, _ in sent]
        tags = [t for _, t in sent]
        for start, end in _term_spans(words, tags, inventory, include_rare=False):
            inv_tokens += end - start
        for start, end in _term_spans(words, tags, inventory, include_rare=True):
            rare_tokens += end - start
            term = tuple(words[start:end])
            terms[term] = terms.get(term, 0) + end - start
    defined = {t for t in terms if any(_is_defined(s, t) for s in raw_sentences)}
    undefined_tokens = sum(n for t, n in terms.items() if t not in defined)
    return {
        "term_density": inv_tokens / total,
        "rare_term_density": rare_tokens / total,
        "defined_term_ratio": (len(defined) + 1) / (len(terms) + 2),
        "undefined_term_density": undefined_tokens / total,
        "n_terms": len(terms),
        "n_defined": len(defined),
    }


# name -> higher_means_easier
SCORES = {
    "term_density": False,
    "rare_term_density": False,
    "defined_term_ratio": True,
    "undefined_term_density": False,
}


def score_splits(train, others):
    """Cross-fitted train scores and full-inventory scores for other rows.

    Returns {row id: score dict} and the full-train inventory.
    """
    groups = sorted({r["group"] for r in train})
    random.Random(SEED).shuffle(groups)
    fold_of = {g: i % FOLDS for i, g in enumerate(groups)}
    scores = {}
    for fold in range(FOLDS):
        inventory = build_inventory([r for r in train if fold_of[r["group"]] != fold])
        for r in train:
            if fold_of[r["group"]] == fold:
                scores[r["id"]] = score_text(r["text"], inventory)
    full = build_inventory(train)
    for r in others:
        scores[r["id"]] = score_text(r["text"], full)
    return scores, full


def main():
    import run_all

    run_all.quick_report(list(SCORES))


if __name__ == "__main__":
    main()
