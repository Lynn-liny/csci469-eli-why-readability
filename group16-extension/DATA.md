# Data and split provenance

`python prepare_data.py --download --data-dir data` downloads pinned upstream archives, checks their SHA-256 digests, and builds canonical JSONL and question-split manifests. Subsequently omit `--download` to reuse verified raw files. The script uses Python 3.11+ and only standard-library dependencies. The default companion split is stored in `legacy_human_question_splits.json`.

## ELI-Why

- [Main benchmark](https://huggingface.co/datasets/INK-USC/eli-why) and [human-perceived background companion](https://huggingface.co/datasets/INK-USC/eli-why-perceived-background-match), released under MIT. Cite [Joshi et al. (2025)](https://aclanthology.org/2025.findings-acl.1306/).
- The main release contains 13,392 distinct questions (6,217 STEM and 7,175 non-STEM). Keep four generators and three audience-conditioned variants and exclude the default and retrieved-web responses.
- Preserve the project's pre-existing group split of the 400 human-labeled questions (200 train, 80 dev, 120 test). Draw 800 additional questions without replacement from the remaining release (400 train, 160 dev, 240 test), with split-specific domain quotas proportional to the full release and seed 469. Reject question variants that differ only in case, whitespace, or Unicode compatibility forms. Questions are indivisible, so all 12 explanations of a question remain in one split. The final groups are 600 / 240 / 360 questions (7,200 / 2,880 / 4,320 explanations).
- Match companion labels using question, intended level, and explanation text. A normalized-text match is permitted for whitespace/Unicode, but all 1,200 labels in this pinned version in fact matched verbatim and uniquely to GPT-4. No released human scores exist here for the other three generators. The perceived evaluation therefore uses 600 / 240 / 360 GPT-4 explanations and is not a four-generator comparison. Intended-level evaluation uses all four generators and measures control, not perceived correctness.
- The 100 classroom Sheet A rows all match the companion evaluation items. The 71 train and 29 dev items do not include test questions. AI-generated labels on these same rows belong in a separate diagnostic or model-judge field, never as a second human rater.

## OneStopEnglish

- [Official repository](https://github.com/nishkalavallabhi/OneStopEnglishCorpus), CC BY-SA 4.0. Cite [Vajjala and Lučić (2018)](https://aclanthology.org/W18-0535/).
- Reconstruct 567 texts for 189 matched articles from the publisher's paired CSV files, preserving punctuation and paragraph boundaries and dropping the CSV class header. This avoids class headers and punctuation differences observed in the alternate separated-text export. Retain all three original labels (Elementary, Intermediate, Advanced), which are ordinal, not equivalent to ELI-Why's US school levels.
- Use 95 / 37 / 57 article groups in train / dev / test, respectively, with seed 469. All 567 normalized texts are distinct. Comparisons with ELI-Why cannot isolate human authorship, as genre, length, and labels differ.
