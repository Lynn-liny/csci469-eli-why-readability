"""Finish the built talk: robustness results, the human Sheets B and C, error analysis.

build_talk.mjs needs a presentation toolkit that is not part of this package,
so this script edits its output with python-pptx instead, copying the styles of
the existing slides:

- slide 1: the title is set at 46 pt so it fits its box in two lines;
- slide 4 gains two rows for the Llama-3.1-8B judge (direct answer and train
  cutoffs);
- a new slide 6 shows the generator profiles against OneStopEnglish and the
  sentence-length and calibration checks;
- the pilot slide reports the human Sheets B and C and keeps the AI-only
  reference as a separate row;
- a new slide before the takeaway summarizes the manual error analysis;
- the closing slide qualifies the elementary-bias takeaway by decision rule
  and names both judges;
- source paths in the speaker notes point to this package's folder.

Numbers are read from robustness_results/, results/annotation/ and
error_analysis/.

    python talk/finalize_talk.py --input <built deck> --output deliverables/Group16_ELI-Why_Talk.pptx

It refuses a deck that already has the new slides. Requires python-pptx and matplotlib.
"""
import argparse
import copy
import json
import re
import tempfile
from pathlib import Path

import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "robustness_results"
NEW_TITLE = "LLMs adapt length more than sentence length"
ERROR_TITLE = "Where the full model goes wrong"
PILOT_TITLE = "A human-written control and a label check"
INK, DARK, LIGHT, BAND, TINT = "13252B", "102A2D", "F8F6EF", "F0F2E9", "E4EFE8"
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


def slide_titled(prs, title):
    return next(s for s in prs.slides for sh in s.shapes if sh.name == "Title" and sh.text_frame.text == title)


