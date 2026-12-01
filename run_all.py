"""Score every measure and write the evaluation tables for one split.

Run: python run_all.py                 dev tables  -> outputs/dev/
     python final_test.py --confirm-final   test tables (once) -> outputs/test/

Evaluations (proposal section 3):
 a. Human-perceived level on P (primary): cutoffs from P-train perceived
    labels; accuracy, macro-F1, ordinal MAE, Spearman rho, rho given length,
    bootstrap CIs over questions, paired differences against word count.
 b. Intended level (secondary) on G (all four generators) and on P, with
    cutoffs from the same corpus' train split; within-question ordering of
    the three audience versions.
 c. Generator ranking on G: each measure's level-control success per
    generator (share of texts whose predicted level equals the intended
    level), Kendall tau between the rankings of different measures. Two
    calibrations: human (cutoffs and models fit to P-train perceived
    labels) and intended (fit to G-train intended labels).
 d. Breakdowns by domain, by generator and by level pair, with bootstrap
    CIs; the OneStopEnglish control.
Also: per-level over/under-estimation of level-control success on P,
where human perceived labels give the true success rate.
"""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

import evaluation as ev
import measures
from measures import MEASURES

ROOT = Path(__file__).resolve().parent
RESAMPLES = 1000
SHORT = {"Elementary": "E", "High School": "H", "Graduate": "G"}
# Measures shown in the compact tables (one or two per family).
KEY_MEASURES = ("word_count", "flesch_kincaid", "flesch_reading_ease", "dale_chall", "smog",
                "mean_sentence_length", "rare_word_share", "parse_depth",
                "rare_term_density", "undefined_term_density", "m4_logreg", "m4_logreg_len",
                "unigram_lm", "llm_judge", "llm_judge_cal")


# ---- core: predictions of one measure ---------------------------------------------

def predictions(name, target, train, evaluated, table, calibration_rows=None,
                calibration_target=None, method="accuracy"):
    """(score array, prediction array, mask of evaluated rows with a value).

    Score measures: cutoffs fit on `calibration_rows` (default: train) against
    `calibration_target` (default: target), either maximizing accuracy
    ("accuracy", used for all accuracy/F1 tables) or matching the label
    proportions ("quantile", used for success-rate estimates). Classifiers
    give their own level; with "quantile", M4 is treated as a score (its
    expected level). The LLM judge always gives its own level.
    """
    version, easier, kind = MEASURES[name]
    cal_rows = calibration_rows if calibration_rows is not None else train
    cal_target = calibration_target or target
    col = measures.column(name, cal_target)
    sign = -1.0 if easier else 1.0
    mask = np.array([col in table[r["id"]] for r in evaluated])
    score = np.array([sign * table[r["id"]].get(col, np.nan) for r in evaluated])
    if kind == "classifier" and (method == "accuracy" or name == "llm_judge"):
        pred = np.array([table[r["id"]].get(col + ":pred", -1) for r in evaluated])
    else:
        fit = [r for r in cal_rows if col in table[r["id"]]]
        if len(fit) < 30:  # e.g. the calibrated LLM judge before it has run on train
            return score, np.zeros(len(evaluated), dtype=int), np.zeros(len(evaluated), dtype=bool)
        fitter = ev.fit_cutoffs if method == "accuracy" else ev.fit_quantile_cutoffs
        cutoffs = fitter([sign * table[r["id"]][col] for r in fit], [r[cal_target] for r in fit])
        pred = ev.predict(np.nan_to_num(score), cutoffs)
    return score, pred, mask


def majority(train, evaluated, target):
    level = Counter(r[target] for r in train).most_common()
    best = max(level, key=lambda kv: (kv[1], -kv[0]))[0]
    return np.full(len(evaluated), best)


# ---- tables ------------------------------------------------------------------------

def fmt_ci(pair, spec=".3f"):
    return f"[{pair[0]:{spec}}, {pair[1]:{spec}}]"


