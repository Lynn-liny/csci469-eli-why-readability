"""Fixed-prompt SmolLM2 comparison on question-grouped ELI-Why holdout.

Requires llama-cpp-python==0.3.23. Model and data are not distributed here.
Gold and intended labels are unavailable to the inference function. The
post-run metrics join is deliberately separate from prompt construction.
"""

import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import time

MODEL_REVISION = "593b5a2e04c8f3e4ee880263f93e0bd2901ad47f"
MODEL_SHA256 = "48ab3034d0dd401fbc721eb1df3217902fee7dab9078992d66431f09b7750201"
MODEL_URL = (
    "https://huggingface.co/HuggingFaceTB/SmolLM2-360M-Instruct-GGUF/resolve/"
    + MODEL_REVISION + "/smollm2-360m-instruct-q8_0.gguf"
)
LABELS = {"A": "Elementary", "B": "High School", "C": "Graduate"}
PREFIX = (
    "<|im_start|>system\nYou assess the educational background needed to understand an explanation."
    "<|im_end|>\n<|im_start|>user\n"
    "Classify the explanation by the minimum background a reader needs for its main reasoning. "
    "Use the background assumed by the explanation, not the topic alone or sentence length alone. "
    "A = Elementary School: everyday words and concrete examples, with unfamiliar ideas explained. "
    "B = High School: standard school-level academic concepts and vocabulary, but not specialist training. "
    "C = Graduate School: substantial specialist concepts, technical mechanisms, or advanced theory "
    "are necessary and not explained in everyday terms. "
    "Return exactly one letter: A, B, or C.\n\nExplanation:\n"
)
SUFFIX = "<|im_end|>\n<|im_start|>assistant\nAnswer:"


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def row_id(q, text):
    return digest(q + "\0" + text)


