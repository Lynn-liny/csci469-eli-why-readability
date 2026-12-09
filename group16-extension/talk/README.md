# Group 16 conference talk

The seven-slide PowerPoint uses editable text and native tables. The values in
`slides_data.json` come from `prepare_slides_data.py`, which reads the main
experiment, OneStopEnglish control, and fixed-judge result. The builder reads the
pilot agreement JSON directly. Source pointers and presentation cues are in the
PowerPoint speaker notes.

## Rebuild

Run these commands from the project's parent directory, after generating the
experiment outputs:

```bash
python eliwhy_project/talk/prepare_slides_data.py
ln -s "$CODEX_PRIMARY_RUNTIME_NODE_MODULES" eliwhy_project/talk/node_modules
"$CODEX_PRIMARY_RUNTIME_NODE" eliwhy_project/talk/build_talk.mjs
```

The builder uses the bundled Artifact Tool and presentation validators. By
default, it writes `output/Group16_ELI-Why_Talk.pptx` within the talk directory.
It preserves existing output files. To rebuild without overwriting, set
`ELIWHY_TALK_OUTPUT` to a new path within the talk directory.

## Added slides

`build_talk.mjs` needs a presentation toolkit that is not part of this package. After building, finish the deck with python-pptx (`pip install python-pptx matplotlib`). From the package root:

```bash
python talk/finalize_talk.py --input talk/output/Group16_ELI-Why_Talk.pptx \
  --output deliverables/Group16_ELI-Why_Talk.pptx
```

The script turns the seven built slides into the nine-slide deliverable:

- slide 1: the title is set at 46 pt so it fits its box in two lines;
- slide 4: two Llama-3.1-8B judge rows in the results table;
- slide 6 (new): generator profiles, sentence length and the cutoff-rule check;
- slide 7: the pilot table reports the human Sheets B and C, their agreement with each other, and the AI-only reference as a separate row;
- slide 8 (new): the manual error analysis;
- slide 9: the elementary takeaway is qualified by decision rule and the note names both judges;
- speaker-note source paths point to this package's folder.

Numbers come from `robustness_results/`, `results/annotation/` and `error_analysis/`. The script copies the styles of the existing slides and refuses a deck that already has the new slides.
