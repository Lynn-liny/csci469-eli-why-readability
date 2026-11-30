#!/usr/bin/env python3
"""Audit the normalized OneStopEnglish control and run the shared evaluator.

Run prepare_data.py first. The control uses the author's parallel CSV material
and editorial language-learner tiers, not ELI-Why's perceived school levels.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import subprocess
import sys


LEVELS = {"Elementary", "Intermediate", "Advanced"}
ARTICLE_COUNTS = {"train": 95, "dev": 37, "test": 57}
REPOSITORY = "https://github.com/nishkalavallabhi/OneStopEnglishCorpus"
COMMIT = "37f8db3945cd2f3cc0caafe45674147b224349be"
PAPER = "https://aclanthology.org/W18-0535/"
LICENSE = "https://creativecommons.org/licenses/by-sa/4.0/"


def audit_input(path: Path) -> dict:
    payload = path.read_bytes()
    rows = [json.loads(line) for line in payload.splitlines() if line.strip()]
    groups = defaultdict(list)
    text_hashes = set()
    ids = set()
    for row in rows:
        grouped_key = row["question_id"]
        groups[grouped_key].append(row)
        if row.get("perceived_level") is not None:
            raise ValueError(f"{row['id']} unexpectedly includes a perceived label")
        if row["id"] in ids:
            raise ValueError(f"Duplicate row ID: {row['id']}")
        ids.add(row["id"])
        plain = " ".join(row["text"].split())
        if not plain:
            raise ValueError(f"Empty text: {row['id']}")
        text_digest = hashlib.sha256(plain.encode("utf-8")).hexdigest()
        if text_digest in text_hashes:
            raise ValueError(f"Duplicate normalized source text: {row['id']}")
        text_hashes.add(text_digest)
    split_sizes: Counter = Counter()
    for key, group in groups.items():
        split_ids = {row["split"] for row in group}
        if len(split_ids) != 1:
            raise ValueError(f"Source article crosses split boundary: {key}")
        if len(group) != 3 or {row["intended_level"] for row in group} != LEVELS:
            raise ValueError(f"Expected one of each actual OneStopEnglish tier at {key}")
        split_sizes[split_ids.pop()] += 1
    if split_sizes != ARTICLE_COUNTS:
        raise ValueError(f"Wrong group counts: {dict(split_sizes)}")
    return {
        "paper": PAPER,
        "repository": REPOSITORY,
        "source_commit": COMMIT,
        "license": LICENSE,
        "input_sha256": hashlib.sha256(payload).hexdigest(),
        "split_unit": "source article with all three edited versions kept together",
        "article_counts": dict(split_sizes),
        "text_counts": dict(Counter(row["split"] for row in rows)),
        "exact_duplicates_after_whitespace_normalization": 0,
        "label_note": "Editorial Elementary / Intermediate / Advanced are ordered learner tiers, not school grades or perceived outcomes.",
        "comparison_note": "Compare with ELI-Why intended levels, with thresholds calibrated separately per corpus. Differences do not isolate an effect of AI generation.",
        "source_variant_note": "Use all three tiers from the same official paired CSV format, not the alternate TXT version. The latter includes a duplicated elementary article and some Intermediate files with punctuation removed.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("data/onestopenglish_189q.jsonl"))
    parser.add_argument("--output", type=Path, default=Path("eliwhy_project/control_results"))
    parser.add_argument("--audit-only", action="store_true")
    args = parser.parse_args()
    audit = audit_input(args.input)
    if not args.audit_only:
        cmd = [sys.executable, str(Path(__file__).with_name("experiment.py")), "--input", str(args.input),
               "--output", str(args.output), "--corpus", "control", "--evaluate", "dev", "test"]
        subprocess.run(cmd, check=True)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "input_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()
