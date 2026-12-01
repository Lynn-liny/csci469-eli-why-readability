"""M0 length baseline: the number of word tokens in the explanation.

Run: python m0_word_count.py   (prints dev metrics through run_all.quick_report)
Word tokens use the same pattern as every M1 formula.
"""

import re

WORDS = re.compile(r"\b[\w]+(?:['’-][\w]+)*\b")


def word_count(row):
    """Number of word tokens; `row` is any dict with the text under "Explanation"."""
    return len(WORDS.findall(row["Explanation"]))


def main():
    import run_all

    run_all.quick_report(["word_count"])


if __name__ == "__main__":
    main()
