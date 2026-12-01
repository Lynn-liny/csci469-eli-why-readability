# Progress (as of Dec 1, 2026)

The project is complete end to end: every measure of the proposal is implemented,
evaluated on dev, frozen, and evaluated once on test; the paper draft is in
`paper/main.pdf`. Two items need the team (below).

## What was done

| Proposal item | Status | Where |
| --- | --- | --- |
| Data: ELI-Why perceived labels (P), a 1,200-question sample of the full release with all four generators (G), OneStopEnglish (OSE); splits by question/article, seed 469 | done | `corpora.py`, `outputs/splits.json` |
| M0 majority class and word count | done | `m0_*.py` |
| M1 six classic formulas, own implementation, checked against textstat (Spearman ≥ 0.95 on 100 texts) | done | `m1_*.py`, `validate_textstat.py` |
| M2 single lexical and syntactic features incl. parse depth (spaCy) | done | `m2_features.py` |
| M3 terminology measure (G² inventory, term density, defined-term ratio, undefined-term density) | done; inventory per corpus, familiar-word filter, smoothed defined-term ratio | `m3_terminology.py`, `m3_inventory_check.py` |
| M4 logistic regression over M1–M3 (+ unigram LM ratio, Collins-Thompson & Callan) | done | `m4_learned.py` |
| LLM upper bound, one frozen prompt (Llama-3.1-8B-Instruct, CPU) | done on all P dev/test texts and a subset of G | `llm_judge.py`, `outputs/llm_judge/` |
| (a) perceived level, (b) intended level, (c) generator ranking with Kendall τ, (d) breakdowns, bootstrap CIs | done | `run_all.py`, `outputs/dev/`, `outputs/test/` |
| OneStopEnglish control | done | same tables |
| Error analysis on dev (worst 50 per measure, categories) | done | `error_analysis.py`, `outputs/error_analysis/` |
| One run on test | done once, see `outputs/test/TEST_RUN_LOG.json` | `final_test.py` |
| Paper (≤ 8 pages + references) | draft | `paper/` |

## Key results (test, evaluated once at commit 2f11f88)

1. **Length dominates the perceived level.** Word count: ρ = 0.59 [0.52, 0.65], accuracy
   65.6% (majority class 59.2%). No formula or single feature correlates more strongly;
   five of six formulas are significantly lower (Flesch–Kincaid 0.51 is n.s.).
2. **Only a learned combination with length is clearly better**: logistic regression over
   all M1–M3 scores + log word count reaches 70.8% accuracy (+5.2 points [+0.6, +10.3]
   over word count), macro-F1 0.56, ρ 0.62.
3. **The LLM judge** answers "High School" for 99% of texts (direct accuracy 59.2%); used
   as a score with calibrated cutoffs it reaches 67.2% accuracy, ρ 0.57: competitive, not an
   upper bound above the learned measure.
4. **LLMs do not shorten sentences.** Sentence length orders the three audience versions
   barely above chance on G and has ρ 0.18 with the intended level, but ρ 0.60 on OneStopEnglish,
   where editors shorten sentences. Generators adapt length (Llama), vocabulary (Qwen),
   both (GPT-4), or hardly at all (R1-Distill).
5. **Rankings depend on the measure** (mean Kendall τ 0.50): Flesch–Kincaid, Dale–Chall
   and SMOG rank Qwen2.5-14B first; word count, terminology, LogReg + length and the
   calibrated LLM judge rank Llama-3.2-3B first; R1-Distill is last for 23 of 26 measures.
6. **Length-based measures over-estimate GPT-4's level-control success** (49% per human
   judgments) by about 9 points; the classic formulas are within ±3 points overall.
7. **Negative result:** M3 (our terminology measure) was the best length-independent
   signal on dev (ρ given length 0.35) but only 0.13 on test. Dev has 80 questions, and
   M3's inventory source was chosen on dev; the paper reports this.

## Still for the team

1. **100-item self-annotation and weighted κ** (proposal 3a). This needs two of you;
   it cannot be automated. Fill `annotation/sheet_A.csv` and `annotation/sheet_B.csv`
   independently following `annotation/GUIDELINE.md` (do not open `annotation/key.csv`
   first), then run `python kappa.py annotation/sheet_A.csv annotation/sheet_B.csv`
   and put the numbers into the red TODO in the paper's Limitations section (or drop
   the sentence).
2. **Review the paper draft and the AI-coded error categories.** The manual error
   categories in `outputs/error_analysis/manual.csv` were assigned by an AI assistant
   (Claude) after reading each text and the annotators' justifications; please
   spot-check them. The paper's Acknowledgments disclose the AI assistance; edit as
   your course requires.
3. Talk (Dec 3–10): a 14-slide deck based on the paper (private Claude artifact, linked in the
   hand-over message; it can be downloaded as PowerPoint or PDF and shared from its page).

## Decisions taken on dev (all before the test run)

- Text normalization: markdown removed, one sentence per line (R1-Distill writes
  markdown lists in 27% of its texts).
- M3 term inventory comes from the train split of the corpus being scored. A large
  inventory from G-train (849 terms) tracked the perceived level clearly worse than
  the P-train one (41 terms); see `outputs/dev/m3_inventory_check.md`.
- Terms must contain a word outside the Dale–Chall familiar-word list (removes
  "such", "due", "high", ...).
- Defined-term ratio smoothed to (d+1)/(t+2); it stays weak and is reported as is.
- Generator ranking and the over/under-estimation analysis use cutoffs that
  reproduce the label proportions, because accuracy-maximizing cutoffs almost never
  predict Graduate.
- The LLM judge's direct answer is almost always "High School" (central tendency),
  so it is also reported as a score with train-fitted cutoffs ("calibrated"). The
  prompt was never changed.
- The LLM judge covers a domain-balanced subset of G because of CPU time.

## How to reproduce

See `README.md`.
