#!/usr/bin/env python3
"""Pin, verify, group-split, and normalize ELI-Why and OneStopEnglish."""

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import random
import re
import shutil
import unicodedata
from urllib.request import urlopen
import zipfile


SOURCE_FILES = {
    "eli_why_raw.jsonl": (
        "https://huggingface.co/datasets/INK-USC/eli-why/resolve/3e763204a980ee6e86bb0148504d86e0f35e0f8f/eli-why.jsonl",
        "e3844bd2bd7ddaea3af3de6907c3a771fa7e1e8e779198d390f12771bb27f7cb",
    ),
    "eli_why_perceived_raw.jsonl": (
        "https://huggingface.co/datasets/INK-USC/eli-why-perceived-background-match/resolve/aa89f444f176eafa00f4c5c75e1d66746c1b60bf/perceived_background_match_with_explanations.jsonl",
        "c153e1e01a681d144ff358e8e8e003f8e6d6b35200ef629662e04b233ca41e9e",
    ),
    "onestopenglish_raw.zip": (
        "https://codeload.github.com/nishkalavallabhi/OneStopEnglishCorpus/zip/37f8db3945cd2f3cc0caafe45674147b224349be",
        "4f57d7b4e91a0990623b175e5c7a0b44aa3c622fb131f3c3d2efa2e4aa389739",
    ),
}
LEGACY_SPLITS = Path(__file__).with_name("legacy_human_question_splits.json")
SEED = 469
ELI_SIZE = {"train": 600, "dev": 240, "test": 360}
OSE_SIZE = {"train": 95, "dev": 37, "test": 57}
SOURCE_LEVELS = {"Elementary": "Elementary School", "High School": "High School", "Graduate": "Graduate School"}
GENERATORS = {"GPT4": "GPT-4", "Llama3.2": "Llama-3.2", "Qwen2.5": "Qwen-2.5", "R1_Distilled_Llama": "R1-Distilled-Llama"}


def sha256(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def verified_file(directory, name, download):
    url, checksum = SOURCE_FILES[name]
    path = directory / name
    if not path.exists() and download:
        tmp = path.with_suffix(path.suffix + ".part")
        try:
            with urlopen(url, timeout=120) as source, tmp.open("wb") as out:
                shutil.copyfileobj(source, out, length=1024 * 1024)
            if sha256(tmp) != checksum:
                raise ValueError(f"Source checksum mismatch: {url}")
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)
    if not path.exists():
        raise FileNotFoundError(f"Missing {path}; run with --download to fetch the pinned source.")
    if sha256(path) != checksum:
        raise ValueError(f"Checksum mismatch: {path}")
    return path


def jsonl(path):
    with path.open(encoding="utf-8") as source:
        for line in source:
            if line.strip():
                yield json.loads(line)


def write_jsonl(path, rows):
    with path.open("w", encoding="utf-8", newline="\n") as out:
        for row in rows:
            out.write(json.dumps(row, ensure_ascii=False) + "\n")


def normalize_text(text):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", text)).strip()


def complete(row):
    return all(isinstance(row.get(f"{model} {level}"), str) and row[f"{model} {level}"].strip()
               for model in GENERATORS for level in SOURCE_LEVELS.values())


def group_id(prefix, source_id):
    return prefix + "-" + hashlib.sha256(source_id.encode("utf-8")).hexdigest()


