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
