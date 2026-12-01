"""M1 New Dale-Chall (Dale and Chall 1948; Chall and Dale 1995).

Run: python m1_dale_chall.py   (prints dev metrics)
Uses the easy-word list shipped with textstat 0.7.13 (measures.easy_words)
and our own tokenizer and formula. Words are lowercased, curly apostrophes
normalized, exact matches only (no stemming).
"""

from functools import lru_cache
from importlib.metadata import distribution

from m1_flesch_kincaid import SENTENCE_END, WORDS


@lru_cache(maxsize=1)
def easy_words():
    """The Dale-Chall list of ~3,000 words familiar to U.S. 4th graders (textstat 0.7.13)."""
    package = distribution("textstat")
    if package.version != "0.7.13":
        raise ValueError("Install textstat==0.7.13 for the pinned Dale-Chall word list.")
    path = package.locate_file("textstat/resources/en/easy_words.txt")
    return frozenset(path.read_text(encoding="utf-8").lower().splitlines())


def dale_chall(text, easy_words):
    words = [word.lower().replace("’", "'") for word in WORDS.findall(text)]
    if not words:
        raise ValueError("Cannot score an explanation with no words.")
    sentences = sum(bool(WORDS.search(chunk)) for chunk in SENTENCE_END.split(text))
    difficult_percent = 100 * sum(word not in easy_words for word in words) / len(words)
    score = 0.1579 * difficult_percent + 0.0496 * len(words) / sentences
    return score + 3.6365 if difficult_percent > 5 else score


def main():
    import run_all

    run_all.quick_report(['dale_chall'])


if __name__ == "__main__":
    main()
