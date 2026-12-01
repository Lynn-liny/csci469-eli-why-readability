# Manual error analysis (development split)

This folder holds the qualitative error analysis behind Section 6 of the paper.

- **Scope.** All 100 development errors of the full feature model (`m4_add_terminology`, formulas + linguistic + terminology) on the human-perceived target. These are 100 of 240 development explanations. No test item was opened.
- **Unit.** Each error has one primary code. Coding used the explanation text and the released annotator justifications. Model scores were visible during coding, but feature values were not.
- **Files.** `manual_codes_dev.csv` lists one row per error with its labels, predictions and code. Raw texts are left out, following the rest of the bundle. `manual_error_analysis.py` restores the texts from the pinned companion file, checks that the code list matches the current predictions exactly, and writes `summary.json` and `../paper/table_errors.tex`.
- **Review status.** The first-pass codes were drafted with AI assistance. Tony Dong reviewed all 100 on 2026-12-01: 85 kept, 7 changed and 8 marked uncertain (drafted code retained). `ai_draft_code` keeps the draft, `code` is the final code, and `review` and `review_note` record the verdict.

> The review sheet shows published labels for 9 items that are also in the 100-item blind annotation. Finish the blind Sheet B labels before opening it.

```sh
python error_analysis/manual_error_analysis.py --perceived data/eli_why_perceived_raw.jsonl \
  --sheet local_runs/error_sheet.csv
```

## Codebook

Under-calls (the model predicts a lower level than the published majority):

| Code | Name | Use when |
| --- | --- | --- |
| T | Named technical terms or theories | Annotators point to specific domain terms, laws or named theories (for example *Pauli Exclusion Principle*, *vasodilation*, *Central Limit Theorem*) |
| V | Academic register, not domain terms | The difficulty comes from general academic words or connectives (*resonate*, *nostalgia*, *societal norms*, *moreover*), not from subject terminology |
| C | Conceptual load without specific terms | Annotators cite depth, multiple linked ideas or abstract reasoning, with no particular hard terms |

Over-calls (the model predicts a higher level than the published majority):

| Code | Name | Use when |
| --- | --- | --- |
| P | Plain wording on a familiar topic | An everyday topic in common words, which annotators call simple or basic |
| L | Long but plain | 120 or more words, plain wording, and annotators note the length but still rate it low |
| S | Explicit enumeration or steps | *First, Second, Lastly* or a numbered list that annotators say makes it easy to follow |
| B | Terms glossed or scaffolded inline | A hard term is defined in place (*refract, or bend*) or explained with an analogy, and annotators credit this |
| H | Dense but rated High School | Dense technical content that annotators still place at High School, without citing glosses |

Either direction:

| Code | Name | Use when |
| --- | --- | --- |
| D | Label not supported by the text | The justifications rate the question topic rather than the text, assume unusual prior knowledge, are incoherent, or describe a different explanation |