def target_table(train, evaluated, target, table, names, title, resamples=RESAMPLES):
    """Metrics + bootstrap for one corpus/target. Returns (json, markdown)."""
    gold = np.array([r[target] for r in evaluated])
    length = np.array([table[r["id"]]["word_count"] for r in evaluated])
    groups = np.array([r["group"] for r in evaluated])
    draws = list(ev.bootstrap_draws(groups, resamples))
    results, per = {}, {}
    maj = majority(train, evaluated, target)
    results["majority"] = ev.classification(gold, maj)
    for name in names:
        score, pred, mask = predictions(name, target, train, evaluated, table)
        if mask.sum() == 0:
            continue
        m = ev.full_metrics(gold[mask], pred[mask], score[mask], length[mask])
        per[name] = (score, pred, mask)
        results[name] = m
    # bootstrap: accuracy and rho, paired against word count on the same rows
    wc_score, wc_pred, _ = per["word_count"]
    for name, (score, pred, mask) in per.items():
        acc, rho, d_acc, d_rho = [], [], [], []
        for idx in draws:
            idx = idx[mask[idx]]
            a = float((pred[idx] == gold[idx]).mean())
            r = ev.spearman(score[idx], gold[idx])
            acc.append(a)
            rho.append(r)
            d_acc.append(a - float((wc_pred[idx] == gold[idx]).mean()))
            d_rho.append(r - ev.spearman(wc_score[idx], gold[idx]))
        results[name].update({
            "accuracy_ci": ev.interval(acc), "rho_ci": ev.interval(rho),
            "accuracy_minus_word_count_ci": ev.interval(d_acc),
            "rho_minus_word_count_ci": ev.interval(d_rho),
        })
    lines = [f"### {title}", "",
             f"{len(evaluated)} texts, {len(set(groups))} questions/articles; "
             f"cutoffs and models fit on {len(train)} train texts. "
             f"Gold distribution: {dict(Counter(ev.LEVELS[g] for g in gold))}.", "",
             "| Measure | Ver. | Acc. | 95% CI | Macro-F1 | MAE | ρ | 95% CI | ρ \\| length "
             "| F1 E | F1 H | F1 G | Δacc vs WC | Δρ vs WC |",
             "| --- | --- | ---: | --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- | --- |"]
    maj_r = results["majority"]
    f1 = maj_r["per_level_f1"]
    lines.append(f"| majority class | M0 | {maj_r['accuracy']:.1%} | | {maj_r['macro_f1']:.3f} "
                 f"| {maj_r['mae']:.3f} | | | | {f1['Elementary']:.2f} | {f1['High School']:.2f} "
                 f"| {f1['Graduate']:.2f} | | |")
    for name in names:
        if name not in per:
            continue
        r = results[name]
        f1 = r["per_level_f1"]
        n_note = "" if per[name][2].all() else f" (n={r['n']})"
        lines.append(
            f"| {name}{n_note} | {MEASURES[name][0]} | {r['accuracy']:.1%} | {fmt_ci(r['accuracy_ci'], '.1%')} "
            f"| {r['macro_f1']:.3f} | {r['mae']:.3f} | {r['rho']:.3f} | {fmt_ci(r['rho_ci'])} "
            f"| {r['rho_given_length']:.3f} | {f1['Elementary']:.2f} | {f1['High School']:.2f} "
            f"| {f1['Graduate']:.2f} | {fmt_ci(r['accuracy_minus_word_count_ci'], '+.1%')} "
            f"| {fmt_ci(r['rho_minus_word_count_ci'], '+.3f')} |")
    return results, "\n".join(lines)


