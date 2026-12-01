"""The three corpora of the study, loaded into one row format with fixed splits.

P    Perceived set. The ELI-Why perceived-background-match release: 1,200 GPT-4
     explanations (400 questions x 3 intended levels), each with the majority
     perceived level of three crowd annotators who did not know the intended
     level. Joined with the full ELI-Why release for Domain and Discipline.
     Split by question 200/80/120 with seed 469 (the split used since the
     start of the project, see m0_majority.split_by_question).
G    Generator sample. 1,200 further ELI-Why questions (none of the 400 P
     questions), 600 STEM and 600 non-STEM, each with the Elementary, High
     School and Graduate explanation of all four generators: 14,400 texts.
     Split by question 600/240/360 (300/120/180 per domain), seed 469.
     Questions where any of the 12 texts has fewer than MIN_WORDS words
     (degenerate generations such as "Music can") are not eligible.
OSE  OneStopEnglish (Vajjala and Lucic 2018): 189 news articles, each
     rewritten at Elementary, Intermediate and Advanced level by editors.
     Split by article 95/38/56, seed 469. Levels are mapped onto the same
     0/1/2 ordinal scale as ELI-Why.

Every row is a dict:
  id, corpus, split, group (question or article; the unit of every split,
  fold and bootstrap), question, text (normalized, used by every measure),
  raw (original text), intended (0/1/2), perceived (0/1/2 or None),
  generator, domain, discipline.

Text normalization (normalize) is applied once, before any measure: markdown
emphasis and list or heading markers are removed, and every non-empty line
becomes its own sentence (a period is added if the line has no final
punctuation). Without it, list items without periods would merge into one
long "sentence" for every sentence-based formula.
"""

import hashlib
import json
import random
import re
import subprocess
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SEED = 469
LEVELS = ("Elementary", "High School", "Graduate")
OSE_LEVELS = ("Elementary", "Intermediate", "Advanced")
GENERATORS = ("GPT4", "Llama3.2", "Qwen2.5", "R1_Distilled_Llama")
GENERATOR_NAMES = {
    "GPT4": "GPT-4",
    "Llama3.2": "Llama-3.2-3B",
    "Qwen2.5": "Qwen2.5-14B",
    "R1_Distilled_Llama": "R1-Distill-Llama-8B",
}
FULL_LEVEL_NAMES = ("Elementary School", "High School", "Graduate School")
MIN_WORDS = 10

SOURCES = {
    "P": (
        "https://huggingface.co/datasets/INK-USC/eli-why-perceived-background-match"
        "/resolve/aa89f444f176eafa00f4c5c75e1d66746c1b60bf/"
        "perceived_background_match_with_explanations.jsonl"
    ),
    "ELI-Why": (
        "https://huggingface.co/datasets/INK-USC/eli-why"
        "/resolve/3e763204a980ee6e86bb0148504d86e0f35e0f8f/eli-why.jsonl"
    ),
    "OSE": "https://github.com/nishkalavallabhi/OneStopEnglishCorpus.git",
}
OSE_COMMIT = "37f8db3945cd2f3cc0caafe45674147b224349be"
CACHE = {
    "P": DATA / "perceived_background_match.jsonl",
    "ELI-Why": DATA / "eli-why.jsonl",
    "OSE": DATA / "ose",
}

WORDS = re.compile(r"\b[\w]+(?:['’-][\w]+)*\b")
_MARKER = re.compile(r"^(?:#{1,6}\s*|[-*•+]\s+|\(?\d{1,2}[.)]\s+|[a-z][.)]\s+)")
_EMPHASIS = re.compile(r"\*\*|__|(?<![\w*])\*(?=\S)|(?<=\S)\*(?![\w*])")
_FINAL = re.compile(r"""[.!?]['"’”)\]]*$""")


def normalize(text):
    """Strip markdown and make every non-empty line a sentence."""
    lines = []
    for line in text.replace("﻿", "").replace("\r", "\n").split("\n"):
        line = _EMPHASIS.sub("", _MARKER.sub("", line.strip())).strip()
        if not WORDS.search(line):
            continue
        if line.endswith((":", ";", ",")):
            line = line[:-1].rstrip()
        if not _FINAL.search(line):
            line += "."
        lines.append(line)
    return " ".join(lines)


def _download(url, path):
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with urlopen(url, timeout=600) as response:
            path.write_bytes(response.read())
    return path.read_bytes()


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=1)
def _full_eliwhy():
    raw = _download(SOURCES["ELI-Why"], CACHE["ELI-Why"])
    rows = [json.loads(line) for line in raw.splitlines() if line.strip()]
    return {row["Question"]: row for row in rows}, _sha256(raw)


def _row(corpus, split, group_index, group, question, raw, intended, perceived=None,
         generator="GPT4", domain=None, discipline=None, level_tag=None):
    tag = level_tag if level_tag is not None else intended
    gen = "" if corpus != "G" else f"-{generator}"
    return {
        "id": f"{corpus}-{split}-{group_index:03d}{gen}-{tag}",
        "corpus": corpus,
        "split": split,
        "group": f"{corpus}:{group}",
        "question": question,
        "text": normalize(raw),
        "raw": raw,
        "intended": intended,
        "perceived": perceived,
        "generator": generator,
        "domain": domain,
        "discipline": discipline,
    }


