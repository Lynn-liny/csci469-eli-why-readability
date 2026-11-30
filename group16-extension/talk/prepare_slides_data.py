"""Build presentation values directly from the experiment outputs."""
import csv
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
PROJECT = BASE.parent
MAIN = PROJECT / "main_results"
CONTROL = PROJECT / "control_results"
JUDGE = PROJECT / "judge_results"
M0 = "m0_majority"
WC = "m0_word_count"
FK = "flesch_kincaid"
FORM = "m4_formulas"
LING = "m4_add_linguistic"
TERM = "m4_add_terminology"
FAMILIES = (M0, WC, FK, FORM, LING, TERM)
NAMES = {
    M0: "Majority baseline",
    WC: "Word count",
    FK: "Flesch–Kincaid",
    FORM: "Formula model",
    LING: "Add linguistic features",
    TERM: "Add terminology",
}


def get_rows(folder, stem, **expected):
    with (folder / f"{stem}.csv").open(newline="") as fp:
        return [r for r in csv.DictReader(fp) if all(r.get(k) == v for k, v in expected.items())]


def f(row, name):
    return float(row[name])


def pct(v):
    return f"{(100 * float(v)):.1f}%"


def score(v):
    return f"{float(v):.3f}"


def ppts(v):
    return f"{100 * float(v):+.1f} pts"


perceived = {r["measure"]: r for r in get_rows(MAIN, "metrics", split="test", target="perceived")}
intended = {r["measure"]: r for r in get_rows(MAIN, "metrics", split="test", target="intended")}
news = {r["measure"]: r for r in get_rows(CONTROL, "metrics", split="test", target="intended")}
assert perceived[M0]["n"] == "360" and intended[M0]["n"] == "4320" and news[M0]["n"] == "171"
assert all(family in perceived and family in intended and family in news for family in FAMILIES)
primary = {m: f(perceived[m], "macro_f1") for m in FAMILIES}
best_shown = max(primary, key=primary.get)
overall_best = max(perceived, key=lambda m: f(perceived[m], "macro_f1"))
pair_ci = get_rows(MAIN, "ablation_deltas", split="test", target="perceived")
term_effect = primary[TERM] - primary[LING]
ling_effect = primary[LING] - primary[FORM]
main_title = "The full model led on test macro-F1" if best_shown == TERM else "Human-perceived level prediction"
if overall_best == WC:
    main_title = "Word count was competitive on human labels"
main_note = "The largest macro-F1 among all scored measures was " + score(perceived[overall_best]["macro_f1"]) + " (" + NAMES.get(overall_best, overall_best.replace("_", " ")) + "). "
main_note += f"Adding linguistic features changed test macro-F1 by {ling_effect:+.3f} and adding terminology changed it by {term_effect:+.3f}."
if pair_ci:
    ci_notes = [f"{r['added']}: [{float(lo):+.3f}, {float(hi):+.3f}]" for r in pair_ci for lo, hi in [json.loads(r["macro_f1_delta_ci95"])]]
    main_note += " Paired question-bootstrap 95% intervals are " + ", ".join(ci_notes) + "."
paired_uncertain = bool(pair_ci) and all(lo <= 0 <= hi for lo, hi in (json.loads(r["macro_f1_delta_ci95"]) for r in pair_ci))
ci = json.loads(perceived[best_shown]["macro_f1_ci95"])

