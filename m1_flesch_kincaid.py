"""M1 Flesch-Kincaid Grade Level, and the word, sentence and syllable rules
that every M1 formula shares.

Run: python m1_flesch_kincaid.py   (prints dev metrics through run_all.quick_report)
Syllables: vowel groups per alphabetic run, minus a silent final "e"
(except consonant + "le"), at least one per word. Sentences end at . ! ?
followed by optional closing quotes or brackets and whitespace.
"""

import re
from statistics import mean

WORDS = re.compile(r"\b[\w]+(?:['’-][\w]+)*\b")
SENTENCE_END = re.compile(r"""[.!?]+['"’”)]*(?=\s|$)""")
VOWELS = re.compile(r"[aeiouy]+")


def syllables(word):
    parts = re.findall(r"[a-z]+", word.lower())
    count = 0
    for part in parts:
        groups = len(VOWELS.findall(part))
        consonant_le = re.search(r"[^aeiouy]le$", part)
        if groups > 1 and part.endswith("e") and not consonant_le:
            groups -= 1
        count += max(1, groups)
    return max(1, count)


def grade_level(text):
    words = WORDS.findall(text)
    if not words:
        raise ValueError("Cannot score an explanation with no words.")
    sentences = sum(bool(WORDS.search(chunk)) for chunk in SENTENCE_END.split(text))
    return 0.39 * len(words) / sentences + 11.8 * mean(map(syllables, words)) - 15.59


def main():
    import run_all

    run_all.quick_report(["flesch_kincaid"])


if __name__ == "__main__":
    main()