@lru_cache(maxsize=1)
def load_p():
    """P rows (all splits), the question splits and the source hash."""
    from m0_majority import split_by_question

    raw = _download(SOURCES["P"], CACHE["P"])
    source = [json.loads(line) for line in raw.splitlines() if line.strip()]
    splits, _, _ = split_by_question(source)
    splits = {**splits}
    full, _ = _full_eliwhy()
    where = {q: (name, i) for name, qs in splits.items() for i, q in enumerate(qs)}
    rows = []
    for item in source:
        split, index = where[item["Question"]]
        meta = full[item["Question"]]
        rows.append(_row(
            "P", split, index, item["Question"], item["Question"], item["Explanation"],
            LEVELS.index(item["Intended Educational Background"]),
            LEVELS.index(item["Perceived Educational Background"]),
            "GPT4", meta["Domain"], meta["Discipline"].strip(),
        ))
        rows[-1]["justifications"] = item.get("Annotator Justifications", "")
    rows.sort(key=lambda r: r["id"])
    return rows, splits, _sha256(raw)


def _eligible(record):
    return all(
        len(WORDS.findall(normalize(record.get(f"{g} {level}") or ""))) >= MIN_WORDS
        for g in GENERATORS for level in FULL_LEVEL_NAMES
    )


@lru_cache(maxsize=1)
def load_g():
    """G rows (all splits), the question splits and the source hash."""
    full, digest = _full_eliwhy()
    _, p_splits, _ = load_p()
    excluded = {q for qs in p_splits.values() for q in qs}
    pool = defaultdict(list)
    for question, record in full.items():
        if question not in excluded and _eligible(record):
            pool[record["Domain"]].append(question)
    rng = random.Random(SEED)
    splits = {"train": [], "dev": [], "test": []}
    for domain in ("STEM", "non-STEM"):
        questions = sorted(pool[domain])
        rng.shuffle(questions)
        chosen = questions[:600]
        splits["train"] += chosen[:300]
        splits["dev"] += chosen[300:420]
        splits["test"] += chosen[420:600]
    splits = {name: sorted(qs) for name, qs in splits.items()}
    rows = []
    for split, questions in splits.items():
        for index, question in enumerate(questions):
            record = full[question]
            for generator in GENERATORS:
                for level, name in enumerate(FULL_LEVEL_NAMES):
                    rows.append(_row(
                        "G", split, index, question, question, record[f"{generator} {name}"],
                        level, None, generator, record["Domain"], record["Discipline"].strip(),
                    ))
    eligible = {d: len(qs) for d, qs in pool.items()}
    return rows, splits, digest, eligible


def _ensure_ose():
    path = CACHE["OSE"]
    if not (path / "Texts-SeparatedByReadingLevel").exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "--filter=blob:none", "--sparse", "-q",
                        SOURCES["OSE"], str(path)], check=True)
        subprocess.run(["git", "-C", str(path), "sparse-checkout", "set",
                        "Texts-SeparatedByReadingLevel"], check=True)
        subprocess.run(["git", "-C", str(path), "checkout", "-q", OSE_COMMIT], check=True)
    commit = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"],
                            capture_output=True, text=True).stdout.strip()
    return path / "Texts-SeparatedByReadingLevel", commit


@lru_cache(maxsize=1)
def load_ose():
    """OSE rows (all splits), the article splits and the corpus commit."""
    base, commit = _ensure_ose()
    folders = (("Ele-Txt", "ele"), ("Int-Txt", "int"), ("Adv-Txt", "adv"))
    texts = defaultdict(dict)
    for level, (folder, suffix) in enumerate(folders):
        for path in sorted((base / folder).glob(f"*-{suffix}.txt")):
            title = path.name[: -len(f"-{suffix}.txt")]
            texts[title][level] = path.read_text(encoding="utf-8-sig")
    articles = sorted(t for t, versions in texts.items() if len(versions) == 3)
    rng = random.Random(SEED)
    shuffled = articles[:]
    rng.shuffle(shuffled)
    splits = {"train": sorted(shuffled[:95]), "dev": sorted(shuffled[95:133]),
              "test": sorted(shuffled[133:])}
    rows = []
    for split, titles in splits.items():
        for index, title in enumerate(titles):
            for level in range(3):
                rows.append(_row("OSE", split, index, title, title, texts[title][level],
                                 level, None, "human (editor)", "news", None))
    return rows, splits, commit


def load_all():
    """{corpus: rows} plus a provenance record (sources, hashes, split sizes)."""
    p_rows, p_splits, p_hash = load_p()
    g_rows, g_splits, g_hash, eligible = load_g()
    o_rows, o_splits, o_commit = load_ose()
    provenance = {
        "seed": SEED,
        "P": {"source": SOURCES["P"], "sha256": p_hash,
              "questions": {k: len(v) for k, v in p_splits.items()}},
        "G": {"source": SOURCES["ELI-Why"], "sha256": g_hash,
              "eligible_questions_by_domain": eligible,
              "questions": {k: len(v) for k, v in g_splits.items()}},
        "OSE": {"source": SOURCES["OSE"], "commit": o_commit,
                "articles": {k: len(v) for k, v in o_splits.items()}},
    }
    splits = {"P": p_splits, "G": g_splits, "OSE": o_splits}
    return {"P": p_rows, "G": g_rows, "OSE": o_rows}, splits, provenance


def write_splits(path=ROOT / "outputs" / "splits.json"):
    _, splits, provenance = load_all()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"provenance": provenance, "splits": splits},
                               ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return provenance


if __name__ == "__main__":
    provenance = write_splits()
    print(json.dumps(provenance, indent=2))
    corpora, _, _ = load_all()
    for name, rows in corpora.items():
        print(name, len(rows), Counter((r["split"]) for r in rows),
              Counter(r["domain"] for r in rows))