def ordering_table(evaluated, table, names, title, by=None, target="intended"):
    """Within-group ordering. Groups: question x generator (or article)."""
    lines = [f"### {title}", ""]
    gold = np.array([r[target] for r in evaluated])
    keys = [None] if by is None else sorted({r[by] for r in evaluated})
    out = {}
    header = "| Measure | Ver. |" + "".join(
        f" {k or 'all'}: adjacent | distant | fully ordered |" for k in keys)
    lines += [header, "| --- | --- |" + " ---: | ---: | ---: |" * len(keys)]
    for name in names:
        if name == "llm_judge_cal":  # same score as llm_judge; ordering needs no cutoffs
            continue
        col = measures.column(name, target)
        easier = MEASURES[name][1]
        cells = []
        out[name] = {}
        for k in keys:
            rows = [(i, r) for i, r in enumerate(evaluated)
                    if (k is None or r[by] == k) and col in table[r["id"]]]
            if not rows:
                cells.append(" – | – | – |")
                continue
            score = [(-1 if easier else 1) * table[r["id"]][col] for _, r in rows]
            groups = [r["group"] + "|" + r["generator"] for _, r in rows]
            o = ev.ordering(groups, [gold[i] for i, _ in rows], score)
            out[name][k or "all"] = o
            cells.append(f" {o['adjacent']:.3f} | {o['distant']:.3f} | {o['fully_ordered']:.3f} |")
        lines.append(f"| {name} | {MEASURES[name][0]} |" + "".join(cells))
    return out, "\n".join(lines)


def perceived_pairs_table(evaluated, table, names):
    """Ordering of P text pairs (same question) with different perceived levels."""
    out = {}
    lines = ["### Same-question pairs with different perceived levels (P)", "",
             "| Measure | Ver. | Adjacent perceived levels | Distant perceived levels |",
             "| --- | --- | ---: | ---: |"]
    gold = [r["perceived"] for r in evaluated]
    for name in names:
        col = measures.column(name, "perceived")
        if name == "llm_judge_cal" or any(col not in table[r["id"]] for r in evaluated):
            continue
        easier = MEASURES[name][1]
        score = [(-1 if easier else 1) * table[r["id"]][col] for r in evaluated]
        o = ev.ordering([r["group"] for r in evaluated], gold, score)
        out[name] = o
        lines.append(f"| {name} | {MEASURES[name][0]} | {o['adjacent']:.3f} | {o['distant']:.3f} |")
    lines.append("")
    lines.append(f"Pairs: {o['n_adjacent']} adjacent, {o['n_distant']} distant.")
    return out, "\n".join(lines)


