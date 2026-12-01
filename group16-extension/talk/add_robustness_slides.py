"""Add the robustness analyses to the built talk.

build_talk.mjs needs a presentation toolkit that is not part of this package,
so this script edits its output with python-pptx instead, copying the styles of
the existing slides:

- slide 4 gains two rows for the Llama-3.1-8B judge (direct answer and train
  cutoffs);
- a new slide 6 shows the generator profiles against OneStopEnglish and the
  sentence-length and calibration checks;
- the closing slide qualifies the elementary-bias takeaway by decision rule
  and names both judges.

Every number is read from robustness_results/ (written by robustness_analyses.py).

    python talk/add_robustness_slides.py --input <built deck> --output deliverables/Group16_ELI-Why_Talk.pptx

It refuses a deck that already has the new slide. Requires python-pptx and matplotlib.
"""
import argparse
import copy
import json
import tempfile
from pathlib import Path

import pandas as pd
from pptx import Presentation
from pptx.util import Emu, Pt

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "robustness_results"
NEW_TITLE = "LLMs adapt length more than sentence length"
PX = 9525  # EMU per pixel of the 1280 x 720 builder grid
GEN_ORDER = ("GPT-4", "Llama-3.2", "Qwen-2.5", "R1-Distilled-Llama")
GEN_LABEL = {"GPT-4": "GPT-4", "Llama-3.2": "Llama 3.2", "Qwen-2.5": "Qwen 2.5", "R1-Distilled-Llama": "DeepSeek-R1 Distill"}
COLORS = {"GPT-4": "#257de0", "Llama-3.2": "#f47230", "Qwen-2.5": "#00b894", "R1-Distilled-Llama": "#f2a600"}
MARKS = {"GPT-4": "o", "Llama-3.2": "s", "Qwen-2.5": "^", "R1-Distilled-Llama": "D"}


def shape(slide, name, nth=0):
    return [s for s in slide.shapes if s.name == name][nth]


def set_text(sh, text):
    """Replace a shape's text, keeping the first run's formatting."""
    tf = sh.text_frame
    first = tf.paragraphs[0]
    for extra in tf.paragraphs[1:]:
        extra._p.getparent().remove(extra._p)
    for extra in first.runs[1:]:
        extra._r.getparent().remove(extra._r)
    first.runs[0].text = text


def clone(src, dest, name, text=None, box=None, nth=0):
    """Copy a styled shape from another slide, then move it and change its text."""
    el = copy.deepcopy(shape(src, name, nth)._element)
    c_nv_pr = el.xpath("./*[1]/p:cNvPr")[0]
    c_nv_pr.set("id", str(dest.shapes._next_shape_id))
    for ext in c_nv_pr.xpath("./a:extLst"):
        c_nv_pr.remove(ext)  # drop the copied creation ID
    dest.shapes._spTree.insert_element_before(el, "p:extLst")
    sh = dest.shapes[-1]
    if box is not None:
        sh.left, sh.top, sh.width, sh.height = (Emu(v * PX) for v in box)
    if text is not None:
        set_text(sh, text)
    return sh


def add_notes(slide, cues, sources):
    """Speaker notes in the builder's layout: a bold 'Notes' and 'Sources' heading."""
    tf = slide.notes_slide.notes_text_frame
    paragraphs = [("Notes", True), *[(c, False) for c in cues], ("", False), ("", False),
                  ("Sources", True), *[(s, False) for s in sources]]
    tf.text = ""
    for i, (value, bold) in enumerate(paragraphs):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        run = para.add_run()
        run.text = value
        run.font.bold = bold or None
        run.font.name = "Liberation Sans"


def append_note(slide, cue, source=None):
    """Insert one cue before the notes' blank lines and, optionally, one source at the end."""
    tf = slide.notes_slide.notes_text_frame
    paras = tf.paragraphs
    first_blank = next(i for i, p in enumerate(paras) if i > 0 and not p.text.strip())
    new = copy.deepcopy(paras[first_blank - 1]._p)
    paras[first_blank - 1]._p.addnext(new)
    for r in new.findall("{http://schemas.openxmlformats.org/drawingml/2006/main}r")[1:]:
        new.remove(r)
    new.findall("{http://schemas.openxmlformats.org/drawingml/2006/main}r")[0].find(
        "{http://schemas.openxmlformats.org/drawingml/2006/main}t").text = cue
    if source:
        last = copy.deepcopy(tf.paragraphs[-1]._p)
        tf.paragraphs[-1]._p.addnext(last)
        for r in last.findall("{http://schemas.openxmlformats.org/drawingml/2006/main}r")[1:]:
            last.remove(r)
        last.findall("{http://schemas.openxmlformats.org/drawingml/2006/main}r")[0].find(
            "{http://schemas.openxmlformats.org/drawingml/2006/main}t").text = source


