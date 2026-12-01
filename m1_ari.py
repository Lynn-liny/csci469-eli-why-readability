"""M1 Automated Readability Index (Kincaid et al. 1975), with the shared M1 counts.

Run: python m1_ari.py   (prints dev metrics)
"""

from m1_flesch_kincaid import SENTENCE_END, WORDS


def automated_readability_index(text):
    words = WORDS.findall(text)
    if not words:
        raise ValueError("Cannot score an explanation with no words.")
    # Count letters and digits inside word tokens and reuse M1 sentence boundaries.
    characters = sum(char.isalnum() for word in words for char in word)
    sentences = sum(bool(WORDS.search(chunk)) for chunk in SENTENCE_END.split(text))
    return 4.71 * characters / len(words) + 0.5 * len(words) / sentences - 21.43


def main():
    import run_all

    run_all.quick_report(['ari'])


if __name__ == "__main__":
    main()