def generator_ranking(corpus, table, names, split):
    """Level-control success per generator on G, under two calibrations."""
    from corpora import GENERATORS, GENERATOR_NAMES

    g_rows = [r for r in corpus["G"] if r["split"] == split]
    p_train = [r for r in corpus["P"] if r["split"] == "train"]
    g_train = [r for r in corpus["G"] if r["split"] == "train"]
    calibrations = {
        "human": dict(calibration_rows=p_train, calibration_target="perceived", method="quantile"),
        "intended": dict(calibration_rows=g_train, calibration_target="intended", method="quantile"),
    }
    gold = np.array([r["intended"] for r in g_rows])
    gens = np.array([r["generator"] for r in g_rows])
    groups = np.array([r["group"] for r in g_rows])
    draws = list(ev.bootstrap_draws(groups, 500))
    results, md = {}, []
    for cal, kwargs in calibrations.items():
        results[cal] = {}
        for name in names:
            score, pred, mask = predictions(name, "intended", g_train, g_rows, table, **kwargs)
            if not mask.any():
                continue
            success = {}
            for gen in GENERATORS:
                sel = mask & (gens == gen)
                success[gen] = {
                    "overall": float((pred[sel] == gold[sel]).mean()),
                    **{SHORT[lv]: float((pred[sel & (gold == k)] == k).mean())
                       for k, lv in enumerate(ev.LEVELS)},
                    "predicted_share": (np.bincount(pred[sel], minlength=3) / sel.sum()).tolist(),
                    "n": int(sel.sum()),
                }
            # bootstrap probability that each generator is ranked first
            first = Counter()
            for idx in draws:
                idx = idx[mask[idx]]
                rates = [(pred[idx][gens[idx] == gen] == gold[idx][gens[idx] == gen]).mean()
                         for gen in GENERATORS]
                first[GENERATORS[int(np.argmax(rates))]] += 1
            results[cal][name] = {
                "success": success,
                "rank": dict(zip(GENERATORS, ev.ranks_desc([success[g]["overall"] for g in GENERATORS]))),
                "p_first": {g: first[g] / len(draws) for g in GENERATORS},
                "n": int(mask.sum()),
            }
        present = [n for n in names if n in results[cal]]
        md += [f"### Level-control success by generator ({cal} calibration, G {split})", "",
               "Share of texts whose predicted level equals the intended level; rank 1 = best. "
               "E/H/G columns: success on texts written for that level. Cutoffs reproduce the "
               + ("perceived-level proportions of P-train (human calibration)" if cal == "human"
                  else "intended-level proportions of G-train (one third each)")
               + "; the LLM judge gives its own level.", "",
               "| Measure | " + " | ".join(GENERATOR_NAMES[g] for g in GENERATORS)
               + " | Ranking | P(first) of top |",
               "| --- |" + " ---: |" * len(GENERATORS) + " --- | ---: |"]
        for name in present:
            r = results[cal][name]
            cells = []
            for g in GENERATORS:
                s = r["success"][g]
                cells.append(f"{s['overall']:.1%} (E {s['E']:.0%} H {s['H']:.0%} G {s['G']:.0%})")
            order = sorted(GENERATORS, key=lambda g: r["rank"][g])
            top = order[0]
            note = "" if r["n"] == len(g_rows) else f" (n={r['n']})"
            md.append(f"| {name}{note} | " + " | ".join(cells) + " | "
                      + " > ".join(GENERATOR_NAMES[g] for g in order)
                      + f" | {r['p_first'][top]:.2f} |")
        # Kendall tau between measures (on rows every measure has: all G rows,
        # except the LLM judge, which is compared separately on its subset).
        full = [n for n in present if results[cal][n]["n"] == len(g_rows)]
        vec = {n: [results[cal][n]["success"][g]["overall"] for g in GENERATORS] for n in full}
        taus = {(a, b): ev.kendall(vec[a], vec[b]) for a in full for b in full}
        shown = [n for n in KEY_MEASURES if n in full]
        md += ["", f"Kendall τ between generator rankings ({cal} calibration; all measures in "
               "metrics.json):", "",
               "| | " + " | ".join(shown) + " |", "|---|" + "---:|" * len(shown)]
        for a in shown:
            md.append(f"| {a} | " + " | ".join(f"{taus[(a, b)]:+.2f}" for b in shown) + " |")
        others = [taus[(a, b)] for a in full for b in full if a < b]
        md += ["", f"Mean pairwise τ over all {len(full)} measures: {np.mean(others):+.2f}; "
               f"share of pairs with τ = 1: {np.mean([t > 0.999 for t in others]):.2f}."]
        results[cal]["_kendall"] = {f"{a}|{b}": t for (a, b), t in taus.items()}
        md.append("")
    return results, "\n".join(md)


def subset_ranking(corpus, table, names, split):
    """Rankings of all measures restricted to the texts the LLM judge scored."""
    from corpora import GENERATORS

    g_rows = [r for r in corpus["G"] if r["split"] == split and "llm_judge" in table[r["id"]]]
    if not g_rows:
        return {}, ""
    p_train = [r for r in corpus["P"] if r["split"] == "train"]
    gold = np.array([r["intended"] for r in g_rows])
    gens = np.array([r["generator"] for r in g_rows])
    vec = {}
    for name in names:
        score, pred, mask = predictions(name, "intended", None, g_rows, table,
                                        calibration_rows=p_train, calibration_target="perceived",
                                        method="quantile")
        if not mask.all():
            continue
        vec[name] = [float((pred[gens == g] == gold[gens == g]).mean()) for g in GENERATORS]
    lines = [f"### Rankings on the LLM-judged subset of G {split} ({len(g_rows)} texts, "
             f"{len({r['group'] for r in g_rows})} questions; human calibration)", "",
             "| Measure | " + " | ".join(GENERATORS) + " | τ with llm_judge | τ with llm_judge_cal |",
             "| --- |" + " ---: |" * len(GENERATORS) + " ---: | ---: |"]
    out = {}
    for name, v in vec.items():
        t = ev.kendall(v, vec["llm_judge"]) if "llm_judge" in vec else float("nan")
        tc = ev.kendall(v, vec["llm_judge_cal"]) if "llm_judge_cal" in vec else float("nan")
        out[name] = {"success": dict(zip(GENERATORS, v)), "tau_with_llm": t, "tau_with_llm_cal": tc}
        lines.append(f"| {name} | " + " | ".join(f"{x:.1%}" for x in v) + f" | {t:+.2f} | {tc:+.2f} |")
    return out, "\n".join(lines)


