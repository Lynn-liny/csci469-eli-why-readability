# Original team repository, frozen-baseline run

This is a local run of the unchanged `final_test.py` from [commit 60690599331703fd3b9f7b8dae6a99705d8eee5d](https://github.com/Lynn-liny/csci469-eli-why-readability/tree/60690599331703fd3b9f7b8dae6a99705d8eee5d). `TEST_RUN_LOG.json` and the two `test_*` files are the original script outputs. No change was made to that repository's tracked files or remote. The defined-term ratio was retained as implemented at this commit, rather than revised in response to test results.

The unchanged baseline loads the pinned perceived-background companion into `data/perceived_background_match.jsonl` (SHA-256 `c153e1e01a681d144ff358e8e8e003f8e6d6b35200ef629662e04b233ca41e9e`). It independently recreates the seed-469 split by question, 200/80/120 groups and 600/240/360 explanations in train/dev/test. One explanation per intended level per question is present. All explanations are GPT-4 by exact text join to the full ELI-Why source. It learns two thresholds to maximize training accuracy separately for each label target, keeping the thresholds fixed on test. For M3 training scores, it uses five question folds to cross-fit the term inventory, then applies the full training inventory to development/test. These choices differ from the complementary full-sample pipeline, so treat its four-generator intended-label analysis as a separate experiment.

The run used Python 3.12.14, `textstat==0.7.13`, `wordfreq==3.1.1`, `nltk==3.10.4`, plus the `averaged_perceptron_tagger_eng` (ZIP SHA-256 `6025f530624335c67d6547d44757b357b4e79bae030a0383e9887a92c1718f0b`) and `cmudict` (ZIP SHA-256 `d07cca47fd72ad32ea9d8ad1219f85301eeaf4568f8b6b73747506a71fb5afd6`) NLTK resources. The repository-relative invocation was `python -u final_test.py --confirm-final --output ../eliwhy_project/results/team_reproduction`.

## Main takeaways

| Target | Representative measure | Accuracy | Macro-F1 | Spearman ρ |
| --- | --- | ---: | ---: | ---: |
| Human-perceived | High School majority (separate label count) | 59.17% | 0.248 | — |
| Human-perceived | Word count | 65.56% | 0.425 | 0.590 |
| Human-perceived | SMOG | 67.50% | 0.450 | 0.452 |
| Human-perceived | Flesch–Kincaid | 66.67% | 0.491 | 0.482 |
| Human-perceived | Term density | 65.56% | 0.442 | 0.369 |
| Human-perceived | Undefined term density | 64.44% | 0.444 | 0.381 |
| Human-perceived | Defined-term ratio | 29.17% | 0.316 | 0.138 |
| Intended (GPT-4 subset) | Word count | 64.44% | 0.646 | 0.716 |

The accuracy winner, macro-F1 winner, and rank winner differ. SMOG led the unchanged single-score registry on primary accuracy, Flesch–Kincaid on primary macro-F1, and word count on primary Spearman ρ. The reported winners are numerical comparisons, not significance claims. Only 44/360 primary test labels are Graduate; several otherwise high-accuracy scores rarely predict that class. No classifier or judge is included in this frozen registry.

## Git evidence

The 15 commits reachable from the frozen merge contain 11 with Git author display name Lynn and 4 with display name Claude. Commits directly labeled as Lynn's add the majority/word-count baselines and Flesch–Kincaid, Flesch Reading Ease, ARI and Dale–Chall implementations or reproduction notes; Lynn is the author label on the PR #1 merge. Commits labeled Claude add the shared evaluator, SMOG/Coleman–Liau and textstat validation, M2/M3 and error analysis, secondary analyses and the final-test harness, and the progress summary. Git display names establish checked-in history only, not independent authorship or contributions that occurred outside this repository.
