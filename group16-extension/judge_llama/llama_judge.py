"""Re-run or spot-check the Llama-3.1-8B judge on this package's rows.

This script re-applies the frozen prompt that produced judge_predictions.csv, read from judge_run.json, with the same decoding to the rows
of data/eli_why_1200q.jsonl, matched by the row ID that judge.py uses.

    # re-score a few archived rows and compare with the archive (about 10 s per text on 4 cores)
    python judge_llama/llama_judge.py --model /path/to/Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf --check 9
    # re-score every archived row and write a new file
    python judge_llama/llama_judge.py --model ... --out local_runs/llama_judge.csv

Download the GGUF from the repository and revision named in judge_run.json.
Requires llama-cpp-python (the outputs were made with 0.3.16 on CPU).

Decoding: no sampling. The next-token distribution after the assistant header
is renormalized over the letters A, B and C. The direct answer is the most
probable letter; the expected level is sum_k k * p_k with E=0, H=1, G=2;
option_mass is the probability of the three letters before renormalizing.

Like the original run, the script reuses the key-value cache for the prefix a
prompt shares with the previous one. llama.cpp's floating-point results depend
on that split, so re-scored probabilities can differ from the archive, which
was produced question by question, by a few hundredths (see JUDGE.md). With
--fresh every prompt is evaluated from scratch: slower, but independent of
row order, and two such runs agree exactly.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LEVELS = ("Elementary", "High School", "Graduate")
OPTIONS = ("A", "B", "C")


def row_id(question, text):
    return hashlib.sha256((question + "\0" + text).encode("utf-8")).hexdigest()


def chat_prompt(run, question, explanation):
    """Llama 3.1 chat format, ending where the assistant's answer starts."""
    user = run["prompt_user_template"].format(question=question.strip(), explanation=explanation.strip())
    return ("<|begin_of_text|><|start_header_id|>system<|end_header_id|>\n\n"
            f"{run['prompt_system']}<|eot_id|><|start_header_id|>user<|end_header_id|>\n\n"
            f"{user}<|eot_id|><|start_header_id|>assistant<|end_header_id|>\n\n")


class Judge:
    def __init__(self, model, run, threads, fresh=False):
        from llama_cpp import Llama

        self.run = run
        self.llm = Llama(model_path=str(model), n_ctx=4096, n_threads=threads, n_batch=512,
                         logits_all=False, verbose=False)
        self.option_ids = []
        for letter in OPTIONS:
            ids = self.llm.tokenize(letter.encode(), add_bos=False, special=False)
            assert len(ids) == 1, (letter, ids)
            self.option_ids.append(ids[0])
        self.previous = []
        self.fresh = fresh

    def __call__(self, question, explanation):
        tokens = self.llm.tokenize(chat_prompt(self.run, question, explanation).encode("utf-8"),
                                   add_bos=False, special=True)
        # Reuse the key-value cache for the prefix shared with the previous prompt, as the original run did.
        shared = 0
        for a, b in zip([] if self.fresh else self.previous, tokens[:-1]):
            if a != b:
                break
            shared += 1
        self.llm.n_tokens = shared
        self.llm.eval(tokens[shared:])
        self.previous = tokens
        logits = np.ctypeslib.as_array(self.llm._ctx.get_logits(), shape=(self.llm.n_vocab(),)).astype(np.float64)
        full = np.exp(logits - logits.max())
        full /= full.sum()
        option = full[self.option_ids]
        probs = option / option.sum()
        return {"prediction": LEVELS[int(probs.argmax())], "expected_ordinal_score": float(probs @ np.arange(3)),
                "p_elementary": float(probs[0]), "p_high_school": float(probs[1]), "p_graduate": float(probs[2]),
                "option_mass": float(option.sum()), "prompt_tokens": len(tokens)}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", required=True, type=Path)
    parser.add_argument("--data", type=Path, default=HERE.parent / "data/eli_why_1200q.jsonl")
    parser.add_argument("--archived", type=Path, default=HERE / "judge_predictions.csv")
    parser.add_argument("--run", type=Path, default=HERE / "judge_run.json")
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--fresh", action="store_true", help="evaluate every prompt without the prefix cache")
    what = parser.add_mutually_exclusive_group(required=True)
    what.add_argument("--check", type=int, metavar="N", help="re-score N archived rows, a third from each split")
    what.add_argument("--out", type=Path, help="re-score every archived row and write a CSV in the archived format")
    args = parser.parse_args()

    run = json.loads(args.run.read_text())
    data = pd.read_json(args.data, lines=True, dtype=False)
    data = data[data["generator"].eq("GPT-4")]
    data = data.assign(row_id=[row_id(q, t) for q, t in zip(data["question"], data["text"])]).set_index("row_id")
    archived = pd.read_csv(args.archived)
    missing = set(archived["row_id"]) - set(data.index)
    if missing:
        raise SystemExit(f"{len(missing)} archived rows are not in {args.data}")
    if args.check:
        per = -(-args.check // 3)
        rows = pd.concat([g.iloc[np.linspace(0, len(g) - 1, per).round().astype(int)]
                          for _, g in archived.groupby("split", sort=False)])
    else:
        rows = archived
    judge = Judge(args.model, run, args.threads, args.fresh)
    out = []
    for i, r in enumerate(rows.itertuples(), 1):
        src = data.loc[r.row_id]
        out.append({"row_id": r.row_id, "split": r.split, **judge(src["question"], src["text"])})
        print(f"{i}/{len(rows)} {r.split} {out[-1]['prediction']}", flush=True)
    new = pd.DataFrame(out)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        new.round(6).to_csv(args.out, index=False)
        print(f"Wrote {args.out}")
        return
    old = archived.set_index("row_id").loc[new["row_id"]]
    diff = np.abs(new[["p_elementary", "p_high_school", "p_graduate"]].to_numpy()
                  - old[["p_elementary", "p_high_school", "p_graduate"]].to_numpy()).max()
    same = (new["prediction"].to_numpy() == old["prediction"].to_numpy()).mean()
    tokens = (new["prompt_tokens"].to_numpy() == old["prompt_tokens"].to_numpy()).all()
    print(json.dumps({"rows": len(new), "same_prediction": float(same), "same_prompt_tokens": bool(tokens),
                      "max_abs_probability_difference": float(diff)}, indent=1))


if __name__ == "__main__":
    main()