def _success(pred, gold_int, idx=None):
    idx = np.arange(len(pred)) if idx is None else idx
    p, g = pred[idx], gold_int[idx]
    out = {SHORT[lv]: float((p[g == k] == k).mean()) for k, lv in enumerate(ev.LEVELS)}
    out["all"] = float((p == g).mean())
    return out


def estimation_table(p_rows, p_train, table, names, resamples=1000):
    """Measure-estimated vs human level-control success on P (GPT-4)."""
    gold_int = np.array([r["intended"] for r in p_rows])
    perceived = np.array([r["perceived"] for r in p_rows])
    human = _success(perceived, gold_int)
    draws = list(ev.bootstrap_draws([r["group"] for r in p_rows], resamples))
    human_draws = [_success(perceived, gold_int, idx) for idx in draws]
    out = {"human": human}
    lines = ["### Estimated level-control success vs human judgment (P, GPT-4)", "",
             "Success = share of texts whose (predicted or perceived) level equals the intended "
             "level. Cutoffs reproduce the perceived-level proportions of P-train, so every "
             "measure predicts each level about as often as the annotators did; the LLM judge "
             "gives its own level. Positive Δ = the measure over-estimates how well GPT-4 hits "
             "the level.", "",
             "Brackets: 95% bootstrap CI of Δ over questions.", "",
             "| Measure | Ver. | all | Δ all | E | Δ E | H | Δ H | G | Δ G |",
             "| --- | --- | ---: | --- | ---: | --- | ---: | --- | ---: | --- |",
             f"| human (perceived) | | {human['all']:.1%} | | {human['E']:.1%} | | "
             f"{human['H']:.1%} | | {human['G']:.1%} | |"]
    for name in names:
        score, pred, mask = predictions(name, "perceived", p_train, p_rows, table, method="quantile")
        if not mask.all():
            continue
        est = _success(pred, gold_int)
        deltas = {k: [] for k in ("all", "E", "H", "G")}
        for idx, h in zip(draws, human_draws):
            e = _success(pred, gold_int, idx)
            for k in deltas:
                deltas[k].append(e[k] - h[k])
        est["delta_ci"] = {k: ev.interval(v) for k, v in deltas.items()}
        out[name] = est
        cell = lambda k: (f"{est[k]:.1%} | {est[k] - human[k]:+.1%} "
                          f"{fmt_ci(est['delta_ci'][k], '+.0%')}")
        lines.append(f"| {name} | {MEASURES[name][0]} | " + " | ".join(
            cell(k) for k in ("all", "E", "H", "G")) + " |")
    return out, "\n".join(lines)


def breakdown_table(train, evaluated, target, table, names, by, title, resamples=500):
    """Accuracy and rho per subgroup with bootstrap CIs (cutoffs from all of train)."""
    keys = sorted({r[by] for r in evaluated})
    gold = np.array([r[target] for r in evaluated])
    groups = np.array([r["group"] for r in evaluated])
    labels = np.array([r[by] for r in evaluated])
    draws = list(ev.bootstrap_draws(groups, resamples))
    out = {}
    lines = [f"### {title}", "", "| Measure | Ver. | " + " | ".join(
        f"{k}: acc. | ρ [95% CI]" for k in keys) + " |",
             "| --- | --- |" + " ---: | --- |" * len(keys)]
    for name in names:
        score, pred, mask = predictions(name, target, train, evaluated, table)
        if not mask.any():
            continue
        cells, out[name] = [], {}
        for k in keys:
            sel = mask & (labels == k)
            if sel.sum() < 10:
                cells.append(" – | – ")
                continue
            acc = float((pred[sel] == gold[sel]).mean())
            rho = ev.spearman(score[sel], gold[sel])
            rhos = []
            for idx in draws:
                idx = idx[sel[idx]]
                rhos.append(ev.spearman(score[idx], gold[idx]))
            ci = ev.interval(rhos)
            out[name][k] = {"accuracy": acc, "rho": rho, "rho_ci": ci, "n": int(sel.sum())}
            cells.append(f" {acc:.1%} | {rho:.3f} {fmt_ci(ci, '.2f')} ")
        lines.append(f"| {name} | {MEASURES[name][0]} |" + "|".join(cells) + "|")
    return out, "\n".join(lines)


