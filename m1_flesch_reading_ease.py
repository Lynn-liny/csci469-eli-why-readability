"""M1 Flesch Reading Ease (higher = easier), with the shared M1 counts.

Run: python m1_flesch_reading_ease.py   (prints dev metrics)
"""

from statistics import mean

from m1_flesch_kincaid import SENTENCE_END, WORDS, syllables


def reading_ease(text):
    """Compute Flesch Reading Ease using the same counts as Grade Level."""
    words = WORDS.findall(text)
    if not words:
        raise ValueError("Cannot score an explanation with no words.")
    sentences = sum(bool(WORDS.search(chunk)) for chunk in SENTENCE_END.split(text))
    return 206.835 - 1.015 * len(words) / sentences - 84.6 * mean(map(syllables, words))


def main():
    import run_all

    run_all.quick_report(["flesch_reading_ease"])


if __name__ == "__main__":
    main()
