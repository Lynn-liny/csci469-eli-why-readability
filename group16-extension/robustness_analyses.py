"""Robustness analyses for the held-out results: judge, generator profiles, length control and calibration.

Run from the package root after prepare_data.py:
    python robustness_analyses.py
Inputs: data/eli_why_1200q.jsonl, data/onestopenglish_189q.jsonl,
main_results/ (archived held-out outputs), judge_llama/judge_predictions.csv
(Llama-3.1-8B judge outputs) and judge_results/judge_predictions.csv
(SmolLM2). Writes robustness_results/, paper/robustness_generated.tex (macros
for the numbers the paper cites) and paper/figure_profiles.pdf.

1. Generator profiles: mean word count, words per sentence and rare-word
   share (outside the top 5,000) per generator and requested level, over all
   splits, with OneStopEnglish's three editions as a reference. This
   describes the texts and uses no human label.
2. Sentence length against level: Spearman rho of words per sentence, with
   Flesch-Kincaid and word count for comparison, on the held-out ELI-Why
   intended, ELI-Why perceived and OneStopEnglish rows, with group-bootstrap
   intervals, and strict ordering of the three versions of a question or
   article.
3. Length-controlled rho: Spearman rho of each archived held-out score, of
   words per sentence and of both judges' expected levels with the perceived
   level after partialling out word count.
4. Proportion-matched calibration: cutoffs that reproduce the training
   perceived-label proportions instead of maximizing training accuracy,
   applied to the held-out GPT-4 rows. Reports the predicted elementary rate
   on explanations requested for elementary readers and the overall
   level-control success, against the human rates, with question-bootstrap
   intervals for the differences.
5. Llama-3.1-8B judge: the direct answer, and its expected level with
   accuracy-maximizing cutoffs fit on its 300 training-split outputs, scored
   with this package's metrics and question bootstrap.
6. Supporting statistics for numbers the paper's text cites, read from the
   archived outputs: paired intervals that extend the archived ablations (word
   count vs. the full model, the terminology gain by domain, and the full vs.
   formula-only model on OneStopEnglish) with the archive's 500 replicates,
   adjacent- vs. two-level error rates, per-generator ordering, and the
   generator each measure ranks first.

Training-split scores for (4) come from refitting the features and models
with experiment.define_predictors, exactly as experiment.py does. The script
checks that the refit reproduces the archived held-out metrics and stops if
it does not. It also stops if the patterns the paper's wording relies on no
longer hold. Nothing here changes a frozen measure or decision rule.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import experiment as ex
from features import featurize, learn_terms, load_language_resources, term_features

ROOT = Path(__file__).resolve().parent
ARCHIVE_BOOTSTRAP = 500  # replicates behind the archived paired intervals (experiment.py's default)
LEVELS = ("Elementary", "High School", "Graduate")
GEN_ORDER = ("GPT-4", "Llama-3.2", "Qwen-2.5", "R1-Distilled-Llama")
GEN_LABEL = {"GPT-4": "GPT-4", "Llama-3.2": "Llama-3.2-3B", "Qwen-2.5": "Qwen2.5-14B",
             "R1-Distilled-Llama": "DeepSeek-R1-Distill"}


def tex_num(x, digits, sign=False, lead=True):
    """A number in the paper's style: math-mode minus, optional plus sign, optional leading zero."""
    s = f"{abs(x):.{digits}f}"
    if not lead and s.startswith("0."):
        s = s[1:]
    if x < 0 and float(s) != 0:
        return f"$-{s}$"
    return f"+{s}" if sign and float(s) != 0 else s


def corr(x, digits=2):
    return tex_num(x, digits, lead=False)


def pct(x):
    return tex_num(100 * x, 1)


def pts(x, sign=True):
    return tex_num(100 * x, 1, sign=sign)


def interval(values, fmt):
    return "[" + ", ".join(fmt(v) for v in values) + "]"


def features_for(path, corpus):
    """The package's feature table: experiment.py's featurize, train-only term inventory."""
    data = ex.read_input(path, corpus)
    resources = load_language_resources()
    details = [featurize(t, resources) for t in data.text]
    train_idx = data.index[data["split"].eq("train")]
    terms, _ = learn_terms((data.at[i, "intended"], details[i][1]) for i in train_idx)
    vec = []
    for v, _, parts in details:
        v.update(term_features(parts, terms, v["word_count"]))
        vec.append(v)
    return pd.concat([data, pd.DataFrame(vec)], axis=1)


def members(groups):
    _, idx = np.unique(np.asarray(groups), return_inverse=True)
    return [np.flatnonzero(idx == k) for k in range(idx.max() + 1)]