def generator_profile(corpus, table, split):
    """Surface vs content profile of each generator's texts per intended level (G)."""
    from corpora import GENERATORS, GENERATOR_NAMES

    rows = [r for r in corpus["G"] if r["split"] == split]
    feats = ("word_count", "mean_sentence_length", "mean_word_length", "flesch_kincaid",
             "dale_chall", "rare_word_share", "rare_term_density", "undefined_term_density")
    out = {}
    lines = [f"### Generator profiles (G {split}): mean value per intended level (E / H / G)", "",
             "| Generator | " + " | ".join(feats) + " |", "| --- |" + " ---: |" * len(feats)]
    for gen in GENERATORS:
        cells, out[gen] = [], {}
        for f in feats:
            col = measures.column(f, "intended")
            vals = [np.mean([table[r["id"]][col] for r in rows
                             if r["generator"] == gen and r["intended"] == k]) for k in range(3)]
            out[gen][f] = vals
            spec = ".0f" if f == "word_count" else ".1f" if f in (
                "mean_sentence_length", "flesch_kincaid", "dale_chall") else ".2f" if f == "mean_word_length" else ".3f"
            cells.append(" / ".join(f"{v:{spec}}" for v in vals))
        lines.append(f"| {GENERATOR_NAMES[gen]} | " + " | ".join(cells) + " |")
    return out, "\n".join(lines)


