"""LLM judge, used only as an upper bound: one open-weight model, one frozen prompt.

Run:  python llm_judge.py --corpus P --splits dev test train
      python llm_judge.py --corpus G --splits test --questions 40
Needs llama-cpp-python and the GGUF file in MODEL (downloaded on first use to
models/, git-ignored). Writes outputs/llm_judge/<corpus>.jsonl, one line per
text, and resumes where it stopped.

Model. Llama-3.1-8B-Instruct, 4-bit (Q4_K_M) GGUF quantization, run on CPU
with llama.cpp. The proposal planned Llama-3-8B-Instruct on NYU HPC; the 3.1
release is the same size and family. Note that one of the four generators
(Llama-3.2-3B-Instruct) is from the same family.

Prompt. Written once from the ELI-Why paper (Joshi et al. 2025): the judge
takes the role of an educator, as the human annotators did, and gets the
paper's definitions of the three educational backgrounds (Section 3). The
prompt was committed before any judge output was looked at and is never
changed (course rule: the LLM is a baseline we try to get close to, so no
prompt tuning).

Decoding. No sampling. We read the next-token distribution after the
assistant header and renormalize it over the three answer letters A, B, C:
  prediction = the most probable letter
  score      = expected level, sum_k k * p(k) with E=0, H=1, G=2
option_mass (the probability of A+B+C before renormalizing) shows whether
the model followed the answer format.
"""

import argparse
import json
import time
from pathlib import Path
from urllib.request import urlopen

import numpy as np

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs" / "llm_judge"
MODEL = {
    "repo": "bartowski/Meta-Llama-3.1-8B-Instruct-GGUF",
    "revision": "bf5b95e96dac0462e2a09145ec66cae9a3f12067",
    "file": "Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf",
}
MODEL_DIR = ROOT / "models"

# ---- Frozen prompt (do not edit) -------------------------------------------
SYSTEM = "You are an experienced educator who judges which readers an explanation is written for."
USER = """You will read a "Why" question and an explanation of it. Decide which educational background the explanation is most appropriate for. Judge the explanation itself (its vocabulary, the background knowledge it assumes, and its level of detail), not the topic of the question.

The three educational backgrounds (U.S. education system):
A. Elementary School: content up to U.S. Grade 4. A reader with this education level may have limited theoretical knowledge of individual disciplines.
B. High School: extends through U.S. Grade 12 to approximately the sophomore year of undergraduate studies. A reader at this level has a foundational grasp of academic subjects but may still struggle with discipline-specific terminology.
C. Graduate School: follows a bachelor's degree, offering advanced, specialized education. A reader with this education has few knowledge gaps and expertise in specific areas without needing foundational instruction.

Question: {question}

Explanation: {explanation}

Which educational background is this explanation most appropriate for? Answer with one letter: A, B or C."""
OPTIONS = ("A", "B", "C")
# -----------------------------------------------------------------------------


def chat_prompt(question, explanation):
    """Llama 3.1 chat format, ending where the assistant's answer starts."""
    user = USER.format(question=question.strip(), explanation=explanation.strip())
    return (
        "<|begin_of_text|><|start_header_id|>system<|end_header_id|>\n\n"
        f"{SYSTEM}<|eot_id|><|start_header_id|>user<|end_header_id|>\n\n"
        f"{user}<|eot_id|><|start_header_id|>assistant<|end_header_id|>\n\n"
    )


def model_path():
    path = MODEL_DIR / MODEL["file"]
    if not path.exists():
        MODEL_DIR.mkdir(parents=True, exist_ok=True)
        url = (f"https://huggingface.co/{MODEL['repo']}/resolve/{MODEL['revision']}/"
               f"{MODEL['file']}")
        with urlopen(url, timeout=3600) as response, path.open("wb") as out:
            while chunk := response.read(1 << 24):
                out.write(chunk)
    return path