def draws(groups, b, seed):
    m = members(groups)
    rng = np.random.default_rng(seed)
    for _ in range(b):
        yield np.concatenate([m[k] for k in rng.integers(0, len(m), len(m))])


def rho(x, y):
    return float(spearmanr(x, y).statistic)


def rho_ci(groups, x, y, b, seed):
    x, y = np.asarray(x, float), np.asarray(y, float)
    vals = [rho(x[i], y[i]) for i in draws(groups, b, seed)]
    return [float(v) for v in np.quantile(vals, [.025, .975])]


def partial_rho(x, y, z):
    rxy, rxz, ryz = rho(x, y), rho(x, z), rho(y, z)
    return (rxy - rxz * ryz) / np.sqrt((1 - rxz ** 2) * (1 - ryz ** 2))


def strict_order(df, score, by):
    """Share of groups (question x generator, or article) whose three versions strictly increase."""
    piv = df.pivot_table(index=by, columns="intended", values=score, aggfunc="first")
    piv = piv.reindex(columns=[0, 1, 2]).dropna()
    return float(((piv[0] < piv[1]) & (piv[1] < piv[2])).mean()), int(len(piv))


def proportion_cutoffs(train_scores, train_labels):
    share = np.bincount(np.asarray(train_labels, int), minlength=3) / len(train_labels)
    s = np.asarray(train_scores, float)
    return float(np.quantile(s, share[0])), float(np.quantile(s, share[0] + share[1]))


def apply_cutoffs(scores, cuts):
    s = np.asarray(scores, float)
    return (s > cuts[0]).astype(int) + (s > cuts[1]).astype(int)


def success_stats(groups, intended, perceived, pred, b, seed):
    """Elementary rate on elementary-requested rows and overall success, machine minus human."""
    intended, perceived, pred = map(np.asarray, (intended, perceived, pred))
    def stats(i):
        e = intended[i] == 0
        return ((pred[i][e] == 0).mean(), (perceived[i][e] == 0).mean(),
                (pred[i] == intended[i]).mean(), (perceived[i] == intended[i]).mean())
    full = stats(np.arange(len(pred)))
    boots = np.array([stats(i) for i in draws(groups, b, seed)])
    q = lambda v: [float(x) for x in np.quantile(v, [.025, .975])]
    return {"predicted_elementary_rate": float(full[0]), "human_elementary_rate": float(full[1]),
            "elementary_minus_human": float(full[0] - full[1]),
            "elementary_minus_human_ci95": q(boots[:, 0] - boots[:, 1]),
            "estimated_success": float(full[2]), "human_success": float(full[3]),
            "success_minus_human": float(full[2] - full[3]),
            "success_minus_human_ci95": q(boots[:, 2] - boots[:, 3])}


def judge_join(data, judge_path):
    """Attach the Llama judge outputs to the package's GPT-4 rows by sha256(question NUL text)."""
    j = pd.read_csv(judge_path)
    data = data.copy()
    data["judge_row"] = [hashlib.sha256((q + "\0" + t).encode("utf-8")).hexdigest()
                         for q, t in zip(data["question"], data["text"])]
    j = j.rename(columns={"split": "judge_split"})
    merged = data.merge(j, left_on="judge_row", right_on="row_id", how="left")
    covered = merged["row_id"].notna()
    if (merged.loc[covered, "judge_split"] != merged.loc[covered, "split"]).any():
        raise ValueError("Judge outputs disagree with the package split")
    merged["judge_pred"] = merged["prediction"].map({n: i for i, n in enumerate(LEVELS)})
    return merged


