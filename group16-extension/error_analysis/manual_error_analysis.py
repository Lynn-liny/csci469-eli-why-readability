#!/usr/bin/env python3
"""Manual error analysis of the full feature model on the development split.

Rebuilds the review sheet (text and annotator justifications) for every
development error of ``m4_add_terminology`` on the human-perceived target,
checks it against ``manual_codes_dev.csv``, and writes the summary used in
the paper (``summary.json`` and ``../paper/table_errors.tex``).

Only development rows are read. Test predictions are never opened here.

    python error_analysis/manual_error_analysis.py \
        --perceived data/eli_why_perceived_raw.jsonl [--sheet local_runs/error_sheet.csv]

The sheet contains published labels and justifications. Do not give it to
anyone who still has to complete the blind 100-item annotation.
"""

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
LEVELS = ["Elementary", "High School", "Graduate"]
MODEL = "m4_add_terminology"
CODES = {
    "T": ("under", "Named technical terms or theories"),
    "V": ("under", "Academic register, not domain terms"),
    "C": ("under", "Conceptual load without specific terms"),
    "P": ("over", "Plain wording on a familiar topic"),
    "L": ("over", "Long but plain"),
    "S": ("over", "Explicit enumeration or steps"),
    "B": ("over", "Terms glossed or scaffolded inline"),
    "H": ("over", "Dense but rated High School"),
    "D": ("either", "Label not supported by the text"),
}


def qid(question):
    return "eli-" + hashlib.sha256(question.encode("utf-8")).hexdigest()


def build_sheet(perceived_path):
    pred = pd.read_csv(ROOT / "main_results/predictions.csv.gz")
    dev = pred[(pred.split == "dev") & (pred.target == "perceived")]
    wide = dev.pivot_table(index="id", columns="measure", values="predicted", aggfunc="first")
    model = dev[dev.measure == MODEL].set_index("id")
    errors = model[model.observed != model.predicted]
    source = {}
    with open(perceived_path, encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            source[f"{qid(row['Question'])}:GPT4:{row['Intended Educational Background']}"] = row
    rows = []
    for rid, e in errors.sort_values(["observed", "predicted"], kind="stable").iterrows():
        raw = source[rid]
        if LEVELS[e.observed] != raw["Perceived Educational Background"]:
            raise ValueError(f"Label mismatch for {rid}")
        rows.append(dict(
            id=rid, domain=e.domain, question=raw["Question"], intended=raw["Intended Educational Background"],
            perceived=LEVELS[e.observed], m4_pred=LEVELS[e.predicted], m4_score=round(float(e.score), 2),
            wc_pred=LEVELS[int(wide.loc[rid, "m0_word_count"])], fk_pred=LEVELS[int(wide.loc[rid, "flesch_kincaid"])],
            words=len(raw["Explanation"].split()), justifications=raw["Annotator Justifications"],
            text=raw["Explanation"]))
    sheet = pd.DataFrame(rows)
    sheet.insert(0, "item", range(1, len(sheet) + 1))
    return model, sheet


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--perceived", required=True, help="pinned eli_why_perceived_raw.jsonl")
    ap.add_argument("--sheet", help="optional path for the full review sheet with texts")
    args = ap.parse_args()

    model, sheet = build_sheet(args.perceived)
    codes = pd.read_csv(HERE / "manual_codes_dev.csv")
    if list(codes.id) != list(sheet.id):
        raise ValueError("manual_codes_dev.csv does not list the same errors in the same order")
    if not codes.code.isin(list(CODES)).all():
        raise ValueError("Unknown code in manual_codes_dev.csv")
    if args.sheet:
        sheet.merge(codes[["id", "code"]], on="id").to_csv(args.sheet, index=False)

    df = sheet.merge(codes[["id", "code"]], on="id")
    rank = {lvl: i for i, lvl in enumerate(LEVELS)}
    df["direction"] = ["over" if rank[p] > rank[o] else "under" for p, o in zip(df.m4_pred, df.perceived)]
    shared = int(((df.wc_pred != df.perceived) & (df.fk_pred != df.perceived)).sum())
    grad = model[model.observed == 2]
    summary = dict(
        model=MODEL, split="dev", target="perceived", errors=len(df),
        direction=df.direction.value_counts().to_dict(),
        pairs={f"{o} -> {p}": int(n) for (o, p), n in df.groupby(["perceived", "m4_pred"]).size().items()},
        codes={c: {d: int(n) for d, n in g.direction.value_counts().items()} for c, g in df.groupby("code")},
        also_wrong_for_word_count_and_flesch_kincaid=shared,
        perceived_elementary_errors_by_intended=df[df.perceived == "Elementary"].intended.value_counts().to_dict(),
        perceived_graduate_errors_by_intended=df[df.perceived == "Graduate"].intended.value_counts().to_dict(),
        mean_expected_class_by_perceived={LEVELS[k]: round(float(v), 3) for k, v in model.groupby("observed").score.mean().items()},
        graduate_gold=int(len(grad)), graduate_predicted=int((model.predicted == 2).sum()),
        graduate_gold_expected_class_over_1=int((grad.score > 1.0).sum()),
        coding_status="AI-drafted first pass; see README for review status",
    )
    (HERE / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")

    lines = [r"\begin{table}[htbp]", r"\centering\small", r"\begin{tabular}{llr}", r"\toprule",
             r"Direction & Primary code & $n$ \\", r"\midrule"]
    for direction, label in (("under", "Under-call"), ("over", "Over-call")):
        sub = df[df.direction == direction]
        counts = sub.code.value_counts()
        for i, (code, n) in enumerate(counts.items()):
            lines.append(f"{label if i == 0 else ''} & {CODES[code][1]} & {n} \\\\")
        lines.append(r"\midrule" if direction == "under" else r"\bottomrule")
    lines += [r"\end{tabular}",
              r"\caption{Primary codes for all 100 development errors of the full feature model on the perceived target. "
              r"Under-call: predicted level below the published majority.}",
              r"\label{tab:errors}", r"\end{table}"]
    (ROOT / "paper/table_errors.tex").write_text("\n".join(lines) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
