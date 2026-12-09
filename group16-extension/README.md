# ELI-Why readability evaluation · Group 16

This is the standalone extension of the team's existing [CSCI-469 repository](https://github.com/Lynn-liny/csci469-eli-why-readability/tree/60690599331703fd3b9f7b8dae6a99705d8eee5d). It preserves the team's frozen GPT-4 human-label split and reproduces the original team test separately. This package does not replace files in the original repo.

## Read first

- `paper/paper.tex` and `paper/table_*.tex` are the editable report. The [compiled PDF](deliverables/Group16_ELI-Why_Paper.pdf) and the [editable talk](deliverables/Group16_ELI-Why_Talk.pptx) are also included.
- `main_results/` holds the 14,400-text ELI-Why extension. Its per-row predictions are stored as `predictions.csv.gz` (`pandas.read_csv` reads this directly). `control_results/` holds the separately calibrated OneStopEnglish control. `results/team_reproduction/` holds the unchanged team evaluator's one-time output on the released GPT-4 subset. These are separate experiments with distinct implementations.
- `judge_results/` holds inference metadata and individual predictions from a fixed-prompt SmolLM2 comparator. It is not a mathematical upper bound.
- `judge_llama/`, `robustness_results/` and `robustness_analyses.py` hold four robustness analyses: a Llama-3.1-8B fixed-prompt judge, generator profiles with a sentence-length check against OneStopEnglish, Spearman ρ after partialling out word count, and a proportion-matched calibration check of the elementary-bias result. `robustness_analyses.py` refits this package's predictors and stops unless the refit reproduces every archived held-out metric. It then writes `robustness_results/`, `paper/robustness_generated.tex` and `paper/figure_profiles.pdf`. `robustness_results/supporting_statistics.json` holds the other derived numbers the paper cites (paired intervals, two-level error rates, per-generator ordering, rank leaders), and the script stops if a sentence in the paper would no longer match them. These analyses were applied after the one-time test run and change no frozen measure or decision rule. See `JUDGE.md` for the judge.
- `results/annotation/sheet_B_AI_reference.csv` contains 100 AI-only ratings and brief rationales aligned with the original template's rows by item ID. It is not the second-human annotation requested by the research design. The human Sheet B and Sheet C labels, each made blind by a different group member, are in `results/annotation/sheet_B_human.csv` and `sheet_C_human.csv`. `annotation_sheet_b.py` computes their agreement with each other, the released labels and the AI reference (`agreement_sheet_b.json`, `agreement_sheet_c.json`); item 40 is left out of the Sheet C comparisons because its annotator had seen that item's released label. Keep the AI reference separate from `annotation/sheet_B.csv` and do not give it or the gold key to an annotator before they finish.
- `DATA.md` and `manifests/` record sources, checksums, and splits. The public source data and model are downloaded on demand rather than embedded.

## Reproduce

Run commands from the extracted package root using Python 3.11 or newer.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m nltk.downloader averaged_perceptron_tagger_eng
python prepare_data.py --download --data-dir data
python experiment.py --input data/eli_why_1200q.jsonl --output local_runs/main --evaluate dev test
python control.py --input data/onestopenglish_189q.jsonl --output local_runs/control
python robustness_analyses.py
python -m unittest -v test_experiment test_robustness_analyses
```

Use `--evaluate dev` only during further feature development. The released test is fixed and has already been used for this package. Further method iteration on it would require a fresh holdout for confirmatory claims. Every version of an ELI-Why question and every edition of a control article stays in its source group. Single-feature cutoffs are train fitted. Multivariate calibration choices are made on dev, not test.

The report tables are regenerated from the archived result folders with `python paper/build_tables.py`; when `robustness_results/` exists, Table 1 also gets the Llama judge rows and the length-controlled ρ column. Then run `pdflatex -interaction=nonstopmode -halt-on-error paper.tex` twice from `paper/` to resolve citations. Preserve the interpretation files when regenerating the same archived tables. Raw texts are not embedded in the public results bundle. Reproducing `dev_errors.csv` locally restores the full text from the source input.

### Fixed-prompt LLM comparator

Install `llama-cpp-python==0.3.23` separately (a built wheel or a working C++ toolchain is required). Download the GGUF URL in `judge_results/judge_run.json` to the path below. `judge.py` verifies the exact model hash. It never exposes the intended level, human label, generator, question, or split to the prompt.

```sh
python judge.py --model data/smollm2-360m-instruct-q8_0.gguf \
  --perceived data/eli_why_perceived_raw.jsonl --splits legacy_human_question_splits.json \
  --out local_runs/judge --threads 8
```

### Talk

`talk/build_talk.mjs` builds the seven-slide deck. `talk/finalize_talk.py` then fixes the title size, reports the human Sheets B and C on the pilot slide, adds an error-analysis slide, the Llama judge rows, a slide on generator profiles and calibration, and the qualified closing takeaway from `robustness_results/` (see `talk/README.md`). The deck in `deliverables/` includes these changes.

### Original team comparison and annotation check

See `results/team_reproduction/PROVENANCE.md` for the separate GitHub checkout and original test command. The original freeze is not the same as the extension. For the annotation check, `annotation_agreement.py` accepts a reviewed A export with `item,question,text,a_level` as JSONL, the provided B JSONL, and the public companion file. Participant-reviewed labels are not included in the bundle. `results/annotation/agreement.json` records the aggregate diagnostics. Only the published human labels are used in the primary benchmark.

### Before group submission

Confirm each member's actual contribution and update that paper section. The human–human reliability check comes from Sheets B and C. A vs. B can be added with `python annotation_sheet_b.py --a <sheet_A.csv>` once the reviewed Sheet A labels are exported. The package is not a Brightspace submission or a GitHub push.
