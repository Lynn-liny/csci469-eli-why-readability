"""Formula, linguistic and train-only term features for the ELI-Why experiment."""
from collections import Counter
from functools import lru_cache
from importlib.metadata import distribution
import math
import re

import numpy as np


TOKEN = re.compile(r"[^\W_]+(?:['’\-][^\W_]+)*", re.UNICODE)
SENTENCE_END = re.compile(r"""[.!?]+['"’”)]*(?=\s|$)|\n+""")
LIST_MARK = re.compile(r"(?m)^\s*(?:[-*•]|\d+[.)])\s+")
VOWELS = re.compile(r"[aeiouy]+")
ANALOGY = re.compile(r"\b(?:imagine|like a|just like|similar to|think of it as|as if)\b", re.I)
DEFINER = re.compile(r"^\s*(?:,\s*)?(?:(?:(?:which|that)\s+)?(?:means?|refers?\s+to)|(?:is|are|was|were)\s+(?:a|an|the))\b", re.I)
DOTTED_ABBR = re.compile(r"\b(?:Mr|Mrs|Dr|Prof|U\.S|e\.g|i\.e|vs|etc)\.", re.I)
NP_WORDS = {"NN", "NNS", "NNP", "NNPS", "JJ", "JJR", "JJS", "VBG", "VBN", "CD"}
TAGS = {"NN": "noun", "JJ": "adjective", "VB": "verb", "RB": "adverb", "PR": "pronoun", "IN": "prep"}
PACKAGE_VERSIONS = {"textstat": "0.7.13", "nltk": "3.9.2", "wordfreq": "3.1.1"}
M1 = ["flesch_reading_ease", "flesch_kincaid", "dale_chall", "smog", "coleman_liau", "ari"]
M2 = ["mean_zipf_frequency", "mean_log_frequency_rank", "type_token_ratio", "mean_word_length", "rare_5000_share",
      "pos_noun", "pos_adjective", "pos_verb", "pos_adverb", "pos_pronoun", "pos_prep",
      "mean_noun_chunk_length", "noun_chunk_token_share"]
M3 = ["term_density", "defined_term_ratio", "undefined_term_density"]
DIRECTION = {"flesch_reading_ease": -1, "mean_zipf_frequency": -1, "defined_term_ratio": -1}


@lru_cache(maxsize=100_000)
def syllables(word):
    """Frozen English heuristic, including silent-e and common endings."""
    parts = re.findall(r"[a-z]+", word.lower())
    counts = []
    for w in parts:
        n = len(VOWELS.findall(w))
        if n > 1 and w.endswith("e") and not re.search(r"[^aeiouy]le$", w):
            n -= 1
        if n > 1 and w.endswith(("ed", "es")) and not re.search(r"(?:[td]ed|[sxz]es|[cs]hes|ges)$", w):
            n -= 1
        counts.append(max(1, n))
    return max(1, sum(counts))


def segments(text):
    study_text = LIST_MARK.sub("", text)
    study_text = DOTTED_ABBR.sub(lambda m: m[0].replace(".", "∴"), study_text)
    for chunk in SENTENCE_END.split(study_text):
        chunk = chunk.replace("∴", ".")
        matches = list(TOKEN.finditer(chunk))
        if matches:
            yield chunk, [(m[0], m.end()) for m in matches]


def normalize(w):
    return w.lower().replace("’", "'")


def load_language_resources():
    import nltk
    from wordfreq import top_n_list, zipf_frequency
    easy_path = distribution("textstat").locate_file("textstat/resources/en/easy_words.txt")
    easy = frozenset(easy_path.read_text(encoding="utf8").lower().splitlines())
    rank = {w: i for i, w in enumerate(top_n_list("en", 50000), 1)}
    tagger = nltk.tag.PerceptronTagger(lang="eng")
    return easy, rank, tagger, lru_cache(maxsize=100_000)(lambda w: zipf_frequency(w, "en"))


def noun_chunks(tokens, tags):
    """Contiguous modifier+noun spans ending in a Penn-tagged noun; no parser claim."""
    start = None
    end = None
    for i, (token, tag) in enumerate(zip(tokens, tags)):
        if tag in NP_WORDS:
            if start is None:
                start = i
            if tag.startswith("NN"):
                end = i + 1
        else:
            if end is not None:
                yield start, end
            start = end = None
    if end is not None:
        yield start, end