def corpus_comparison(results, names):
    """Spearman rho with the level: OSE vs ELI-Why (G intended, P perceived)."""
    lines = ["### Control: OneStopEnglish vs ELI-Why (Spearman ρ with the level, accuracy)", "",
             "| Measure | Ver. | OSE ρ | OSE acc. | G intended ρ | G acc. | P perceived ρ | P acc. |",
             "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for name in names:
        cells = []
        for key in ("OSE_level", "G_intended", "P_perceived"):
            r = results[key].get(name)
            cells.append(f"{r['rho']:.3f} | {r['accuracy']:.1%}" if r else "– | –")
        lines.append(f"| {name} | {MEASURES[name][0]} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


# ---- driver ---------------------------------------------------------------------------

def evaluate_split(split, out_dir, corpus=None, table=None, info=None):
    if corpus is None:
        corpus, table, info = measures.score_all()
        measures.write_scores(corpus, table)
    names = [n for n in MEASURES]
    P, G, O = corpus["P"], corpus["G"], corpus["OSE"]
    sp = lambda rows, s: [r for r in rows if r["split"] == s]
    results, sections = {}, []

    res, md = target_table(sp(P, "train"), sp(P, split), "perceived", table, names,
                           f"(a) Human-perceived level on P {split} (primary)")
    results["P_perceived"] = res
    sections.append(md)
    res, md = target_table(sp(G, "train"), sp(G, split), "intended", table, names,
                           f"(b) Intended level on G {split} (four generators)")
    results["G_intended"] = res
    sections.append(md)
    res, md = target_table(sp(P, "train"), sp(P, split), "intended", table, names,
                           f"(b') Intended level on P {split} (GPT-4, same texts as (a))")
    results["P_intended"] = res
    sections.append(md)
    res, md = target_table(sp(O, "train"), sp(O, split), "intended", table, names,
                           f"(d) OneStopEnglish control, {split} articles")
    results["OSE_level"] = res
    sections.append(md)

    key = [n for n in KEY_MEASURES if n in names]
    order_sections = []
    res, md = ordering_table(sp(G, split), table, names, f"Within-question ordering of the three "
                             f"intended versions, G {split} (pooled over generators; chance 0.5 / 0.5 / 0.167)")
    results["ordering_G"] = res
    order_sections.append(md)
    res, md = ordering_table(sp(G, split), table, key, f"Ordering by generator, G {split}",
                             by="generator")
    results["ordering_G_by_generator"] = res
    order_sections.append(md)
    res, md = ordering_table(sp(P, split), table, names, f"Within-question ordering, P {split} (GPT-4)")
    results["ordering_P"] = res
    order_sections.append(md)
    res, md = perceived_pairs_table(sp(P, split), table, names)
    results["perceived_pairs_P"] = res
    order_sections.append(md)
    res, md = ordering_table(sp(O, split), table, names, f"Within-article ordering, OSE {split}")
    results["ordering_OSE"] = res
    order_sections.append(md)

    rank_sections = []
    res, md = generator_ranking(corpus, table, names, split)
    results["ranking"] = res
    rank_sections.append(md)
    res, md = subset_ranking(corpus, table, names, split)
    results["ranking_llm_subset"] = res
    rank_sections.append(md)
    res, md = estimation_table(sp(P, split), sp(P, "train"), table, names)
    results["estimation_P"] = res
    rank_sections.append(md)
    res, md = generator_profile(corpus, table, split)
    results["generator_profile"] = res
    rank_sections.append(md)

    br_sections = []
    res, md = breakdown_table(sp(P, "train"), sp(P, split), "perceived", table, key, "domain",
                              f"Perceived level on P {split} by domain")
    results["breakdown_P_domain"] = res
    br_sections.append(md)
    res, md = breakdown_table(sp(G, "train"), sp(G, split), "intended", table, key, "domain",
                              f"Intended level on G {split} by domain")
    results["breakdown_G_domain"] = res
    br_sections.append(md)
    res, md = breakdown_table(sp(G, "train"), sp(G, split), "intended", table, key, "generator",
                              f"Intended level on G {split} by generator")
    results["breakdown_G_generator"] = res
    br_sections.append(md)
    br_sections.append(corpus_comparison(results, key))

    out_dir.mkdir(parents=True, exist_ok=True)
    head = (f"# {split.capitalize()} results (generated by run_all.py)\n\n"
            "Scores are oriented so that larger means harder. Cutoffs maximize train accuracy. "
            "ρ | length partials out word count. CIs: 95% percentile bootstrap over questions "
            f"({RESAMPLES} resamples); Δ vs WC are paired differences against word count.\n")
    (out_dir / "main_tables.md").write_text(head + "\n\n" + "\n\n".join(sections) + "\n")
    (out_dir / "ordering.md").write_text("\n\n".join(order_sections) + "\n")
    (out_dir / "generator_ranking.md").write_text("\n\n".join(rank_sections) + "\n")
    (out_dir / "breakdowns.md").write_text("\n\n".join(br_sections) + "\n")
    serial = json.loads(json.dumps(results, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))
    (out_dir / "metrics.json").write_text(json.dumps(
        {"split": split, "info": {k: v for k, v in (info or {}).items()}, "results": serial},
        indent=1) + "\n")
    return results


def quick_report(names, split="dev"):
    """Print P-perceived and G-intended dev metrics for a few measures."""
    corpus, table, _ = measures.score_all(verbose=False)
    sp = lambda rows, s: [r for r in rows if r["split"] == s]
    for key, target, label in (("P", "perceived", "P perceived"), ("G", "intended", "G intended")):
        _, md = target_table(sp(corpus[key], "train"), sp(corpus[key], split), target, table,
                             ["word_count"] + [n for n in names if n != "word_count"],
                             f"{label}, {split}", resamples=200)
        print(md + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, default=ROOT / "outputs" / "dev")
    args = parser.parse_args()
    evaluate_split("dev", args.output)
    print((args.output / "main_tables.md").read_text())


if __name__ == "__main__":
    main()
