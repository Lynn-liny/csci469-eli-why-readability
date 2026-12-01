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
3. Talk (Dec 3–10): a slide deck based on the paper is linked in the hand-over message.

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
