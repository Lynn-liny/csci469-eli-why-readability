"""Dev-set error analysis: the 50 worst texts per measure, pre-tagged.

Run: python error_analysis.py   (after run_all.py has written outputs/scores/)
Writes, for the human-perceived level on P dev and the intended level on G dev:
  outputs/error_analysis/<target>.csv   one row per measure x text, with
                                        heuristic tags and an empty
                                        manual_category column
  outputs/error_analysis/summary.md     tag counts per measure, plus the
                                        manual categories if
                                        outputs/error_analysis/manual.csv exists
Dev only; test is never read.

Ranking: largest ordinal gap between predicted and gold level first, then how
far the score went past the cutoff it crossed (most confident mistakes
first). For classifiers, the distance of the expected level from the gold
level breaks ties.

Manual categories (outputs/error_analysis/manual.csv) were assigned by reading
each text and, for P, the annotator justifications released with the
perceived labels. They were assigned by an AI assistant (Claude) working on
the project, not by the human annotators, and should be spot-checked:
  undefined_terms       technical terms or named theories used without explanation
  familiar_vocab        words a measure counts as hard (rare, long, off the
                        easy-word list) that readers know or the text explains
  abstract_register     formal or academic wording without technical terms
  short_sent_technical  technical content in short, simple sentences
  long_sent_common      long sentences of everyday words
  long_text_plain       a long text in plain words
  list_formatting       numbered or bulleted structure, bold headings
  analogy               an analogy or everyday comparison carries the explanation
  depth_topic           the justification points to depth of detail or to the
                        difficulty of the question's topic, not the wording
  questionable_label    the gold label is hard to reconcile with the level
                        definitions (e.g. decided by a single word)
  other
For G (intended level), measure_verdict says whether the measure's level is
plausible on reading, i.e. whether the "error" is a generator that missed its
target rather than a measure that misjudged the text.

Heuristic tags (thresholds are medians or the 75th percentile on P train):
  short_sent_technical  sentence length below median, rare-term density above
  long_sent_common      sentence length above median, rare-word share below
  list_formatting       bullets, numbered items, headings or bold in the raw text
  analogy               "imagine", "think of", "like a", "similar to", ...
  undefined_terms       undefined-term density at or above the 75th percentile
  other                 none of the above
"""

import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

import evaluation as ev
import measures
from measures import MEASURES
from run_all import predictions

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs" / "error_analysis"
TOP = 50
CATEGORIES = ("short_sent_technical", "long_sent_common", "list_formatting", "analogy",
              "undefined_terms", "other")
LIST = re.compile(r"(?m)^\s*(?:[-*•]|\d+[.)]|#+)\s|\*\*")
ANALOGY = re.compile(
    r"\b(?:imagine|think of|like an?|similar to|just like|as if|picture (?:a|an|this)|"
    r"compare[ds]? (?:it )?to|kind of like)\b", re.IGNORECASE)


def tagger(reference, table):
    # M3 columns from the P-train inventory exist for P and G texts alike.
    value = lambda r, n: table[r["id"]][measures.column(n, "perceived")]
    sent = np.median([value(r, "mean_sentence_length") for r in reference])
    rare_word = np.median([value(r, "rare_word_share") for r in reference])
    rare_term = np.median([value(r, "rare_term_density") for r in reference])
    undefined = np.quantile([value(r, "undefined_term_density") for r in reference], 0.75)

    def tags(r):
        found = []
        if value(r, "mean_sentence_length") < sent and value(r, "rare_term_density") > rare_term:
            found.append("short_sent_technical")
        if value(r, "mean_sentence_length") > sent and value(r, "rare_word_share") < rare_word:
            found.append("long_sent_common")
        if LIST.search(r["raw"]):
            found.append("list_formatting")
        if ANALOGY.search(r["raw"]):
            found.append("analogy")
        if value(r, "undefined_term_density") >= undefined:
            found.append("undefined_terms")
        return found or ["other"]

    return tags


def worst(name, target, train, dev, table, top=TOP):
    score, pred, mask = predictions(name, target, train, dev, table)
    gold = np.array([r[target] for r in dev])
    kind = MEASURES[name][2]
    if not mask.any():
        return []
    if kind == "score":
        sign = -1 if MEASURES[name][1] else 1
        col = measures.column(name, target)
        fit = [r for r in train if col in table[r["id"]]]
        low, high = ev.fit_cutoffs([sign * table[r["id"]][col] for r in fit], [r[target] for r in fit])
    items = []
    for i, r in enumerate(dev):
        if not mask[i] or pred[i] == gold[i]:
            continue
        if kind == "score":
            boundary = low if min(pred[i], gold[i]) == 0 else high
            margin = abs(score[i] - boundary)
        else:
            margin = abs(score[i] - gold[i])
        items.append((abs(pred[i] - gold[i]), margin, i))
    items.sort(key=lambda t: (-t[0], -t[1]))
    return [(dev[i], int(pred[i]), float(score[i])) for _, _, i in items[:top]]