def run(args):
    import llama_cpp

    grouped = json.loads(args.splits.read_text())
    part_sets = {k: set(grouped[k]) for k in ("train", "dev", "test")}
    if any(part_sets[x] & part_sets[y] for x, y in (("train", "dev"), ("train", "test"), ("dev", "test"))):
        raise ValueError("The input split has overlapping questions.")
    test_q = part_sets["test"]
    blind_rows, labels = {}, {}
    for line in args.perceived.open(encoding="utf-8"):
        if not line.strip():
            continue
        record = json.loads(line)
        question = record["Question"]
        if question in test_q:
            text = record["Explanation"]
            key = row_id(question, text)
            if key in blind_rows:
                raise ValueError(f"Duplicate test explanation {key}")
            blind_rows[key] = text
            labels[key] = (record["Perceived Educational Background"], record["Intended Educational Background"])
    if len(blind_rows) != 3 * len(test_q) or not blind_rows:
        raise ValueError(f"Expected three rows per test question; got {len(blind_rows)} rows for {len(test_q)} questions")
    args.out.mkdir(parents=True, exist_ok=True)
    with args.model.open("rb") as handle:
        model_sha = hashlib.file_digest(handle, "sha256").hexdigest()
    if model_sha != MODEL_SHA256:
        raise ValueError(f"Incorrect model hash: {model_sha}")
    metadata = {
        "model": "HuggingFaceTB/SmolLM2-360M-Instruct-GGUF (Q8_0)",
        "model_url": MODEL_URL, "model_sha256": model_sha,
        "llama_cpp_python_version": llama_cpp.__version__,
        "prompt_prefix": PREFIX, "prompt_suffix": SUFFIX,
        "prompt_sha256": digest(PREFIX + "{explanation}" + SUFFIX),
        "scores": "argmax of raw next-token logits over one-token completions A/B/C with leading space",
        "score_normalization": "softmax over A/B/C only",
        "input": "explanation only",
        "split_name": "test", "questions": len(test_q), "expected_rows": len(blind_rows),
        "split_sha256": hashlib.sha256(args.splits.read_bytes()).hexdigest(),
        "perceived_sha256": hashlib.sha256(args.perceived.read_bytes()).hexdigest(),
        "role": "fixed-prompt alternative-family comparator; not a mathematical upper bound",
        "threads": args.threads,
    }
    meta_path = args.out / "judge_run.json"
    pred_path = args.out / "judge_predictions.csv"
    if pred_path.exists():
        raise FileExistsError(f"Refusing to overwrite {pred_path}")
    meta_path.write_text(json.dumps(metadata, indent=2) + "\n")
    start = time.monotonic()
    model = llama_cpp.Llama(model_path=str(args.model), n_ctx=2048, n_batch=512, n_threads=args.threads,
                            n_threads_batch=args.threads, n_gpu_layers=0, logits_all=False, verbose=False)
    tokenize = lambda text: model.tokenize(text.encode(), add_bos=False, special=True)
    prefix_ids = tokenize(PREFIX)
    raw_test = tokenize(SUFFIX)
    choices = {}
    for letter in LABELS:
        combined = tokenize(SUFFIX + " " + letter)
        if combined[:-1] != raw_test:
            raise ValueError(f"{letter} is not a single token at the answer boundary")
        choices[letter] = combined[-1]
    metadata["label_tokens"] = choices
    if len(set(choices.values())) != 3:
        raise ValueError("Label tokens are not unique")
    meta_path.write_text(json.dumps(metadata, indent=2) + "\n")

    def classify(explanation):
        if "<|im_start|>" in explanation or "<|im_end|>" in explanation:
            raise ValueError("Unexpected prompt syntax in explanation")
        ids = tokenize(PREFIX + explanation + SUFFIX)
        if len(ids) >= model.n_ctx():
            raise ValueError("Explanation exceeds model context")
        common = 0
        for a, b in zip(ids, prefix_ids):
            if a != b:
                break
            common += 1
        if model.n_tokens >= common and tuple(model.input_ids[:common]) == tuple(ids[:common]):
            model.n_tokens = common
        else:
            model.reset()
        model.eval(ids[model.n_tokens:])
        # Pinned wrapper: get_logits_ith(-1) is the final output slot.
        logits = model._ctx.get_logits_ith(-1)
        values = {name: float(logits[token]) for name, token in choices.items()}
        if not all(math.isfinite(v) for v in values.values()):
            raise ValueError("Non-finite answer logits")
        top = max(values.values())
        denom = sum(math.exp(v - top) for v in values.values())
        prob = {name: math.exp(v - top) / denom for name, v in values.items()}
        pred = max(values, key=values.get)
        expected = prob["B"] + 2 * prob["C"]
        return LABELS[pred], expected, values, len(ids)

    fieldnames = ["row_id", "prediction", "expected_ordinal_score", "logit_a", "logit_b", "logit_c", "prompt_tokens"]
    predictions = []
    with pred_path.open("x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for i, (key, snippet) in enumerate(blind_rows.items(), 1):
            pred, score, values, tokens = classify(snippet)
            rec = dict(zip(fieldnames, (key, pred, score, values["A"], values["B"], values["C"], tokens)))
            predictions.append(rec)
            writer.writerow(rec)
            if i == 1 or i % 20 == 0:
                handle.flush()
                print(f"{i}/{len(blind_rows)} predictions complete in {time.monotonic() - start:.1f}s",
                      flush=True)
    metadata.update(rows=len(predictions), elapsed_seconds=time.monotonic() - start)
    meta_path.write_text(json.dumps(metadata, indent=2) + "\n")
    score_predictions(predictions, labels, args.out)


def score_predictions(predictions, labels, out):
    from scipy.stats import spearmanr
    from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, mean_absolute_error

    names = list(LABELS.values())
    ords = {name: i for i, name in enumerate(names)}
    predicted = [r["prediction"] for r in predictions]
    values = [r["expected_ordinal_score"] for r in predictions]
    metrics = {"n": len(predictions), "label_order": names}
    for i, key in enumerate(("perceived", "intended")):
        gold = [labels[r["row_id"]][i] for r in predictions]
        x, y = [ords[x] for x in gold], [ords[x] for x in predicted]
        rho = float(spearmanr(x, values).statistic) if len(set(values)) > 1 else None
        metrics[key] = {
            "accuracy": accuracy_score(gold, predicted),
            "macro_f1": f1_score(gold, predicted, labels=names, average="macro", zero_division=0),
            "ordinal_mae": mean_absolute_error(x, y), "spearman": rho,
            "confusion_gold_rows_pred_columns": confusion_matrix(gold, predicted, labels=names).tolist(),
        }
    (out / "judge_metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, type=Path)
    parser.add_argument("--perceived", required=True, type=Path)
    parser.add_argument("--splits", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--threads", default=min(8, os.cpu_count() or 1), type=int)
    run(parser.parse_args())