def styled_table(slide, values, left, top, widths, row_h, highlight=(), body_pt=16, head_pt=15):
    """A borderless table in the builder's style: dark header row, banded body rows, Liberation Sans."""
    frame = slide.shapes.add_table(len(values), len(widths), Emu(left * PX), Emu(top * PX),
                                   Emu(sum(widths) * PX), Emu(row_h * len(values) * PX))
    tbl = frame.table
    tbl.first_row = False
    tbl.horz_banding = False
    tbl_pr = tbl._tbl.tblPr
    style = tbl_pr.find(qn("a:tableStyleId"))
    if style is None:
        style = tbl_pr.makeelement(qn("a:tableStyleId"), {})
        tbl_pr.append(style)
    style.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"  # "No Style, No Grid"
    for c, w in enumerate(widths):
        tbl.columns[c].width = Emu(w * PX)
    for r, row in enumerate(values):
        tbl.rows[r].height = Emu(row_h * PX)
        for c, value in enumerate(row):
            cell = tbl.cell(r, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor.from_string(
                DARK if r == 0 else TINT if r in highlight else BAND if r % 2 == 0 else LIGHT)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = cell.margin_right = Emu(12 * PX)
            tf = cell.text_frame
            tf.word_wrap = False
            tf.text = str(value)
            para = tf.paragraphs[0]
            para.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.RIGHT
            run = para.runs[0]
            run.font.name = "Liberation Sans"
            run.font.size = Pt(head_pt if r == 0 else body_pt)
            run.font.bold = r == 0 or r in highlight
            run.font.color.rgb = RGBColor.from_string("FFFFFF" if r == 0 else INK)
    return frame


def codebook():
    """Code letter to name, from the codebook tables in error_analysis/README.md."""
    text = (ROOT / "error_analysis/README.md").read_text()
    return dict(re.findall(r"^\| ([A-Z]) \| ([^|]+?) \|", text, flags=re.M))


def update_pilot(slide):
    """Report the human Sheets B and C (and the AI-only reference separately) on the pilot slide."""
    a = json.loads((ROOT / "results/annotation/agreement.json").read_text())["comparisons"]["A_vs_released"]
    b = json.loads((ROOT / "results/annotation/agreement_sheet_b.json").read_text())
    c3 = json.loads((ROOT / "results/annotation/agreement_sheet_c.json").read_text())
    comp, comp_c = b["comparisons"], c3["comparisons"]
    rows = (("A vs. released", a), ("B vs. released", comp["B_human_vs_released_perceived"]),
            ("C vs. released", comp_c["C_human_vs_released_perceived"]),
            ("AI vs. released", comp["B_AI_first_vs_released_perceived"]),
            ("B vs. C", comp_c["C_human_vs_B_human"]))
    frame = [sh for sh in slide.shapes if sh.has_table][1]
    tbl = frame.table
    if tbl.cell(0, 0).text_frame.text != "Pair" or len(tbl.rows) != 4:
        raise SystemExit("Unexpected pilot table layout.")
    for template in (2, 3):  # copy the two body-row styles so the banding continues
        tbl._tbl.append(copy.deepcopy(tbl._tbl.tr_lst[template]))
    for r, (label, c) in enumerate(rows, start=1):
        for col, value in enumerate((label, f"{100 * c['exact_agreement']:.0f}%", f"{c['quadratic_kappa']:.2f}")):
            cell = tbl.cell(r, col)
            set_text(cell, value)
            cell.text_frame.paragraphs[0].runs[0].font.bold = label == "B vs. C" or None
    for row in list(tbl.rows)[1:]:  # shorter body rows so two more fit above the scope note
        row.height = Emu(40 * PX)
    frame.height = sum((row.height for row in tbl.rows), Emu(0))
    scope = shape(slide, "Pilot scope")
    scope.top = frame.top + frame.height + Emu(14 * PX)
    set_text(scope, f"A, B and C are group members’ labels; B and C were labeled blind (C on {c3['items']} items). "
                    "AI is an AI-only reference, not a rater.")
    control = shape(slide, "Control scope")
    set_text(control, control.text_frame.text.replace("triplets", "triples"))
    first_cue = slide.notes_slide.notes_text_frame.paragraphs[1].text
    counts, released = b["label_counts"]["B_human"], b["label_counts"]["released_perceived"]
    bc, shared = comp_c["C_human_vs_B_human"], c3["b_departures_from_released"]
    lo, hi = bc["group_bootstrap_ci95"]
    add_notes(slide, [
        first_cue,
        "A and B labeled the same 100 explanations drawn from train and development. Sheet A was reviewed by one "
        "group member with AI assistance; Sheet B was labeled blind by a second group member from the guideline "
        "alone. The AI-only reference is a separate comparison, not a rater.",
        f"B placed {counts['Elementary']} items at Elementary and only {counts['Graduate']} at Graduate, versus "
        f"{released['Elementary']} and {released['Graduate']} in the released labels, and marked "
        f"{b['b_items_marked_unsure']} items as unsure.",
        f"Sheet C was labeled blind by a third group member. One item is left out because that annotator had seen "
        f"its released label on a talk slide, so C is compared on {c3['items']} items. B and C agreed on "
        f"{100 * bc['exact_agreement']:.0f}% (weighted κ {bc['quadratic_kappa']:.2f}, 95% CI {lo:.2f}–{hi:.2f}), "
        f"more often than either agreed with the released labels. On {shared['same_label_in_c']} of the "
        f"{shared['items']} items where B departs from the released label, C gives the same label. Like the "
        "automatic measures, both raters rarely chose Graduate.",
        "A was not compared with B or C, because the reviewed A labels were not exported.",
    ], [
        "Vajjala and Lučić (2018), OneStopEnglish Corpus, https://aclanthology.org/W18-0535/",
        "Group 16 OneStopEnglish intended test metrics, group16-extension/control_results/metrics.csv.",
        "Group 16 100-item annotation agreement, "
        "group16-extension/results/annotation/{agreement,agreement_sheet_b,agreement_sheet_c}.json.",
    ])


def add_error_slide(prs, pilot, ranking):
    """A slide on the manual error analysis, placed before the takeaway."""
    summ = json.loads((ROOT / "error_analysis/summary.json").read_text())
    codes = pd.read_csv(ROOT / "error_analysis/manual_codes_dev.csv")
    review = codes["review"].value_counts()
    names = codebook()
    new = prs.slides.add_slide(prs.slide_layouts.get_by_name("Blank"))
    new._element.cSld.insert(0, copy.deepcopy(pilot._element.cSld.bg))
    clone(pilot, new, "Title", ERROR_TITLE)
    clone(pilot, new, "Subtitle", f"All {summ['errors']} development errors of the full model, coded "
                                  "against the readers’ labels")
    panels = (("under", "Under-calls", "The model predicts a lower level than readers gave", 72, 547, "Control description"),
              ("over", "Over-calls", "The model predicts a higher level than readers gave", 669, 539, "Pilot description"))
    for i, (key, head, desc, x, w, desc_shape) in enumerate(panels):
        rows = sorted(((names[c], v[key]) for c, v in summ["codes"].items() if key in v), key=lambda t: -t[1])
        clone(pilot, new, "Panel heading", f"{head} ({summ['direction'][key]})", (x, 196, w, 32), nth=i)
        clone(pilot, new, "Section rule", None, (x, 234, w, 2), nth=i)
        clone(pilot, new, desc_shape, desc, (x, 250, w, 39))
        styled_table(new, [("Primary code", "n"), *rows], x, 300, [w - 80, 80], 38, highlight=(1,))
    mean = summ["mean_expected_class_by_perceived"]
    clone(ranking, new, "Ranking qualification",
          f"Graduate texts score higher on average (expected level {mean['Graduate']:.2f} vs. {mean['High School']:.2f}), yet the "
          f"model names Graduate only {summ['graduate_predicted']} times for {summ['graduate_gold']} graduate texts; "
          f"{summ['also_wrong_for_word_count_and_flesch_kincaid']} of the {summ['errors']} errors are shared with "
          "word count and Flesch–Kincaid.", (72, 590, 1136, 60))
    clone(pilot, new, "Source footnote", "Source  Group 16 manual error analysis of the development split "
                                         "(AI-drafted codes, each reviewed by one author)")
    add_notes(new, [
        f"We coded all {summ['errors']} development errors of the full model on the perceived target and did "
        "not open any test item. First-pass codes were drafted with AI assistance; one author reviewed every "
        f"code ({review.get('agree', 0)} kept, {review.get('changed', 0)} changed, "
        f"{review.get('uncertain', 0)} marked uncertain).",
        "Under-call example: an explanation of why we cannot walk through walls that invokes the Pauli "
        "Exclusion Principle. Readers rated it Graduate; the model said High School.",
        "Over-call examples: plain answers on familiar topics such as democracy or wedding rituals, and inline "
        "glosses such as “refract, or bend”.",
        "The scores do separate graduate texts on average, but argmax decoding under class imbalance rarely "
        "picks Graduate, so part of the failure is the decision rule, not only the features.",
    ], ["Group 16 manual error analysis, group16-extension/error_analysis/{manual_codes_dev.csv, summary.json}."])
    ids = prs.slides._sldIdLst
    entry = list(ids)[-1]
    ids.remove(entry)
    ids.insert(len(ids) - 1, entry)


def fix_note_paths(prs):
    for slide in prs.slides:
        for para in slide.notes_slide.notes_text_frame.paragraphs:
            for run in para.runs:
                if run.text == "Fixed-judge evaluation, eliwhy_project/judge_results, when available.":
                    run.text = ("Fixed-judge evaluations, group16-extension/judge_results/ and "
                                "group16-extension/robustness_results/judge_llama_metrics.json.")
                run.text = run.text.replace("eliwhy_project/", "group16-extension/")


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
    if any(sh.has_text_frame and sh.text_frame.text in (NEW_TITLE, ERROR_TITLE) for s in prs.slides for sh in s.shapes):
        raise SystemExit("This deck already contains the added slides.")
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
    for para in shape(prs.slides[0], "Title").text_frame.paragraphs:
        for run in para.runs:
            run.font.size = Pt(46)
    pilot = slide_titled(prs, PILOT_TITLE)
    update_pilot(pilot)
    add_error_slide(prs, pilot, ranking)
    fix_note_paths(prs)
    prs.save(args.output)
    print(f"Wrote {args.output} with {len(prs.slides)} slides")


if __name__ == "__main__":
    main()
