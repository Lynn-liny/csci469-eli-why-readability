# csci469-eli-why-readability

CSCI 469 Group 16 (Mark Zhang, Charlie He, Tony Dong, Lynn He): which readability
measures recover the audience level of LLM-generated explanations?

We score every ELI-Why explanation with classic formulas (M1), single lexical and
syntactic features (M2), our own terminology measure (M3), learned combinations
(M4) and an LLM judge (upper bound), and evaluate them against

- **(a) the human-perceived level** of 1,200 GPT-4 explanations (primary),
- **(b) the intended level** of 14,400 explanations by four generators (secondary),
- **(c) the ranking of the four generators** that each measure implies,
- **(d) breakdowns** by domain, generator and level pair, and the OneStopEnglish control.

The paper draft is `paper/main.pdf` (source `paper/main.tex`); every number in it
comes from `outputs/test/metrics.json` through `paper/make_tables.py`. The test
splits were evaluated once, at commit `2f11f88` (`outputs/test/TEST_RUN_LOG.json`).

## Headline results (test split, evaluated once)

| Finding | Numbers |
| --- | --- |
| Word count predicts the human-perceived level as well as any single formula or feature | Spearman ρ 0.59 [0.52, 0.65]; Flesch–Kincaid 0.51 (n.s. lower), the other five formulas significantly lower |
| Only a learned combination with length is clearly better | logistic regression + length: 70.8% accuracy vs 65.6% for word count (+5.2 [+0.6, +10.3]), ρ 0.62 |
| The LLM judge (Llama-3.1-8B, frozen prompt) answers "High School" for 99% of texts | direct 59.2% (= majority); with calibrated cutoffs 67.2%, ρ 0.57 |
| LLMs do not shorten sentences for younger readers; editors do | sentence length ρ 0.60 on OneStopEnglish vs 0.18 (G intended) and 0.31 (P perceived) |
| Measures disagree on which generator controls reading level best | mean Kendall τ 0.50; formulas rank Qwen2.5-14B first, word count and the learned/LLM measures Llama-3.2-3B; R1-Distill last for 23 of 26 measures |
| Length-based measures over-estimate GPT-4's level-control success | humans 49%; word count +9 points [+4, +15], LogReg + length +9, classic formulas within ±3 |
| Our terminology measure (M3) did not replicate | best length-independent signal on dev (ρ given length 0.35), 0.13 on test |

## Results at a glance

| File | Contents |
| --- | --- |
| `outputs/test/main_tables.md` | (a), (b) and OSE: accuracy, macro-F1, ρ, ρ given length, bootstrap CIs, for every measure (test, evaluated once) |
| `outputs/test/ordering.md` | within-question ordering of the three audience versions |
| `outputs/test/generator_ranking.md` | (c) level-control success per generator, Kendall τ, over/under-estimation against human judgments, generator profiles |
| `outputs/test/breakdowns.md` | (d) domain and generator breakdowns, OSE vs ELI-Why |
| `outputs/dev/` | the same tables on dev (used for all development) |
| `outputs/error_analysis/` | worst 50 dev errors per measure, heuristic tags, manual categories |
| `outputs/llm_judge/` | raw LLM-judge outputs (probabilities per text) |
| `PROGRESS.md` | status, key findings, what is left for the team |

## Reproduce

Python 3.10+ (tested with 3.13).

```sh
python -m pip install -r requirements.txt
python -m pip install https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl
NLTK_ALLOW_PROXIED_URLOPEN=1 python -m nltk.downloader averaged_perceptron_tagger_eng cmudict
python corpora.py            # downloads ELI-Why (2 files, Hugging Face) and OneStopEnglish (GitHub), writes outputs/splits.json
python run_all.py            # scores every measure, writes outputs/scores/ and outputs/dev/  (~5 min)
python error_analysis.py     # outputs/error_analysis/
python m3_inventory_check.py # dev check behind the M3 inventory choice
python validate_textstat.py  # our M1 formulas vs textstat 0.7.13
python paper/make_tables.py  # LaTeX tables, numbers and figures for the paper
cd paper && pdflatex main && bibtex main && pdflatex main && pdflatex main
```

The LLM judge needs `llama-cpp-python` and downloads a 4.9 GB GGUF model on first
use; on 4 CPU cores it takes about 13 s per text, so run it in the background:

```sh
python llm_judge.py --corpus P --splits dev test
python llm_judge.py --corpus G --splits dev --questions 20
python llm_judge.py --corpus G --splits test --questions 40
```

`final_test.py --confirm-final` evaluates the test splits and refuses to run a
second time (`outputs/test/TEST_RUN_LOG.json` records the commit and time).

## Data and splits

| Corpus | Texts | Unit | Train / dev / test | Labels |
| --- | --- | --- | --- | --- |
| P: ELI-Why perceived-background-match | 1,200 GPT-4 explanations | 400 questions | 200 / 80 / 120 questions | intended + perceived |
| G: ELI-Why generator sample | 14,400 (4 generators x 3 levels) | 1,200 questions, none in P | 600 / 240 / 360 questions | intended |
| OSE: OneStopEnglish | 567 | 189 articles | 95 / 38 / 56 articles | Ele / Int / Adv |

Seed 469 everywhere; the split lists, source URLs (pinned revisions) and SHA-256
hashes are in `outputs/splits.json`. Texts are normalized before scoring
(markdown removed, each line a sentence; see `corpora.normalize`).

## Code layout

| File | Purpose |
| --- | --- |
| `corpora.py` | loads and splits P, G and OSE into one row format; text normalization |
| `m0_*.py`, `m1_*.py` | M0 baselines and the six M1 formulas (our implementations) |
| `m2_features.py` | M2 single features, including spaCy parse depth and clauses per sentence |
| `m3_terminology.py` | M3 terminology measure: G² term inventory (train only, cross-fitted), term density, rare-term density, defined-term ratio, undefined-term density |
| `m4_learned.py` | M4 logistic regression over M1–M3 (with and without length), unigram LM ratio |
| `llm_judge.py` | LLM judge (Llama-3.1-8B-Instruct, frozen prompt, llama.cpp on CPU) |
| `measures.py` | registry of all measures; scores every text of every corpus |
| `evaluation.py` | cutoffs, metrics, ordering, bootstrap, Kendall τ |
| `run_all.py` | all evaluation tables for one split |
| `final_test.py` | one-time test evaluation |
| `error_analysis.py` | dev error analysis |
| `make_annotation_sheet.py`, `kappa.py`, `annotation/` | 100-item self-annotation kit and weighted κ |
| `paper/` | LaTeX paper (ACL style), generated tables and figures |

Each `m*.py` module still runs on its own and prints its dev numbers
(`python m1_dale_chall.py`, for example).
