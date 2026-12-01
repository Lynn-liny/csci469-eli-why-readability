"""Registry of all measures and the code that scores every text of every corpus.

Run: python measures.py   (writes outputs/scores/<corpus>.jsonl)

MEASURES[name] = (version, higher_means_easier, kind)
  kind "score":      one number per text; levels come from train-fitted cutoffs
  kind "classifier": a level per text (column "<name>:pred") and an expected
                     level as its score
Measures fit on a train split (M3 term inventories, M4 models) have one
column per label target: "<name>|perceived" (fit on P-train; for M4 with the
perceived labels) and "<name>|intended" (fit on the train split of the
text's own corpus with intended labels). On G rows, "<name>|perceived" is the
P-train inventory or model applied to G texts; it is used for the
human-calibrated generator ranking, whose cutoffs come from P-train.
"""

import hashlib
import json
import math
from pathlib import Path

import corpora
import m3_terminology
import m4_learned
from m0_word_count import word_count as _word_count_row
from m1_ari import automated_readability_index
from m1_dale_chall import dale_chall, easy_words
from m1_flesch_kincaid import grade_level
from m1_flesch_reading_ease import reading_ease
from m1_smog_coleman_liau import coleman_liau, smog
from m2_features import FEATURES, PARSE_FEATURES, parse_features

ROOT = Path(__file__).resolve().parent
SCORES = ROOT / "outputs" / "scores"
CACHE = ROOT / "data" / "cache" / "text_features_v2.json"

M1 = ("flesch_kincaid", "flesch_reading_ease", "ari", "dale_chall", "smog", "coleman_liau")
M2 = tuple(FEATURES)
M3 = tuple(m3_terminology.SCORES)
LEARNED = ("m4_logreg", "m4_logreg_len", "unigram_lm")

MEASURES = {
    "word_count": ("M0", False, "score"),
    "flesch_kincaid": ("M1", False, "score"),
    "flesch_reading_ease": ("M1", True, "score"),
    "ari": ("M1", False, "score"),
    "dale_chall": ("M1", False, "score"),
    "smog": ("M1", False, "score"),
    "coleman_liau": ("M1", False, "score"),
    **{name: ("M2", easier, "score") for name, (_, easier) in FEATURES.items()},
    **{name: ("M3", easier, "score") for name, easier in m3_terminology.SCORES.items()},
    "m4_logreg": ("M4", False, "classifier"),
    "m4_logreg_len": ("M4", False, "classifier"),
    "unigram_lm": ("M4", False, "score"),
    "llm_judge": ("LLM", False, "classifier"),
    # The same judge used as a score: its expected level with train-fitted
    # cutoffs, like every other score measure (needs judge outputs on train).
    "llm_judge_cal": ("LLM", False, "score"),
}
TARGETS = ("perceived", "intended")


def _text_measures(text):
    values = {
        "word_count": _word_count_row({"Explanation": text}),
        "flesch_kincaid": grade_level(text),
        "flesch_reading_ease": reading_ease(text),
        "ari": automated_readability_index(text),
        "dale_chall": dale_chall(text, easy_words()),
        "smog": smog(text),
        "coleman_liau": coleman_liau(text),
    }
    for name, (fn, _) in FEATURES.items():
        if name not in PARSE_FEATURES:
            values[name] = fn(text)
    return values


def _key(text):
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def text_features(texts):
    """{text: {measure: value}} for M0-M2, cached on disk by text hash."""
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    todo = [t for t in dict.fromkeys(texts) if _key(t) not in cache]
    if todo:
        parsed = parse_features(todo)
        for i, text in enumerate(todo, 1):
            values = _text_measures(text)
            values["parse_depth"], values["clauses_per_sentence"] = parsed[text]
            cache[_key(text)] = values
            if i % 2000 == 0:
                print(f"  text features {i}/{len(todo)}", flush=True)
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        CACHE.write_text(json.dumps(cache))
    return {t: cache[_key(t)] for t in texts}


def _split(rows, name):
    return [r for r in rows if r["split"] == name]


def llm_outputs():
    """{row id: judge record} from outputs/llm_judge/*.jsonl (may be partial)."""
    found = {}
    for path in sorted((ROOT / "outputs" / "llm_judge").glob("*.jsonl")):
        for line in path.read_text().splitlines():
            if line.strip():
                record = json.loads(line)
                found[record["id"]] = record
    return found


