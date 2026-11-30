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