def profile_png(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    prof = pd.read_csv(RESULTS / "generator_profiles.csv").set_index(["generator", "intended"])
    plt.rcParams.update({"font.size": 12, "font.family": "Liberation Sans"})
    fig, axes = plt.subplots(1, 2, figsize=(7.7, 3.55))
    panels = (("word_count", "Words per answer"), ("words_per_sentence", "Words per sentence"))
    for ax, (col, title) in zip(axes, panels):
        for g in GEN_ORDER:
            ax.plot([0, 1, 2], [prof.loc[(g, k), col] for k in range(3)], color=COLORS[g], marker=MARKS[g],
                    lw=2.2, ms=7, markeredgecolor="white", markeredgewidth=.8, label=GEN_LABEL[g])
        if col == "words_per_sentence":
            ax.plot([0, 1, 2], [prof.loc[("OneStopEnglish editors", k), col] for k in range(3)], color="#465E61",
                    ls="--", marker="x", lw=2, ms=7, label="OneStopEnglish editors")
        ax.set_xticks([0, 1, 2], ["Elem.", "High sch.", "Grad."])
        ax.set_ylim(bottom=0)
        ax.set_title(title, fontsize=13, color="#13252B", loc="left", fontweight="bold")
        ax.grid(axis="y", color="#D1D9D1", lw=.8)
        ax.set_axisbelow(True)
        ax.tick_params(colors="#23393D")
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color("#465E61")
    handles, labels = axes[1].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False, fontsize=11, bbox_to_anchor=(.5, -.02))
    fig.tight_layout(rect=(0, .17, 1, 1), w_pad=2.5)
    fig.savefig(path, dpi=220, transparent=True)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", type=Path, default=ROOT / "deliverables/Group16_ELI-Why_Talk.pptx")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    judge = json.loads((RESULTS / "judge_llama_metrics.json").read_text())
    sent = json.loads((RESULTS / "sentence_length.json").read_text())
    cal = pd.read_csv(RESULTS / "proportional_calibration.csv").set_index(["measure", "rule"])
    formulas = ["flesch_reading_ease", "flesch_kincaid", "dale_chall", "smog", "coleman_liau", "ari"]
    spread = max(abs(cal.loc[(f, "proportion_matched"), "success_minus_human"]) for f in formulas)
    wc = cal.loc[("m0_word_count", "proportion_matched")]
    wc_ci = json.loads(wc["success_minus_human_ci95"])
    fk_prop = cal.loc[("flesch_kincaid", "proportion_matched"), "predicted_elementary_rate"]
    fk_acc = cal.loc[("flesch_kincaid", "accuracy_max"), "predicted_elementary_rate"]
    human_elem = wc["human_elementary_rate"]
    wps_g, wps_o = sent["eli_intended"]["words_per_sentence"], sent["ose"]["words_per_sentence"]
    d, c = judge["direct"], judge["calibrated"]
    delta = judge["calibrated_minus_full_model"]

    prs = Presentation(args.input)
    if any(sh.has_text_frame and sh.text_frame.text == NEW_TITLE for s in prs.slides for sh in s.shapes):
        raise SystemExit("This deck already contains the added slide.")
    slides = list(prs.slides)
    results, ranking, closing = slides[3], slides[4], slides[6]
    if not shape(results, "Title").text_frame.text.startswith("The full model led"):
        raise SystemExit("Unexpected slide order; expected the seven-slide deck from build_talk.mjs.")

    # Slide 4: two judge rows, with shorter rows so the table keeps its footprint.
    frame = next(s for s in results.shapes if s.has_table)
    tbl = frame.table
    for template, values in ((5, ["Llama 3.1 8B judge", f"{100 * d['accuracy']:.1f}%", f"{d['macro_f1']:.3f}", f"{d['ordinal_mae']:.2f}"]),
                             (4, ["Judge + train cutoffs", f"{100 * c['accuracy']:.1f}%", f"{c['macro_f1']:.3f}", f"{c['ordinal_mae']:.2f}"])):
        tr = copy.deepcopy(tbl._tbl.tr_lst[template])
        tbl._tbl.append(tr)
        row = tbl.rows[len(tbl.rows) - 1]
        for cell, value in zip(row.cells, values):
            set_text(cell, value)
    for row in tbl.rows:
        row.height = Emu(40 * PX)
    frame.height = Emu(40 * PX * len(tbl.rows))
    append_note(results,
                f"The Llama-3.1-8B judge answered High School for "
                f"{100 * d['predicted_share'][1]:.0f}% of the texts, so its direct accuracy equals the majority baseline. "
                f"Its expected level with two cutoffs fit on {judge['train_rows_for_cutoffs']} training explanations reaches "
                f"{c['macro_f1']:.3f} macro-F1, {delta['macro_f1_delta']:+.3f} against the full model (paired 95% interval "
                f"{delta['macro_f1_delta_ci95'][0]:+.3f} to {delta['macro_f1_delta_ci95'][1]:+.3f}).",
                "Group 16 judge results, group16-extension/robustness_results/judge_llama_metrics.json.")

    # New slide 6, styled by copying the shapes of the ranking slide.
    new = prs.slides.add_slide(prs.slide_layouts.get_by_name("Blank"))
    new._element.cSld.insert(0, copy.deepcopy(ranking._element.cSld.bg))
    clone(ranking, new, "Title", NEW_TITLE)
    clone(ranking, new, "Subtitle", "All 14,400 explanations by requested level; dashed: the three OneStopEnglish editions")
    with tempfile.TemporaryDirectory() as tmp:
        png = Path(tmp) / "profiles.png"
        profile_png(png)
        new.shapes.add_picture(str(png), Emu(60 * PX), Emu(185 * PX), width=Emu(760 * PX))
    callouts = ((f"{wps_g['rho']:.2f} vs {wps_o['rho']:.2f}", "Sentence length vs. level",
                 "Spearman ρ, held-out LLM answers vs. edited news articles", 200),
                (f"{100 * wps_g['strict_order']:.0f}% vs {100 * wps_o['strict_order']:.0f}%", "Strict order by sentence length",
                 "Question–generator vs. article triples; chance is 17%", 400))
    for big, head, text, top in callouts:
        km = clone(ranking, new, "Key metric", big, (850, top, 358, 64))
        for run in km.text_frame.paragraphs[0].runs:
            run.font.size = Pt(40)
        clone(ranking, new, "Panel heading", head, (850, top + 70, 358, 32))
        clone(ranking, new, "Section rule", None, (850, top + 108, 358, 2))
        clone(ranking, new, "Key metric explanation", text, (850, top + 120, 358, 60))
    clone(ranking, new, "Ranking qualification",
          f"Length follows the prompt: with cutoffs that match the label shares, word count overstates GPT-4’s "
          f"level-control success by {100 * wc['success_minus_human']:.1f} pts; the six formulas stay within "
          f"{100 * spread:.1f} pts of readers.", (72, 590, 1136, 50))
    clone(ranking, new, "Source footnote",
          "Source  Group 16 generator profiles and calibration check; Vajjala and Lučić, OneStopEnglish Corpus")
    add_notes(new, [
        "All four generators make graduate answers longer and use more rare words, but their mean sentence length "
        "moves little. OneStopEnglish editors shorten sentences for the elementary edition.",
        f"On held-out texts, words per sentence orders the three requested versions strictly for "
        f"{100 * wps_g['strict_order']:.1f}% of {wps_g['groups']:,} question–generator triples, versus "
        f"{100 * wps_o['strict_order']:.1f}% of {wps_o['groups']} OneStopEnglish article triples. Part of the gap is the "
        f"noisier average of short texts.",
        f"Because length follows the prompt, word count with cutoffs matching the training label shares overstates "
        f"GPT-4’s level-control success by {100 * wc['success_minus_human']:.1f} points (95% interval "
        f"{100 * wc_ci[0]:.1f} to {100 * wc_ci[1]:.1f}). With accuracy-maximizing cutoffs, the formulas instead "
        f"understate it.",
        "These checks were computed after the one-time test run and change no frozen rule, so they are "
        "robustness checks, not confirmatory tests.",
    ], [
        "Group 16 results, group16-extension/robustness_results/{generator_profiles.csv, "
        "sentence_length.json, proportional_calibration.csv}.",
        "Vajjala and Lučić (2018), OneStopEnglish Corpus, https://aclanthology.org/W18-0535/",
    ])
    ids = prs.slides._sldIdLst
    entry = list(ids)[-1]
    ids.remove(entry)
    ids.insert(5, entry)

    # Closing slide: qualify the elementary takeaway and name both judges.
    if not shape(closing, "Takeaway detail", 0).text_frame.text.startswith("Flesch–Kincaid rated"):
        raise SystemExit("Unexpected closing slide; expected the elementary takeaway first.")
    set_text(shape(closing, "Takeaway detail", 0),
             f"Flesch–Kincaid rated {100 * fk_acc:.1f}% of Elementary requests at that level vs. {100 * human_elem:.1f}% "
             f"for readers; {100 * fk_prop:.1f}% with share-matched cutoffs.")
    set_text(shape(closing, "LLM comparator note"),
             f"Fixed LLM judges are comparators, not upper bounds: SmolLM2-360M scored 0.237 macro-F1, "
             f"Llama-3.1-8B {d['macro_f1']:.3f} ({c['macro_f1']:.3f} with train cutoffs).")
    prs.save(args.output)
    print(f"Wrote {args.output} with {len(prs.slides)} slides")


if __name__ == "__main__":
    main()