def score_all(verbose=True):
    """Every measure for every row. Returns (corpora rows, {id: {column: value}}, info)."""
    corpus, splits, provenance = corpora.load_all()
    every = [r for rows in corpus.values() for r in rows]
    if verbose:
        print(f"Scoring {len(every)} texts", flush=True)
    base = text_features([r["text"] for r in every])
    table = {r["id"]: dict(base[r["text"]]) for r in every}
    info = {"provenance": provenance}

    # M3: each corpus uses its own train inventory ("|intended" columns, and
    # "|perceived" on P). G texts also get P-train-inventory scores
    # ("|perceived"), for the human-calibrated generator ranking.
    g, p, ose = corpus["G"], corpus["P"], corpus["OSE"]
    info["m3_inventory_size"], info["m3_top_terms"] = {}, {}
    jobs = (("P", p, _split(p, "dev") + _split(p, "test") + g, ("perceived", "intended")),
            ("G", g, _split(g, "dev") + _split(g, "test"), ("intended",)),
            ("OSE", ose, _split(ose, "dev") + _split(ose, "test"), ("intended",)))
    for source, rows, others, targets in jobs:
        scores, inventory = m3_terminology.score_splits(_split(rows, "train"), others)
        for rid, values in scores.items():
            own = rid.startswith(source + "-")
            for name, value in values.items():
                if name in M3:
                    for target in (targets if own else ("perceived",)):
                        table[rid][f"{name}|{target}"] = value
                elif own:
                    table[rid][name] = value
        info["m3_inventory_size"][source] = len(inventory)
        info["m3_top_terms"][source] = [[" ".join(t), round(v, 1)] for t, v in
                                        sorted(inventory.items(), key=lambda kv: -kv[1])[:60]]
    if verbose:
        print("  M3 done", flush=True)

    # M4: per (training corpus, target); P-perceived models are also applied to G.
    for r in every:
        table[r["id"]]["log_word_count"] = math.log(table[r["id"]]["word_count"])
    jobs = [("P", "perceived", ("P", "G")), ("P", "intended", ("P",)),
            ("G", "intended", ("G",)), ("OSE", "intended", ("OSE",))]
    info["m4"] = {}
    for source, target, apply_to in jobs:
        train, dev = _split(corpus[source], "train"), _split(corpus[source], "dev")
        rows = [r for name in apply_to for r in corpus[name]]
        features = M1 + M2 + tuple(f"{n}|{target}" for n in M3)
        for name, names in (("m4_logreg", features), ("m4_logreg_len", features + ("log_word_count",))):
            predict, oof, fit_info = m4_learned.fit_logreg(train, dev, target, table, names)
            info["m4"][f"{name}|{source}-{target}"] = fit_info
            probs = predict(rows)
            for r, p_row in zip(rows, probs):
                p_row = oof.get(r["id"], p_row)
                table[r["id"]][f"{name}|{target}"] = float(p_row @ [0, 1, 2])
                table[r["id"]][f"{name}|{target}:pred"] = int(p_row.argmax())
        others = [r for r in rows if not (r["corpus"] == source and r["split"] == "train")]
        lm = m4_learned.unigram_scores(train, others, target)
        for rid, value in lm.items():
            table[rid][f"unigram_lm|{target}"] = value
    if verbose:
        print("  M4 done", flush=True)

    # LLM judge (only for the texts it was run on).
    for rid, record in llm_outputs().items():
        if rid in table:
            table[rid]["llm_judge"] = record["score"]
            table[rid]["llm_judge:pred"] = record["prediction"]
            table[rid]["llm_judge:option_mass"] = record["option_mass"]
    return corpus, table, info


def column(name, target):
    """Column holding measure `name` when evaluated against `target`."""
    if name in LEARNED or name in M3:
        return f"{name}|{target}"
    if name == "llm_judge_cal":
        return "llm_judge"
    return name


def write_scores(corpus, table):
    SCORES.mkdir(parents=True, exist_ok=True)
    keep = ("id", "corpus", "split", "group", "generator", "domain", "discipline",
            "intended", "perceived")
    for name, rows in corpus.items():
        with (SCORES / f"{name}.jsonl").open("w", encoding="utf-8") as out:
            for r in rows:
                record = {k: r[k] for k in keep}
                record.update(table[r["id"]])
                out.write(json.dumps(record, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    c, t, i = score_all()
    write_scores(c, t)
    print(json.dumps({k: v for k, v in i.items() if k != "m4"}, indent=1)[:3000])
