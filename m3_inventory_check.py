"""Dev check behind an M3 design decision: which training texts build the term inventory.

Run: python m3_inventory_check.py   (dev only; writes outputs/dev/m3_inventory_check.{md,json})

M3 contrasts Graduate- and Elementary-intended training texts. Two sources
are possible for ELI-Why: P-train (GPT-4, 200 questions) and G-train (four
generators, 600 questions). This script scores the P dev texts (perceived
level) and the G dev texts (intended level) with inventories from both
sources, with and without the Dale-Chall familiar-word filter. It is the
analysis that made each corpus use its own training split.
"""

import json
from pathlib import Path

import corpora
import evaluation as ev
import m3_terminology as m3
from m2_features import noun_chunks, tagged

OUT = Path(__file__).resolve().parent / "outputs" / "dev"


def unfiltered_candidates(text):
    """The candidate rule before the familiar-word filter."""
    found = set()
    for sent in tagged(text):
        for word, tag in sent:
            if tag.startswith(("NN", "JJ")) and word.isalpha():
                found.add((m3._norm(word),))
    for chunk in noun_chunks(text):
        words = tuple(m3._norm(w) for w, t in chunk if t != "DT")
        for n in (2, 3):
            for i in range(len(words) - n + 1):
                found.add(words[i:i + n])
    return frozenset(found)


def main():
    corpus, _, _ = corpora.load_all()
    sp = lambda rows, s: [r for r in rows if r["split"] == s]
    p_dev, g_dev = sp(corpus["P"], "dev"), sp(corpus["G"], "dev")
    length = lambda rows: [len(corpora.WORDS.findall(r["text"])) for r in rows]
    filtered = m3.candidates
    results = []
    for filter_name, rule in (("familiar-word filter", filtered), ("no filter", unfiltered_candidates)):
        m3.candidates = rule
        for source in ("P", "G"):
            inventory = m3.build_inventory(sp(corpus[source], "train"))
            row = {"filter": filter_name, "source": f"{source}-train", "terms": len(inventory)}
            for name in ("term_density", "rare_term_density", "undefined_term_density"):
                p_scores = [m3.score_text(r["text"], inventory)[name] for r in p_dev]
                g_scores = [m3.score_text(r["text"], inventory)[name] for r in g_dev]
                p_gold = [r["perceived"] for r in p_dev]
                g_gold = [r["intended"] for r in g_dev]
                row[name] = {
                    "P_perceived_rho": ev.spearman(p_scores, p_gold),
                    "P_perceived_rho_given_length": ev.partial_spearman(p_scores, p_gold, length(p_dev)),
                    "G_intended_rho": ev.spearman(g_scores, g_gold),
                    "G_intended_rho_given_length": ev.partial_spearman(g_scores, g_gold, length(g_dev)),
                }
            results.append(row)
    m3.candidates = filtered
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "m3_inventory_check.json").write_text(json.dumps(results, indent=1) + "\n")
    lines = ["# M3 inventory source (dev)", "",
             "Spearman ρ (and ρ with word count partialled out) on P dev (perceived) and G dev (intended).",
             "", "| Candidate rule | Inventory | Terms | Measure | P ρ | P ρ\\|len | G ρ | G ρ\\|len |",
             "| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |"]
    for row in results:
        for name in ("term_density", "rare_term_density", "undefined_term_density"):
            v = row[name]
            lines.append(f"| {row['filter']} | {row['source']} | {row['terms']} | {name} | "
                         f"{v['P_perceived_rho']:.3f} | {v['P_perceived_rho_given_length']:.3f} | "
                         f"{v['G_intended_rho']:.3f} | {v['G_intended_rho_given_length']:.3f} |")
    (OUT / "m3_inventory_check.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