class Judge:
    def __init__(self, threads=4, n_ctx=4096):
        from llama_cpp import Llama

        self.llm = Llama(model_path=str(model_path()), n_ctx=n_ctx, n_threads=threads,
                         n_batch=512, logits_all=False, verbose=False)
        self.option_ids = []
        for letter in OPTIONS:
            ids = self.llm.tokenize(letter.encode(), add_bos=False, special=False)
            assert len(ids) == 1, (letter, ids)
            self.option_ids.append(ids[0])
        self.previous = []

    def __call__(self, question, explanation):
        tokens = self.llm.tokenize(chat_prompt(question, explanation).encode("utf-8"),
                                   add_bos=False, special=True)
        # Reuse the key-value cache for the prefix shared with the last prompt
        # (system message and level definitions).
        shared = 0
        for a, b in zip(self.previous, tokens[:-1]):
            if a != b:
                break
            shared += 1
        self.llm.n_tokens = shared
        self.llm.eval(tokens[shared:])
        self.previous = tokens
        logits = np.ctypeslib.as_array(self.llm._ctx.get_logits(),
                                       shape=(self.llm.n_vocab(),)).astype(np.float64)
        logits -= logits.max()
        full = np.exp(logits) / np.exp(logits).sum()
        option = full[self.option_ids]
        probs = option / option.sum()
        top = int(full.argmax())
        return {
            "probs": [float(p) for p in probs],
            "prediction": int(probs.argmax()),
            "score": float(sum(k * p for k, p in enumerate(probs))),
            "option_mass": float(option.sum()),
            "top_token": self.llm.detokenize([top]).decode("utf-8", "replace"),
            "n_tokens": len(tokens),
        }


def select(rows, splits, questions=None):
    """Rows of the given splits; optionally a subset of N questions per split.

    The subset takes the first N/2 STEM and N/2 non-STEM questions of each
    split in a fixed random order (seed 469), so it is domain-balanced and
    does not depend on alphabetical order.
    """
    import random

    chosen = [r for r in rows if r["split"] in splits]
    if questions:
        keep = set()
        for split in splits:
            for domain in ("STEM", "non-STEM"):
                groups = sorted({r["group"] for r in chosen
                                 if r["split"] == split and r["domain"] == domain})
                random.Random(469).shuffle(groups)
                keep |= set(groups[: questions // 2])
        chosen = [r for r in chosen if r["group"] in keep]
    order = {s: i for i, s in enumerate(splits)}
    # Keep the texts of one question together (prefix cache) but mix generators.
    return sorted(chosen, key=lambda r: (order[r["split"]], r["group"], r["id"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--corpus", choices=("P", "G"), required=True)
    parser.add_argument("--splits", nargs="+", default=["dev", "test"])
    parser.add_argument("--questions", type=int,
                        help="Only N questions per split (half STEM, half non-STEM, fixed random order).")
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--limit", type=int, help="Stop after N new texts (for timing).")
    args = parser.parse_args()

    import corpora

    corpus, _, _ = corpora.load_all()
    rows = select(corpus[args.corpus], args.splits, args.questions)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{args.corpus}.jsonl"
    done = set()
    if path.exists():
        done = {json.loads(line)["id"] for line in path.read_text().splitlines() if line}
    todo = [r for r in rows if r["id"] not in done]
    if args.limit:
        todo = todo[: args.limit]
    print(f"{len(rows)} selected, {len(done)} already judged, {len(todo)} to go", flush=True)
    judge = Judge(threads=args.threads)
    start = time.time()
    with path.open("a", encoding="utf-8") as out:
        for i, row in enumerate(todo, 1):
            t0 = time.time()
            result = judge(row["question"], row["raw"])
            result = {"id": row["id"], **result, "seconds": round(time.time() - t0, 2)}
            out.write(json.dumps(result) + "\n")
            out.flush()
            if i % 25 == 0 or i == len(todo):
                rate = (time.time() - start) / i
                print(f"{i}/{len(todo)}  {rate:.1f} s/text  eta {rate * (len(todo) - i) / 60:.0f} min",
                      flush=True)


if __name__ == "__main__":
    main()
