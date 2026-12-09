# Readability evaluation runner

Python 3.12 is the verified environment. Install the exact dependencies for the main feature/model runner and the control:

```sh
python -m pip install numpy==2.3.5 pandas==2.2.3 scipy==1.17.0 scikit-learn==1.8.0 \
  textstat==0.7.13 nltk==3.9.2 wordfreq==3.1.1
python -m nltk.downloader averaged_perceptron_tagger_eng
```

The nltk_data POS tagger archive used here has SHA-256
`6025f530624335c67d6547d44757b357b4e79bae030a0383e9887a92c1718f0b`.
The experiment does not call an LLM or contact external services. Use the separate judge workflow for that comparison.

Example from the project directory after preparing the canonical datasets:

```sh
python experiment.py --input data/eli_why_1200q.jsonl --output main_results --evaluate dev test
python experiment.py --input data/onestopenglish_189q.jsonl --output control_results --corpus control --evaluate dev test
python -m unittest -v test_experiment
```

For a development-only run, omit `--evaluate`. The runner refuses split overlap by question identifier or normalized question text, duplicate row identities, repeated question/generator/intended-level cells, invalid class labels, and missing text. It reports exact cross-split duplicate explanation text counts.

- M0 uses the majority class and word count. M1 computes Flesch Reading Ease, Flesch–Kincaid, New Dale–Chall, SMOG, Coleman–Liau, and ARI with one transparent tokenizer and an in-house syllable heuristic. A 100-training-explanation comparison with textstat checks, but does not enforce, agreement. The Dale–Chall easy-word list is from the pinned textstat resources, not the held-out corpus. SMOG is an extrapolating diagnostic below 30 sentences.
- M2 uses an external English wordfreq lexicon, clipped log ranks, type-token ratio, character length, POS-tag proportions, and deterministic noun chunks. The POS tags are from NLTK's averaged-perceptron tagger. This is a documented replacement for the coursework POS tagger and chunker, not a claim that their original code was reused.
- M3 derives a vocabulary from train only. For each candidate noun span of up to three words with a non-easy head, it contrasts document incidence in graduate- and elementary-intended essays. It requires three foreground occurrences, a greater foreground fraction, and log-likelihood ratio G² ≥3.84. That cutoff is a heuristic filtering rule, not a significance claim. The retained vocabulary is capped at 1,000 and matched longest-first without token overlap. The definition signals are local regex cues rather than semantic judgments.
- M4 variants use multinomial logistic regression and train-only scaling. We fit separate models for primary perceived and secondary intended targets. Set C from {0.01, 0.1, 1, 10} by dev macro-F1 with smaller C winning ties. Formula/individual features use a training-only monotone map maximizing accuracy. Direction is fixed except POS proportions and TTR (train only).
- Metrics include three-way macro-F1 (all classes included), Spearman of an oriented difficulty score, accuracy, ordinal MAE, confusion and one-/two-level error rates. In the logistic models the ordinal score is the expected class index. Spearman is undefined for constant scores. The bootstrap resamples question/article clusters and gives 95% percentile intervals for accuracy, macro-F1, and ordinal MAE. Ablation intervals use matched rows and the same resamples for both methods. These quantify test-question resampling uncertainty, not retraining uncertainty.
- The ranking based on intended-label calibration is distinct from the sensitivity ranking based on GPT-4 perceived-label calibration applied to the four generators. Neither is a four-generator human ranking. The released perceived labels cover only GPT-4. `ordering.csv` describes strict or tie-tolerant ordering of three versions by score, independently of classifier cutoffs. `dev_errors.csv` contains a fixed-size triage list of the largest development errors; its regex-derived flags do not count as manual coding.

`summary.json` records hashes, coverage, and package versions. `fits.json` records cutoffs and learned coefficient details. `formula_validation.json`, `term_inventory.json`, `ablation_deltas.csv`, `elementary_calibration.csv`, and the CSV breakdown/prediction files permit independent inspection.