def proportional_quota(total, domains):
    denom = sum(domains.values())
    quotas = {d: total * n // denom for d, n in domains.items()}
    order = sorted(domains, key=lambda d: (-(total * domains[d] % denom), d))
    for d in order[:total - sum(quotas.values())]:
        quotas[d] += 1
    return quotas


def eli_rows(full_path, human_path, legacy_path):
    full = {}
    for row in jsonl(full_path):
        question = row["Question"]
        if question in full:
            raise ValueError(f"Duplicate ELI-Why question: {question!r}")
        full[question] = row
    full_domain_sizes = Counter(row["Domain"] for row in full.values())

    labels = {}
    human_q = defaultdict(set)
    for row in jsonl(human_path):
        q = row["Question"]
        intended = row["Intended Educational Background"]
        perceived = row["Perceived Educational Background"]
        if perceived not in SOURCE_LEVELS or intended not in SOURCE_LEVELS or intended in human_q[q]:
            raise ValueError(f"Unexpected or duplicate human label for {q!r}, {intended!r}")
        human_q[q].add(intended)
        candidates = [model for model in GENERATORS
                      if normalize_text(full[q][f"{model} {SOURCE_LEVELS[intended]}"]) == normalize_text(row["Explanation"])]
        if len(candidates) != 1:
            raise ValueError(f"Expected exactly one generator for {q!r} {intended!r}, found {candidates}")
        labels[q, candidates[0], intended] = perceived
    if len(labels) != 1200 or any(set(SOURCE_LEVELS) != vals for vals in human_q.values()):
        raise ValueError("Unexpected size or coverage in the official perceived-level companion")

    reserved = json.loads(legacy_path.read_text(encoding="utf-8"))
    if {s: len(qs) for s, qs in reserved.items()} != {"train": 200, "dev": 80, "test": 120}:
        raise ValueError("Unexpected sizes for the legacy human question split")
    seeded = {q: s for s, qs in reserved.items() for q in qs}
    if len(seeded) != sum(map(len, reserved.values())) or seeded.keys() != human_q.keys():
        raise ValueError("Legacy splits must partition exactly the released human questions")
    if any(not complete(full[q]) for q in seeded):
        raise ValueError("A human-annotated question lacks its complete model tuple")

    rng = random.Random(SEED)
    available = defaultdict(list)
    for q, row in sorted(full.items()):
        if q not in seeded and complete(row):
            available[row["Domain"]].append(q)
    for domain in sorted(available):
        rng.shuffle(available[domain])
    assignment = dict(seeded)
    seen = {normalize_text(q).casefold() for q in seeded}
    if len(seen) != len(seeded):
        raise ValueError("The legacy split contains case/whitespace-equivalent questions")
    for split, n in ELI_SIZE.items():
        quota = proportional_quota(n, full_domain_sizes)
        current = Counter(full[q]["Domain"] for q in reserved[split])
        for domain, target in sorted(quota.items()):
            add = target - current[domain]
            if not 0 <= add <= len(available[domain]):
                raise ValueError(f"Quota {split}/{domain} cannot be met")
            while add:
                if not available[domain]:
                    raise ValueError(f"Quota {split}/{domain} exhausted uniquely normalized questions")
                q = available[domain].pop()
                key = normalize_text(q).casefold()
                if key in seen:
                    continue
                seen.add(key)
                assignment[q] = split
                add -= 1
    if Counter(assignment.values()) != Counter(ELI_SIZE):
        raise ValueError("Unexpected split sizes")

    out = []
    for q, split in sorted(assignment.items()):
        raw = full[q]
        qid = group_id("eli", q)
        for model, generator in GENERATORS.items():
            for intended, original_level in SOURCE_LEVELS.items():
                row = {
                    "id": f"{qid}:{model}:{intended}", "question_id": qid,
                    "question": q, "domain": raw["Domain"], "discipline": raw["Discipline"],
                    "generator": generator, "intended_level": intended,
                    "text": raw[f"{model} {original_level}"], "split": split,
                    "perceived_level": labels.get((q, model, intended)),
                }
                out.append(row)
    return out, assignment, full_domain_sizes, sum(complete(row) for row in full.values())


def ose_rows(path):
    original_levels = ("Elementary", "Intermediate", "Advanced")
    articles = {}
    with zipfile.ZipFile(path) as archive:
        for item in sorted(archive.namelist()):
            location = PurePosixPath(item)
            if len(location.parts) != 3 or location.parts[1] != "Texts-Together-OneCSVperFile" or location.suffix != ".csv":
                continue
            reader = csv.reader(io.StringIO(archive.read(item).decode("cp1252"), newline=""))
            if tuple(cell.strip() for cell in next(reader)[:3]) != original_levels:
                raise ValueError(f"Incorrect level header in {item}")
            paragraphs = [[], [], []]
            for cells in reader:
                if len(cells) < 3 or any(cell.strip() for cell in cells[3:]):
                    raise ValueError(f"Malformed paragraph in {item}")
                for i, cell in enumerate(cells[:3]):
                    if cell.strip():
                        paragraphs[i].append(re.sub(r"\s+", " ", cell).strip())
            if not all(paragraphs) or location.stem in articles:
                raise ValueError(f"Incomplete or duplicate article: {location.stem}")
            articles[location.stem] = tuple("\n\n".join(p) for p in paragraphs)
    if len(articles) != sum(OSE_SIZE.values()):
        raise ValueError("Unexpected OneStopEnglish article count")
    titles = sorted(articles)
    random.Random(SEED).shuffle(titles)
    mapping = {}
    cursor = 0
    for split, n in OSE_SIZE.items():
        mapping.update({q: split for q in titles[cursor:cursor + n]})
        cursor += n
    rows = []
    for title, texts in sorted(articles.items()):
        qid = group_id("ose", title)
        for source, article in zip(original_levels, texts):
            rows.append({
                "id": f"{qid}:{source}", "question_id": qid, "question": title,
                "domain": "news", "generator": "Human editors", "intended_level": source,
                "source_level": source, "text": article, "split": mapping[title], "perceived_level": None,
            })
    return rows, mapping


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--human-splits", type=Path, default=LEGACY_SPLITS)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    target = args.data_dir
    target.mkdir(parents=True, exist_ok=True)
    verified = {name: verified_file(target, name, args.download) for name in SOURCE_FILES}
    eli, eli_groups, domains, n_complete = eli_rows(verified["eli_why_raw.jsonl"], verified["eli_why_perceived_raw.jsonl"], args.human_splits)
    ose, ose_groups = ose_rows(verified["onestopenglish_raw.zip"])
    write_jsonl(target / "eli_why_1200q.jsonl", eli)
    write_jsonl(target / "onestopenglish_189q.jsonl", ose)
    question_domain = {r["question"]: r["domain"] for r in eli}
    split_manifest = {
        "eli_why": {s: sorted(q for q, a in eli_groups.items() if a == s) for s in ELI_SIZE},
        "onestopenglish": {s: sorted(q for q, a in ose_groups.items() if a == s) for s in OSE_SIZE},
    }
    (target / "question_splits.json").write_text(json.dumps(split_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    manifest = {
        "seed": SEED,
        "sources": {name: {"url": url, "sha256": digest} for name, (url, digest) in SOURCE_FILES.items()},
        "full_eli_question_domains": domains,
        "complete_eli_questions": n_complete,
        "eli_question_counts": Counter(eli_groups.values()),
        "eli_explanation_counts": Counter(r["split"] for r in eli),
        "eli_domains_by_split": {s: Counter(question_domain[q] for q in qs) for s, qs in split_manifest["eli_why"].items()},
        "eli_human_label_counts": Counter(r["split"] for r in eli if r["perceived_level"] is not None),
        "eli_human_label_generators": Counter(r["generator"] for r in eli if r["perceived_level"] is not None),
        "ose_article_counts": Counter(ose_groups.values()),
        "ose_text_counts": Counter(r["split"] for r in ose),
        "ose_level_order": ["Elementary", "Intermediate", "Advanced"],
    }
    (target / "data_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