def profile_figure(prof, ose, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colors = {"GPT-4": "#257de0", "Llama-3.2": "#f47230", "Qwen-2.5": "#00b894", "R1-Distilled-Llama": "#f2a600"}
    marks = {"GPT-4": "o", "Llama-3.2": "s", "Qwen-2.5": "^", "R1-Distilled-Llama": "D"}
    panels = (("word_count", "Words per text"), ("words_per_sentence", "Words per sentence"),
              ("rare_5000_share", "Share outside top 5,000 words"))
    plt.rcParams.update({"font.size": 8, "font.family": "serif"})
    fig, axes = plt.subplots(1, 3, figsize=(6.6, 1.9))
    for ax, (col, title) in zip(axes, panels):
        for g in GEN_ORDER:
            ys = [prof.loc[(g, k), col] for k in range(3)]
            ax.plot([0, 1, 2], ys, color=colors[g], marker=marks[g], lw=1.5, ms=4.5,
                    markeredgecolor="white", markeredgewidth=.6, label=GEN_LABEL[g])
        if col != "word_count":
            ax.plot([0, 1, 2], [ose.loc[k, col] for k in range(3)], color="#6b6b6b", ls="--", marker="x", lw=1.2, ms=4,
                    label="OneStopEnglish (Ele/Int/Adv)")
        ax.set_xticks([0, 1, 2], ["E", "H", "G"])
        ax.set_ylim(bottom=0)
        ax.set_title(title, fontsize=8)
        ax.grid(axis="y", color="#e6e6e6", lw=.5)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].set_xlabel("Requested level")
    handles, labels = axes[1].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=5, frameon=False, fontsize=7, bbox_to_anchor=(.5, -.04),
               handlelength=1.8, columnspacing=1.2)
    fig.tight_layout(rect=(0, .1, 1, 1), w_pad=1.2)
    fig.savefig(path, bbox_inches="tight", metadata={"CreationDate": None})  # byte-stable across runs
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", type=Path, default=ROOT / "data/eli_why_1200q.jsonl")
    parser.add_argument("--control", type=Path, default=ROOT / "data/onestopenglish_189q.jsonl")
    parser.add_argument("--archived", type=Path, default=ROOT / "main_results")
    parser.add_argument("--control-archived", type=Path, default=ROOT / "control_results")
    parser.add_argument("--judge", type=Path, default=ROOT / "judge_llama/judge_predictions.csv")
    parser.add_argument("--smollm2", type=Path, default=ROOT / "judge_results/judge_predictions.csv")
    parser.add_argument("--out", type=Path, default=ROOT / "robustness_results")
    parser.add_argument("--bootstrap", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=469)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    b, seed = args.bootstrap, args.seed
    macros = {}

    print("Featurizing ELI-Why and OneStopEnglish", flush=True)
    eli = features_for(args.input, "eliwhy")
    ose = features_for(args.control, "control")

    # Refit the package's predictors to get training-split scores; check the refit first.
    scores, _ = ex.define_predictors(eli, "perceived")
    archived = pd.read_csv(args.archived / "metrics.csv").query("split == 'test' and target == 'perceived'")
    test_p = eli["split"].eq("test") & eli["perceived"].notna()
    yp = eli.loc[test_p, "perceived"].to_numpy(int)
    worst = 0.
    for _, row in archived.iterrows():
        pred, score = scores[row.measure]
        m = ex.metrics(pred[test_p.to_numpy()], yp, score[test_p.to_numpy()])
        worst = max(worst, abs(m["accuracy"] - row.accuracy), abs(m["macro_f1"] - row.macro_f1))
    if worst > 1e-9:
        raise SystemExit(f"Refit does not reproduce the archived held-out metrics (max diff {worst:.2e}).")
    print("Refit reproduces the archived held-out metrics exactly.", flush=True)

    # 1. Generator profiles (all splits, requested level only).
    short = {"GPT-4": "GPT", "Llama-3.2": "Llama", "Qwen-2.5": "Qwen", "R1-Distilled-Llama": "Rone"}
    prof = eli.groupby(["generator", "intended"])[["word_count", "words_per_sentence", "rare_5000_share"]].mean()
    ose_prof = ose.groupby("intended")[["word_count", "words_per_sentence", "rare_5000_share"]].mean()
    pd.concat([prof.reset_index(), ose_prof.reset_index().assign(generator="OneStopEnglish editors")]).to_csv(
        args.out / "generator_profiles.csv", index=False)
    profile_figure(prof, ose_prof, ROOT / "paper/figure_profiles.pdf")
    for k, lv in enumerate("EIA"):
        macros[f"profOseWps{lv}"] = tex_num(ose_prof.loc[k, "words_per_sentence"], 1)
        macros[f"profOseWords{lv}"] = tex_num(ose_prof.loc[k, "word_count"], 0)
    growth = {g: 100 * (prof.loc[(g, 2), "word_count"] / prof.loc[(g, 0), "word_count"] - 1) for g in GEN_ORDER}
    macros["wordsGrowthLow"], macros["wordsGrowthHigh"] = tex_num(min(growth.values()), 0), tex_num(max(growth.values()), 0)
    for g in GEN_ORDER:
        macros[f"wpsChange{short[g]}"] = tex_num(prof.loc[(g, 2), "words_per_sentence"] - prof.loc[(g, 0), "words_per_sentence"], 1, sign=True)
        macros[f"rareRise{short[g]}"] = pts(prof.loc[(g, 2), "rare_5000_share"] - prof.loc[(g, 0), "rare_5000_share"], sign=False)
    rise = [prof.loc[(g, 2), "rare_5000_share"] - prof.loc[(g, 0), "rare_5000_share"] for g in GEN_ORDER[:3]]
    macros["rareRiseThreeLow"], macros["rareRiseThreeHigh"] = pts(min(rise), sign=False), pts(max(rise), sign=False)
    wps = [prof.loc[(g, 2), "words_per_sentence"] - prof.loc[(g, 0), "words_per_sentence"] for g in GEN_ORDER]
    macros["wpsChangeLow"], macros["wpsChangeHigh"] = tex_num(min(wps), 1, sign=True), tex_num(max(wps), 1, sign=True)
    macros["wpsChangeOse"] = tex_num(ose_prof.loc[2, "words_per_sentence"] - ose_prof.loc[0, "words_per_sentence"], 1, sign=True)
    macros["rareRiseOse"] = pts(ose_prof.loc[2, "rare_5000_share"] - ose_prof.loc[0, "rare_5000_share"], sign=False)
    for g in GEN_ORDER:
        for k, lv in enumerate("EHG"):
            macros[f"prof{short[g]}Words{lv}"] = tex_num(prof.loc[(g, k), "word_count"], 0)
            macros[f"prof{short[g]}Wps{lv}"] = tex_num(prof.loc[(g, k), "words_per_sentence"], 1)
            macros[f"prof{short[g]}Rare{lv}"] = pct(prof.loc[(g, k), "rare_5000_share"])

    # 2. Sentence length against level on the held-out rows of three corpora.
    sets = {"eli_intended": (eli[eli["split"].eq("test")], "intended", ["question_id", "generator"]),
            "eli_perceived": (eli[test_p], "perceived", ["question_id"]),
            "ose": (ose[ose["split"].eq("test")], "intended", ["question_id"])}
    sent = {}
    for key, (df, target, by) in sets.items():
        y = df[target].to_numpy(float)
        sent[key] = {"n": int(len(df))}
        for col in ("words_per_sentence", "flesch_kincaid", "word_count"):
            x = df[col].to_numpy(float)
            sent[key][col] = {"rho": rho(x, y), "rho_ci95": rho_ci(df["question_id"], x, y, b, seed)}
            if target == "intended":
                sent[key][col]["strict_order"], sent[key][col]["groups"] = strict_order(df, col, by)
    (args.out / "sentence_length.json").write_text(json.dumps(sent, indent=2) + "\n")
    tag = {"eli_intended": "G", "eli_perceived": "P", "ose": "OSE"}
    for key, t in tag.items():
        for col, tg in (("words_per_sentence", "Wps"), ("flesch_kincaid", "FK"), ("word_count", "WC")):
            v = sent[key][col]
            macros[f"rho{tg}{t}"] = corr(v["rho"])
            macros[f"rho{tg}{t}CI"] = interval(v["rho_ci95"], corr)
            if "strict_order" in v:
                macros[f"order{tg}{t}"] = pct(v["strict_order"])

    # 5 (first, the judge's columns are needed below). Llama-3.1-8B judge.
    joined = judge_join(eli[eli["perceived"].notna()], args.judge)
    jtrain = joined[joined["split"].eq("train") & joined["row_id"].notna()]
    jtest = joined[joined["split"].eq("test")]
    if jtest["row_id"].isna().any():
        raise ValueError("Judge outputs do not cover every held-out human-labeled row")
    acc_cuts = ex.fit_thresholds(jtrain["expected_ordinal_score"], jtrain["perceived"].astype(int))
    yj = jtest["perceived"].to_numpy(int)
    sj = jtest["expected_ordinal_score"].to_numpy(float)
    direct_pred = jtest["judge_pred"].to_numpy(int)
    cal_pred = ex.apply_thresholds(sj, acc_cuts)[0]
    judge = {}
    for name, pred in (("direct", direct_pred), ("calibrated", cal_pred)):
        m = ex.metrics(pred, yj, sj)
        m.update(ex.cluster_ci(jtest["question_id"], pred, yj, b, seed))
        m["predicted_share"] = (np.bincount(pred, minlength=3) / len(pred)).tolist()
        judge[name] = m
    # Paired comparison with the full feature model on identical rows.
    idx = pd.Series(np.arange(len(eli)), index=eli["id"]).loc[jtest["id"]].to_numpy()
    full_pred = scores["m4_add_terminology"][0][idx]
    judge["calibrated_minus_full_model"] = ex.paired_delta(jtest["question_id"], yj, full_pred, cal_pred, b, seed)
    judge["train_rows_for_cutoffs"] = int(len(jtrain))
    judge["cutoffs"] = [float(c) for c in acc_cuts[1]]
    (args.out / "judge_llama_metrics.json").write_text(json.dumps(judge, indent=2) + "\n")
    d, c = judge["direct"], judge["calibrated"]
    macros.update(judgeDirectAcc=pct(d["accuracy"]), judgeDirectFone=corr(d["macro_f1"], 3),
                  judgeRho=corr(d["spearman"], 3), judgeDirectShareH=tex_num(100 * d["predicted_share"][1], 0),
                  judgeCalAcc=pct(c["accuracy"]), judgeCalFone=corr(c["macro_f1"], 3),
                  judgeCalFoneCI=interval(c["macro_f1_ci95"], lambda v: corr(v, 3)),
                  judgeCalMAE=corr(c["ordinal_mae"], 3), judgeTrainRows=str(len(jtrain)),
                  judgeCalShareE=pct(c["predicted_share"][0]), judgeCalShareG=pct(c["predicted_share"][2]))
    delta = judge["calibrated_minus_full_model"]
    macros["judgeMinusFullFone"] = corr(delta["macro_f1_delta"], 3)
    macros["judgeMinusFullFoneCI"] = interval(delta["macro_f1_delta_ci95"], lambda v: corr(v, 3))

    # 3. Length-controlled rho of archived held-out scores, words per sentence and both judges.
    pred_arch = pd.read_csv(args.archived / "predictions.csv.gz")
    pa = pred_arch.query("split == 'test' and target == 'perceived'")
    wide = pa.pivot(index="id", columns="measure", values="score")
    y = pa.groupby("id")["observed"].first().loc[wide.index].to_numpy(float)
    z = wide["m0_word_count"].to_numpy(float)
    groups = pa.groupby("id")["question_id"].first().loc[wide.index].to_numpy()
    jt = jtest.set_index("id").loc[wide.index]
    smol = pd.read_csv(args.smollm2).set_index("row_id")["expected_ordinal_score"]
    cols = {m: wide[m].to_numpy(float) for m in wide.columns if np.ptp(wide[m].to_numpy(float)) > 0}
    cols["words_per_sentence"] = eli.set_index("id").loc[wide.index, "words_per_sentence"].to_numpy(float)
    cols["judge_llama"] = jt["expected_ordinal_score"].to_numpy(float)
    cols["judge_smollm2"] = smol.loc[jt["judge_row"]].to_numpy(float)
    others = [m for m in cols if m != "m0_word_count"]
    boot = {m: [] for m in others}
    for i in draws(groups, b, seed):
        for m in others:
            boot[m].append(partial_rho(cols[m][i], y[i], z[i]))
    boot = {m: np.array(v) for m, v in boot.items()}
    lc = pd.DataFrame([{"measure": m, "rho": rho(x, y),
                        "rho_controlling_word_count": None if m == "m0_word_count" else partial_rho(x, y, z),
                        "rho_controlling_word_count_ci95": None if m == "m0_word_count" else
                        [float(v) for v in np.quantile(boot[m], [.025, .975])]} for m, x in cols.items()])
    lc.to_csv(args.out / "length_controlled_rho.csv", index=False)
    paired = {f"judge_llama_minus_{m}": [float(v) for v in np.quantile(boot["judge_llama"] - boot[m], [.025, .975])]
              for m in ("flesch_kincaid", "m4_add_terminology", "m4_formulas")}
    (args.out / "length_controlled_rho_paired.json").write_text(json.dumps(paired, indent=2) + "\n")
    macros["rhoLenJudgeMinusFKCI"] = interval(paired["judge_llama_minus_flesch_kincaid"], corr)
    macros["rhoLenJudgeMinusMfullCI"] = interval(paired["judge_llama_minus_m4_add_terminology"], corr)
    macros["rhoJudgeWithWC"] = corr(rho(cols["judge_llama"], z))
    get = lc.set_index("measure")["rho_controlling_word_count"]
    ci = lc.set_index("measure")["rho_controlling_word_count_ci95"]
    for measure, tg in (("flesch_kincaid", "FK"), ("dale_chall", "DC"), ("ari", "ARI"), ("smog", "SMOG"),
                       ("term_density", "Term"), ("undefined_term_density", "Undef"),
                       ("m4_formulas", "Mformulas"), ("m4_add_terminology", "Mfull"),
                       ("judge_llama", "Judge"), ("judge_smollm2", "Smol"), ("words_per_sentence", "Wps")):
        macros[f"rhoLen{tg}"] = corr(get[measure])
    for measure, tg in (("judge_llama", "Judge"), ("flesch_kincaid", "FK"), ("m4_add_terminology", "Mfull")):
        macros[f"rhoLen{tg}CI"] = interval(ci[measure], corr)
    m1 = ["flesch_reading_ease", "flesch_kincaid", "dale_chall", "smog", "coleman_liau", "ari"]
    macros["rhoLenFormulasLow"], macros["rhoLenFormulasHigh"] = corr(get[m1].min()), corr(get[m1].max())

    # 4. Proportion-matched versus accuracy-maximizing calibration on the held-out GPT-4 rows.
    train_p = (eli["split"].eq("train") & eli["perceived"].notna()).to_numpy()
    ytr = eli.loc[train_p, "perceived"].to_numpy(int)
    for k, lv in enumerate("EHG"):
        macros[f"trainShare{lv}"] = pct(np.mean(ytr == k))
    tp = test_p.to_numpy()
    test_rows = eli[test_p]
    calib = []
    names = ["m0_word_count", "flesch_reading_ease", "flesch_kincaid", "dale_chall", "smog", "coleman_liau", "ari",
             "term_density", "m4_formulas", "m4_add_linguistic", "m4_add_terminology"]
    for name in names:
        pred_acc, score = scores[name]
        cuts = proportion_cutoffs(score[train_p], ytr)
        for rule, pred in (("accuracy_max", pred_acc[tp]), ("proportion_matched", apply_cutoffs(score[tp], cuts))):
            calib.append({"measure": name, "rule": rule,
                          **success_stats(test_rows["question_id"], test_rows["intended"], test_rows["perceived"],
                                          pred, b, seed)})
    jsel = jtest.set_index("id").loc[test_rows["id"]]
    jcuts = proportion_cutoffs(jtrain["expected_ordinal_score"], jtrain["perceived"].astype(int))
    for rule, pred in (("direct", jsel["judge_pred"].to_numpy(int)),
                       ("accuracy_max", ex.apply_thresholds(jsel["expected_ordinal_score"], acc_cuts)[0]),
                       ("proportion_matched", apply_cutoffs(jsel["expected_ordinal_score"], jcuts))):
        calib.append({"measure": "judge_llama", "rule": rule,
                      **success_stats(test_rows["question_id"], test_rows["intended"], test_rows["perceived"],
                                      pred, b, seed)})
    cal = pd.DataFrame(calib)
    cal.to_csv(args.out / "proportional_calibration.csv", index=False)
    pick = cal.set_index(["measure", "rule"])
    human = cal.iloc[0]
    macros["humanElemRate"] = pct(human["human_elementary_rate"])
    macros["humanSuccess"] = pct(human["human_success"])
    for name, tg in (("m0_word_count", "WC"), ("flesch_kincaid", "FK"), ("dale_chall", "DC"), ("smog", "SMOG"),
                    ("flesch_reading_ease", "FRE"), ("coleman_liau", "CL"), ("ari", "ARI"),
                    ("term_density", "Term"), ("m4_add_terminology", "Mfull"), ("judge_llama", "Judge")):
        for rule, r in (("proportion_matched", "Prop"), ("accuracy_max", "Acc")):
            row = pick.loc[(name, rule)]
            macros[f"elem{r}{tg}"] = pct(row["predicted_elementary_rate"])
            macros[f"succ{r}{tg}"] = pts(row["success_minus_human"])
            macros[f"succ{r}{tg}CI"] = interval(row["success_minus_human_ci95"], lambda v: pts(v, sign=False))
    formulas = ["flesch_reading_ease", "flesch_kincaid", "dale_chall", "smog", "coleman_liau", "ari"]
    props = [pick.loc[(f, "proportion_matched"), "predicted_elementary_rate"] for f in formulas]
    macros["elemPropFormulasLow"], macros["elemPropFormulasHigh"] = pct(min(props)), pct(max(props))
    succ = [pick.loc[(f, "proportion_matched"), "success_minus_human"] for f in formulas]
    macros["succPropFormulasLow"], macros["succPropFormulasHigh"] = pts(min(succ)), pts(max(succ))
    macros["succPropFormulasAbs"] = pts(max(abs(v) for v in succ), sign=False)
    acc = [pick.loc[(f, "accuracy_max"), "success_minus_human"] for f in formulas]
    macros["succAccFormulasAbsLow"], macros["succAccFormulasAbsHigh"] = pts(-max(acc), False), pts(-min(acc), False)
    # The paper's wording depends on these patterns; stop rather than print a sentence the numbers no longer support.
    cis = {(f, rule): pick.loc[(f, rule), "success_minus_human_ci95"] for f in formulas for rule in ("accuracy_max", "proportion_matched")}
    checks = {"formulas understate success under accuracy-maximizing cutoffs": all(cis[(f, "accuracy_max")][1] < 0 for f in formulas),
              "formula intervals include zero under matched shares": all(cis[(f, "proportion_matched")][0] < 0 < cis[(f, "proportion_matched")][1] for f in formulas),
              "word count overstates success under matched shares": pick.loc[("m0_word_count", "proportion_matched"), "success_minus_human_ci95"][0] > 0,
              "Llama judge overstates success under matched shares": pick.loc[("judge_llama", "proportion_matched"), "success_minus_human_ci95"][0] > 0}
    failed = [k for k, ok in checks.items() if not ok]
    if failed:
        raise SystemExit("Paper wording no longer supported: " + "; ".join(failed))

    # 6. Supporting statistics for numbers the paper's text cites, from the archived outputs.
    nb = ARCHIVE_BOOTSTRAP
    arch = pd.read_csv(args.archived / "metrics.csv")
    perc = arch.query("split == 'test' and target == 'perceived'").set_index("measure")
    inte = arch.query("split == 'test' and target == 'intended'").set_index("measure")
    pred_w = pa.pivot(index="id", columns="measure", values="predicted").loc[wide.index]
    yi = y.astype(int)
    support = {}
    d = ex.paired_delta(groups, yi, pred_w["m0_word_count"].to_numpy(int),
                        pred_w["m4_add_terminology"].to_numpy(int), nb, seed)
    support["full_minus_word_count"] = d
    macros["fullMinusWCFone"] = corr(d["macro_f1_delta"], 3)
    macros["fullMinusWCFoneCI"] = interval(d["macro_f1_delta_ci95"], lambda v: corr(v, 3))
    domain = pa.groupby("id")["domain"].first().loc[wide.index].to_numpy()
    for dom, tg in (("STEM", "Stem"), ("non-STEM", "NonStem")):
        k = domain == dom
        d = ex.paired_delta(groups[k], yi[k], pred_w["m4_add_linguistic"].to_numpy(int)[k],
                            pred_w["m4_add_terminology"].to_numpy(int)[k], nb, seed)
        support[f"terminology_gain_{dom}"] = d
        macros[f"termGain{tg}"] = corr(d["macro_f1_delta"], 3)
        macros[f"termGain{tg}CI"] = interval(d["macro_f1_delta_ci95"], lambda v: corr(v, 3))
    cp = pd.read_csv(args.control_archived / "predictions.csv").query("split == 'test' and target == 'intended'")
    cw = cp.pivot(index="id", columns="measure", values="predicted")
    cmeta = cp.groupby("id")[["question_id", "observed"]].first().loc[cw.index]
    d = ex.paired_delta(cmeta["question_id"].to_numpy(), cmeta["observed"].to_numpy(int),
                        cw["m4_formulas"].to_numpy(int), cw["m4_add_terminology"].to_numpy(int), nb, seed)
    support["control_full_minus_formulas"] = d
    macros["oseFullMinusFormulasFone"] = corr(d["macro_f1_delta"], 3)
    macros["oseFullMinusFormulasFoneCI"] = interval(d["macro_f1_delta_ci95"], lambda v: corr(v, 3))
    two = perc.drop(index="m0_majority")["two_level_error_rate"]
    smol_conf = json.loads((ROOT / "judge_results/judge_metrics.json").read_text())["perceived"]["confusion_gold_rows_pred_columns"]
    smol_two = (smol_conf[0][2] + smol_conf[2][0]) / sum(map(sum, smol_conf))
    macros.update(twoLevelMax=pct(two.max()), twoLevelSmol=pct(smol_two),
                  oneLevelFull=pct(perc.loc["m4_add_terminology", "one_level_error_rate"]),
                  twoLevelIntWC=pct(inte.loc["m0_word_count", "two_level_error_rate"]),
                  twoLevelIntFull=pct(inte.loc["m4_add_terminology", "two_level_error_rate"]),
                  twoLevelIntFormulas=pct(inte.loc["m4_formulas", "two_level_error_rate"]),
                  wpsCellMin=tex_num(prof["words_per_sentence"].min(), 1),
                  wpsCellMax=tex_num(prof["words_per_sentence"].max(), 1))
    order = pd.read_csv(args.archived / "ordering.csv").query("split == 'test' and measure == 'm4_add_terminology'")
    order = order.set_index("generator")["strict_order_rate"]
    macros.update(orderFullMin=pct(order.min()), orderFullMax=pct(order.max()))
    dev = arch.query("split == 'dev' and target == 'perceived' and measure == 'defined_term_ratio'").iloc[0]
    dev_conf = np.array(json.loads(dev["confusion"]))
    macros["definedDevFone"] = corr(dev["macro_f1"], 3)
    preds_dev = pd.read_csv(args.archived / "predictions.csv.gz").query(
        "split == 'dev' and target == 'perceived' and measure == 'm4_add_terminology'")
    hs = preds_dev[preds_dev["observed"] == 1]
    macros.update(hsDevAboveOne=str(int((hs["score"] > 1).sum())), hsDev=str(len(hs)))
    rank = pd.read_csv(args.archived / "ranking.csv").query("split == 'test'")
    leaders = {}
    for scope in ("all_models", "perceived_calibrated_all_models"):
        piv = rank[rank["scope"] == scope].pivot(index="measure", columns="generator", values="success")
        leaders[scope] = piv.idxmax(axis=1).to_dict()
        if scope == "perceived_calibrated_all_models":
            full = piv.loc["m4_add_terminology"].sort_values(ascending=False)
            support["full_model_perceived_calibrated_order"] = full.round(4).to_dict()
            macros["percCalGapGptQwen"] = pts(full["GPT-4"] - full["Qwen-2.5"], sign=False)
    support["rank_leaders"] = leaders
    cm = pd.read_csv(args.control_archived / "metrics.csv").query("split == 'test' and target == 'intended'").set_index("measure")
    macros.update(fkFoneOse=corr(cm.loc["flesch_kincaid", "macro_f1"], 3), fkFoneEliInt=corr(inte.loc["flesch_kincaid", "macro_f1"], 3))
    elem_acc = {f: pick.loc[(f, "accuracy_max"), "elementary_minus_human_ci95"] for f in formulas}
    macros["elemAccSignificant"] = str(sum(ci[1] < 0 for ci in elem_acc.values()))
    (args.out / "supporting_statistics.json").write_text(json.dumps(support, indent=2, default=float) + "\n")
    checks = {
        "every feature measure makes at most 2% two-level errors on the perceived target": two.max() <= .02,
        "the SmolLM2 judge makes over 10% two-level errors": smol_two > .10,
        "full-model ordering is lowest for DeepSeek and highest for Llama":
            order.idxmin() == "R1-Distilled-Llama" and order.idxmax() == "Llama-3.2",
        "the defined-term ratio predicts only high school on dev": dev_conf[:, [0, 2]].sum() == 0,
        "Flesch-Kincaid orders all OneStopEnglish triples but fewer than 60% of generator triples":
            sent["ose"]["flesch_kincaid"]["strict_order"] == 1 and sent["eli_intended"]["flesch_kincaid"]["strict_order"] < .6,
        "Flesch-Kincaid macro-F1 is lower on OneStopEnglish than on ELI-Why intended":
            cm.loc["flesch_kincaid", "macro_f1"] < inte.loc["flesch_kincaid", "macro_f1"],
        "Flesch-Kincaid, Coleman-Liau and ARI rank Qwen first; the other formulas, word count, term density "
        "and the logistic models rank Llama first":
            all(leaders["all_models"][m] == "Qwen-2.5" for m in ("flesch_kincaid", "coleman_liau", "ari"))
            and all(leaders["all_models"][m] == "Llama-3.2" for m in (
                "flesch_reading_ease", "dale_chall", "smog", "m0_word_count", "term_density",
                "m4_formulas", "m4_add_linguistic", "m4_add_terminology")),
        "the full model's order is the same under perceived calibration":
            list(support["full_model_perceived_calibrated_order"]) == ["Llama-3.2", "GPT-4", "Qwen-2.5", "R1-Distilled-Llama"],
        "the terminology gain intervals include zero in both domains":
            all(support[f"terminology_gain_{dom}"]["macro_f1_delta_ci95"][0] <= 0 for dom in ("STEM", "non-STEM")),
    }
    failed = [k for k, ok in checks.items() if not ok]
    if failed:
        raise SystemExit("Paper wording no longer supported: " + "; ".join(failed))

    lines = ["% Generated by robustness_analyses.py; do not edit by hand."]
    lines += [f"\\newcommand{{\\rob{k[0].upper() + k[1:]}}}{{{v}}}" for k, v in sorted(macros.items())]
    (ROOT / "paper/robustness_generated.tex").write_text("\n".join(lines) + "\n")
    print(json.dumps({"judge_calibrated_macro_f1": c["macro_f1"], "words_per_sentence_rho": {k: sent[k]["words_per_sentence"]["rho"] for k in sent}}, indent=1))


if __name__ == "__main__":
    main()