ranking_measures = (FK, FORM, TERM)
rs = get_rows(MAIN, "ranking", split="test", scope="all_models")
gen_names = list(dict.fromkeys(r["generator"] for r in rs))
shown_names = {
    "GPT-4": "GPT-4",
    "Llama-3.2": "Llama 3.2",
    "Qwen-2.5": "Qwen 2.5",
    "R1-Distilled-Llama": "DeepSeek-R1 Distill",
}
ranks = {m: {r["generator"]: f(r, "success") for r in rs if r["measure"] == m} for m in ranking_measures}
assert len(gen_names) == 4 and all(len(r) == 4 for r in ranks.values())
best_gen = {m: max(ranks[m], key=ranks[m].get) for m in ranking_measures}
changed = len(set(best_gen.values())) > 1
ordered_rows = get_rows(MAIN, "ordering", split="test", measure=TERM)
strict = sum(f(r, "strict_order_rate") * int(r["n_complete"]) for r in ordered_rows) / sum(int(r["n_complete"]) for r in ordered_rows)
taus = get_rows(MAIN, "ranking_agreement", split="test")
tau = next((r["kendall_tau_b"] for r in taus if {r["measure_a"], r["measure_b"]} == {FK, TERM}), "")
rank_note = f"Flesch–Kincaid vs. full model ranking agreement (Kendall τb) = {float(tau):.2f}." if tau else "Kendall rank agreement is undefined for this pair."
cal = get_rows(MAIN, "elementary_calibration", split="test", measure=FK)
claim = f"The formula-only model scored {score(primary[FORM])} macro-F1. The full model scored {score(primary[TERM])}."
if cal:
    c = cal[0]
    claim = f"Flesch–Kincaid rated {pct(c['predicted_elementary_rate'])} of Elementary requests at that level vs. {pct(c['human_elementary_rate'])} for readers, the opposite of our prediction."
    main_note += f" Among {c['n_requested_elementary']} requested Elementary outputs, the Flesch–Kincaid predicted minus human rate was {ppts(c['predicted_minus_human_rate'])}."
judge_note = ""
if (JUDGE / "judge_metrics.json").is_file():
    judge = json.loads((JUDGE / "judge_metrics.json").read_text())
    assert judge["n"] == int(perceived[M0]["n"])
    judge_note = f"Fixed SmolLM2-360M judge scored {score(judge['perceived']['macro_f1'])} macro-F1. It is a comparator, not an upper bound."
news_order = get_rows(CONTROL, "ordering", split="test", measure=FK)
news_trios = sum(int(row["n_complete"]) for row in news_order)
news_ordered = round(sum(float(row["strict_order_rate"]) * int(row["n_complete"]) for row in news_order))
news_line = f"News sample has {int(news[M0]['n'])} versions of {int(news[M0]['n'])//3} source articles. Readability thresholds and models are fit separately for each corpus."
payload = {
    "main": {
        "n": perceived[M0]["n"], "title": main_title,
        "rows": [[NAMES[m], pct(perceived[m]["accuracy"]), score(perceived[m]["macro_f1"]), f"{f(perceived[m], 'ordinal_mae'):.2f}"] for m in FAMILIES],
        "highlight": [FAMILIES.index(best_shown) + 1],
        "callNumber": score(primary[best_shown]), "callTitle": "Best macro-F1 shown",
        "callText": NAMES[best_shown] + f"\n95% CI {ci[0]:.3f} to {ci[1]:.3f}",
        "qualification": "The paired 95% intervals for both feature additions include zero." if paired_uncertain else "",
        "note": main_note,
    },
    "intended": {
        "n": f"{int(intended[M0]['n']):,}",
        "title": "The winning generator depends on the metric" if changed else "Measures disagree on intended-level hit rates",
        "headers": ["Generator", "Flesch–Kincaid", "Formula model", "Full model"],
        "rows": [[shown_names.get(g, g), *[pct(ranks[m][g]) for m in ranking_measures]] for g in gen_names],
        "callNumber": pct(strict), "callTitle": "Full-model strict ordering",
        "highlightCells": [[gen_names.index(best_gen[m])+1, j+1] for j, m in enumerate(ranking_measures)],
        "callText": f"Share of {sum(int(r['n_complete']) for r in ordered_rows):,} question–generator triples with scores rising across all three levels.",
        "note": rank_note,
    },
    "control": {
        "rows": [[label, score(news[m]["macro_f1"]), score(intended[m]["macro_f1"])]
                  for m, label in ((FK, "Flesch–Kincaid"), (TERM, "Full feature model"))],
        "note": news_line,
        "callText": f"Flesch–Kincaid ordered {news_ordered}/{news_trios} news triplets correctly. Genre and label differences limit the comparison.",
    },
    "closing": {
        "title": "Judge readability against reader labels",
        "points": [
            ["Elementary", claim],
            ["Coverage", "The released reader labels cover only GPT-4, so they cannot validate a ranking across all four generators."],
            ["Next test", "Add blind human labels across generators and double-rate a shared sample."],
        ],
        "judge": judge_note,
    },
}

out = BASE / "slides_data.json"
out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
print(out)
