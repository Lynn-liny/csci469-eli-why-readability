# Fixed-prompt open-weight reference judge

This is a comparison point, not an upper bound or an independent human
annotator. It uses Hugging Face's SmolLM2-360M-Instruct Q8_0 quantization on CPU.
The checkpoint is not any of the four evaluated generators, but this does not
rule out shared architecture, training-data overlap, related model supervision,
or preferences for particular writing styles. It is also a small checkpoint,
so its score does not generalize to LLM judges at large.

The only example content shown to the judge is the explanation. Intended
level, perceived level, question ID, generator, domain, and human
justifications are withheld. One built-in rubric, template and decision
position are frozen before scoring. The highest of the three next-token
logits selects the label. The ordinal score is based on softmax normalized
over the three answer tokens, not a calibrated probability of comprehension.
No learned component was fitted to ELI-Why labels for this comparator.

To reproduce from this directory, download the model file from the pinned URL
in `judge.py` and use the pinned perceived-background-match JSONL specified in
`DATA.md`. Install the analysis dependencies and the pinned llama-cpp-python.
The following invocation uses a CPU wheel, where available.

```bash
python -m pip install numpy scipy scikit-learn
python -m pip install llama-cpp-python==0.3.23 \
  --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu

python judge.py \
  --model /path/to/smollm2-360m-instruct-q8_0.gguf \
  --perceived /path/to/eli_why_perceived_raw.jsonl \
  --splits legacy_human_question_splits.json --out judge_reproduction

python judge_diagnostics.py \
  --predictions judge_reproduction/judge_predictions.csv \
  --perceived /path/to/eli_why_perceived_raw.jsonl \
  --splits legacy_human_question_splits.json \
  --out judge_reproduction/judge_diagnostics.json
```

The results include one row per official holdout explanation, raw answer
logits, model and dataset hashes, prompt, timings, confusion matrices,
and question-cluster paired bootstrap intervals. The SHA-256 ID
is computed from the question, a NUL delimiter and the exact explanation text.
It is for deterministic joins only and is not given to the judge.

## Second judge: Llama-3.1-8B-Instruct

`judge_llama/` holds a second fixed-prompt comparator. Like the SmolLM2 judge, it is not an upper bound. One of the four generators, Llama-3.2-3B-Instruct, is from the same model family.

- **Model.** The Q4_K_M GGUF of Llama-3.1-8B-Instruct from `bartowski/Meta-Llama-3.1-8B-Instruct-GGUF`, revision `bf5b95e96dac0462e2a09145ec66cae9a3f12067`. It ran with llama-cpp-python 0.3.16 on 4 CPU threads.
- **Prompt.** `judge_run.json` stores the system and user templates verbatim. They were written and committed before any judge output was seen and were never changed. The prompt shows the question and the explanation with ELI-Why's three background definitions. It withholds the intended level, the perceived label, the generator and the split. Unlike the SmolLM2 prompt, it shows the question.
- **Decoding.** No sampling. The next-token distribution after the assistant header is renormalized over the letters A, B and C. The direct answer is the most probable letter, and the expected level, sum_k k·p_k, is the score. `robustness_analyses.py` fits two accuracy-maximizing cutoffs on it with `experiment.fit_thresholds`.
- **Coverage.** 900 GPT-4 explanations with human labels: all 240 development and all 360 test explanations, plus 300 training explanations from 100 of the 200 training questions (50 STEM, 50 non-STEM, seed 469), scored only to fit the cutoffs. Rows join this package's data by `judge.py`'s SHA-256 row ID, and all 360 test rows match.
- **Files.** `judge_predictions.csv` has the columns `row_id, split, prediction, expected_ordinal_score, p_elementary, p_high_school, p_graduate, option_mass, prompt_tokens`. `option_mass` is the probability of the three letters before renormalizing. Metrics are in `robustness_results/judge_llama_metrics.json`.

To re-run it, download the GGUF from the revision above and install llama-cpp-python. Then run from the package root:

```bash
python judge_llama/llama_judge.py --model /path/to/Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf --check 9
python judge_llama/llama_judge.py --model /path/to/Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf --out local_runs/llama_judge.csv
```

`--check 9` re-scores three archived rows per split and compares them with the archive. It takes about 25 s per text on 4 cores. The original run reused the key-value cache for the part of each prompt it shared with the previous one, processing the rows question by question. llama.cpp's floating-point results depend on how a prompt is split between cache and new evaluation.

We spot-checked nine archived rows on the machine that produced the archive:

- All nine prompt lengths matched.
- Two evaluations from scratch (`--fresh`) agreed exactly.
- Cached and fresh evaluation differed by up to .07 in probability.
- One of the nine answers changed: a near tie, archived as .476 high school against .523 graduate.

A full re-run therefore reproduces the archive closely but not bit for bit. The paper uses the archived outputs.