def main():
    corpus, table, _ = measures.score_all(verbose=False)
    sp = lambda rows, s: [r for r in rows if r["split"] == s]
    tags = tagger(sp(corpus["P"], "train"), table)
    manual, verdicts = {}, {}
    manual_path = OUT / "manual.csv"
    if manual_path.exists():
        with manual_path.open(newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                manual[row["id"]] = row["manual_category"]
                verdicts[row["id"]] = row.get("measure_verdict", "")
    OUT.mkdir(parents=True, exist_ok=True)
    summary = ["# Error analysis on dev (generated by error_analysis.py)", "",
               f"Top {TOP} errors per measure. A text can carry several heuristic tags. "
               "too_easy = the measure predicted a lower level than the gold label.", ""]
    for corpus_name, target in (("P", "perceived"), ("G", "intended")):
        train, dev = sp(corpus[corpus_name], "train"), sp(corpus[corpus_name], "dev")
        counts, directions, manual_counts, gens, plausible = {}, {}, {}, {}, {}
        path = OUT / f"{corpus_name}_{target}.csv"
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["measure", "rank", "id", "generator", "domain", "gold", "predicted",
                             "score", "word_count", "intended", "perceived", "auto_tags",
                             "manual_category", "question", "explanation"])
            for name in MEASURES:
                if not any(measures.column(name, target) in table[r["id"]] for r in dev):
                    continue
                chosen = worst(name, target, train, dev, table)
                if not chosen:
                    continue
                counts[name], directions[name] = Counter(), Counter()
                manual_counts[name], gens[name], plausible[name] = Counter(), Counter(), Counter()
                for rank, (r, pred, score) in enumerate(chosen, 1):
                    found = tags(r)
                    counts[name].update(found)
                    gens[name][r["generator"]] += 1
                    directions[name]["too_hard" if pred > r[target] else "too_easy"] += 1
                    if r["id"] in manual:
                        manual_counts[name][manual[r["id"]]] += 1
                        if verdicts.get(r["id"]):
                            plausible[name][verdicts[r["id"]]] += 1
                    writer.writerow([
                        name, rank, r["id"], r["generator"], r["domain"], ev.LEVELS[r[target]],
                        ev.LEVELS[pred], f"{score:.4f}", table[r["id"]]["word_count"],
                        ev.LEVELS[r["intended"]],
                        ev.LEVELS[r["perceived"]] if r["perceived"] is not None else "",
                        ";".join(found), manual.get(r["id"], ""), r["question"], r["raw"],
                    ])
        summary += [f"## {corpus_name} dev, {target} level", "",
                    "| Measure | Ver. | too_easy | too_hard | " + " | ".join(CATEGORIES) + " |",
                    "| --- | --- | ---: | ---: |" + " ---: |" * len(CATEGORIES)]
        for name in counts:
            summary.append(f"| {name} | {MEASURES[name][0]} | {directions[name]['too_easy']} | "
                           f"{directions[name]['too_hard']} | "
                           + " | ".join(str(counts[name][c]) for c in CATEGORIES) + " |")
        if corpus_name == "G":
            summary += ["", "Generators among the worst errors:", "",
                        "| Measure | GPT4 | Llama3.2 | Qwen2.5 | R1_Distilled_Llama |",
                        "| --- |" + " ---: |" * 4]
            for name in gens:
                summary.append(f"| {name} | " + " | ".join(
                    str(gens[name][g]) for g in ("GPT4", "Llama3.2", "Qwen2.5", "R1_Distilled_Llama")) + " |")
        if any(manual_counts.values()):
            labels = sorted({c for m in manual_counts.values() for c in m})
            summary += ["", "Manual categories (texts categorized by hand; see the docstring):", "",
                        "| Measure | categorized | " + " | ".join(labels)
                        + (" | measure plausible | too harsh |" if corpus_name == "G" else " |"),
                        "| --- | ---: |" + " ---: |" * len(labels)
                        + (" ---: | ---: |" if corpus_name == "G" else "")]
            for name, m in manual_counts.items():
                if m:
                    extra = (f" | {plausible[name]['plausible']} | {plausible[name]['too harsh']} |"
                             if corpus_name == "G" else " |")
                    summary.append(f"| {name} | {sum(m.values())} | "
                                   + " | ".join(str(m[c]) for c in labels) + extra)
        summary.append("")
    (OUT / "summary.md").write_text("\n".join(summary) + "\n")
    print("\n".join(summary))


if __name__ == "__main__":
    main()