def featurize(text, resources):
    easy, rank, tagger, zipf = resources
    words, parts, candidates, spans = [], [], set(), []
    pos_counts = Counter()
    chunks = 0
    for chunk, matches in segments(text):
        raw = [w for w, _ in matches]
        toks = [normalize(w) for w in raw]
        tags = [pos for _, pos in tagger.tag(raw)]
        pos_counts.update(TAGS.get(p[:2], "other") for p in tags)
        offset = len(words)
        for left, right in noun_chunks(toks, tags):
            chunks += 1
            spans.append(right - left)
            # Candidate heads with up to two contiguous modifiers.
            for i in range(max(left, right - 3), right):
                term = tuple(toks[i:right])
                if (term[-1] not in easy and term[-1].isalpha() and len(term[-1]) >= 3
                        and all(t.isalpha() for t in term)):
                    candidates.add(term)
        words.extend(toks)
        parts.append((chunk, matches, offset))
    w, s = len(words), len(parts)
    if not w:
        raise ValueError("Text contains no word tokens")
    mul_syll = [syllables(x) for x in words]
    chars = sum(sum(c.isalnum() for c in x) for x in words)
    letters = sum(sum(c.isalpha() for c in x) for x in words)
    diff = 100 * sum(x not in easy for x in words) / w
    vals = {
        "word_count": w,
        "words_per_sentence": w/s,
        "flesch_reading_ease": 206.835 - 1.015*w/s - 84.6*sum(mul_syll)/w,
        "flesch_kincaid": .39*w/s + 11.8*sum(mul_syll)/w - 15.59,
        "dale_chall": .1579*diff + .0496*w/s + (3.6365 if diff > 5 else 0),
        "smog": 1.043 * math.sqrt(30 * sum(k >= 3 for k in mul_syll)/s) + 3.1291,
        "coleman_liau": .0588*(100*letters/w) - .296*(100*s/w) - 15.8,
        "ari": 4.71*chars/w + .5*w/s - 21.43,
        "mean_zipf_frequency": float(np.mean([zipf(x) for x in words])),
        "mean_log_frequency_rank": float(np.mean([math.log(rank.get(x, 50001)) for x in words])),
        "type_token_ratio": len(set(words))/w,
        "mean_word_length": chars/w,
        "rare_5000_share": sum(rank.get(x, 50001) > 5000 for x in words)/w,
        "mean_noun_chunk_length": sum(spans)/chunks if chunks else 0,
        "noun_chunk_token_share": sum(spans)/w,
        "sentence_count": s,
        "fewer_than_30_sentences": s < 30,
        "list_marker": bool(LIST_MARK.search(text)),
        "analogy_marker": bool(ANALOGY.search(text)),
    }
    vals.update({f"pos_{p}": pos_counts[p]/w for p in TAGS.values()})
    return vals, candidates, parts


def dunning_g2(a, n1, b, n2):
    total = n1+n2
    positive = a+b
    if not 0 < positive < total:
        return 0.
    rows = [(a, n1*positive/total), (n1-a, n1*(total-positive)/total),
            (b, n2*positive/total), (n2-b, n2*(total-positive)/total)]
    return 2*sum(o*math.log(o/e) for o,e in rows if o)


def learn_terms(rows_and_candidates, cap=1000):
    """Train-only contrast of document incidence, Graduate against Elementary."""
    fg, bg = Counter(), Counter()
    n1 = n2 = 0
    for intended, candidates in rows_and_candidates:
        if intended == 2:
            n1 += 1
            fg.update(candidates)
        elif intended == 0:
            n2 += 1
            bg.update(candidates)
    if not n1 or not n2:
        return {}, {"graduate_documents": n1, "elementary_documents": n2}
    scored = {}
    for term, a in fg.items():
        b = bg[term]
        if a >= 3 and a/n1 > b/n2:
            score = dunning_g2(a, n1, b, n2)
            if score >= 3.84:
                scored[term] = (score, a, b)
    inventory = dict(sorted(scored.items(), key=lambda p: (-p[1][0], -len(p[0]), p[0]))[:cap])
    return inventory, {"graduate_documents": n1, "elementary_documents": n2,
                       "candidate_inventory": len(scored), "retained": len(inventory)}


def term_features(parts, terms, w):
    total = defined_types = undefined_tokens = 0
    matches = {}
    for chunk, token_matches, _ in parts:
        tokens = [normalize(w) for w, _ in token_matches]
        i = 0
        while i < len(tokens):
            selected = None
            for k in (3,2,1):
                candidate = tuple(tokens[i:i+k])
                if len(candidate) == k and candidate in terms:
                    selected = candidate
                    break
            if selected is None:
                i += 1
                continue
            k = len(selected)
            defines = bool(DEFINER.search(chunk[token_matches[i+k-1][1]:]))
            matches[selected] = matches.get(selected, False) or defines
            total += k
            if not defines:
                undefined_tokens += k
            i += k
    defined_types = sum(matches.values())
    return {"term_density": total/w,
            "defined_term_ratio": defined_types/len(matches) if matches else 0.,
            "undefined_term_density": undefined_tokens/w,
            "term_type_count": len(matches)}


def validate_formulas(examples, seed):
    from textstat import textstat
    textstat.set_lang("en_US")
    n = min(100, len(examples))
    sample = np.random.default_rng(seed).choice(len(examples), n, replace=False)
    metrics = {}
    for name in M1:
        method = getattr(textstat, {"flesch_kincaid": "flesch_kincaid_grade",
                                    "ari": "automated_readability_index",
                                    "smog": "smog_index", "coleman_liau": "coleman_liau_index",
                                    "dale_chall": "dale_chall_readability_score"}.get(name, name))
        raw = np.array([examples[i][1][name] for i in sample], float)
        ref = np.array([method(examples[i][0]) for i in sample], float)
        delta = raw - ref
        from scipy.stats import spearmanr
        rho = float(spearmanr(raw, ref).statistic) if np.ptp(raw) and np.ptp(ref) else None
        metrics[name] = {"mean_signed_difference": float(delta.mean()), "mean_absolute_difference": float(abs(delta).mean()),
                         "spearman": rho}
    return {"n": n, "purpose": "Cross-check; implementation differences are expected given different tokenization and syllable counting.",
            "measures": metrics}
