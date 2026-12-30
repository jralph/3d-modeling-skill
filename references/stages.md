# Record visual reviews

Use one project ledger across both skills. Keep it beside the work. The agent writes these records. No manual sign-off is implied. The checker verifies recorded decisions, coverage and file fingerprints. Only direct visual inspection can establish fidelity.

## Freeze the scope before construction

Create scope.json in the project root. List every subject before starting. For a character use the subject directory relative to that root and the literal value "sheet". This requires all 33 planned PNGs per subject in each of reference, grey, red, blue, green and engine. Include each connected state and fit. For other assets substitute an array of required view IDs. Set lod_views to the planned evidence IDs for each subject, including every level and transition. Omit lod_views if no LOD is in scope.

```json
{
  "subjects": {"base":"sheet", "equipped":"sheet", "kit/male":"sheet", "kit/female":"sheet"},
  "lod_views": {
    "base":["L1-front","L1-side","transition"],
    "equipped":["L1-front","L1-side","transition"],
    "kit/male":["L1-front","L1-side","transition"],
    "kit/female":["L1-front","L1-side","transition"]
  }
}
```

## Before each stage

Run `python3 scripts/gate.py PROJECT STAGE` from either skill folder. Use reference, grey, textured or lod, in order. A zero exit verifies prior stages and prints the parent fingerprint for the new record. A failure blocks entry. Restore missing evidence or repeat the earliest invalid review. Never copy a new fingerprint into an old decision.

## Geometry and textured evidence

Keep the four existing stage names. The grey stage includes grey, red, blue and green PNGs for every subject and camera. Use Pillow. For sheet subjects put each pass in its own sibling directory using identical filenames. For generic assets keep grey in views and add a passes object with red, blue and green maps keyed like views. Each quartet needs four distinct renders of equal dimensions.

For BOTH grey and textured, include the following fields in each subject record in addition to the common example below. Expand matches to every planned ID. At grey judge form and construction across all four passes. At textured judge the entire reference including finish. Only enter 1:1 after inspecting that view. Record each mismatch under discrepancies and reject until fixed. Missing evidence blocks review.

```json
{
  "matches": {"front":"1:1","side":"1:1"},
  "discrepancies": [],
  "comparisons": "asset/grey/comparisons.md"
}
```

The comparisons file must record reference and capture IDs, overlay and crop paths, observed feature differences and retests per view. Include the actual comparison images and capture metadata in evidence. The checker verifies records and detects duplicate pixels within a quartet. Reviewers verify lighting, camera alignment and likeness. Old grey-only reviews require fresh inspection before continuing.

## After each review

Write PROJECT/STAGE.json. The example shows one subject only. Include every subject. Use relative paths and preserve immutable inputs, source revisions and raw captures. Include original anchors in reference evidence, actual mesh files in grey, the full textured export plus external maps in textured, and reduced exports in lod. Include the visual findings log in each stage's evidence. For generic view lists and all LOD reviews add a views object mapping each required ID to its actual file. Sheet views are resolved automatically and decoded with Pillow. For other assets, list the view IDs in scope.json and map them to files in every review. For example, use `["front","side"]` in scope and `"views":{"front":"r2/front.png","side":"r2/side.png"}` in the subject record.

```json
{
  "parent":"<fingerprint returned before this stage>",
  "subjects":{
    "base":{
      "revision":"grey-03",
      "reviewer":"form and construction reviewers",
      "comparison":"Front jaw taper and left profile now align with the reference. Rear plait crosses the right shoulder.",
      "retest":"Repeated both profiles and the rear after reshaping the jaw. All 33 quartets inspected.",
      "verdict":"PASS",
      "blockers":[],
      "evidence":["base/grey/source.blend","base/grey/findings.md"]
    }
  }
}
```

Use actual observations. Record REJECT for mismatches and BLOCKED for missing evidence. Preserve previous attempts separately. After repairs compare again before changing the verdict. Run `python3 scripts/gate.py PROJECT STAGE --pass-review` to verify the record and files. Require success before advancing or declaring that stage complete. A changed upstream file invalidates downstream decisions. Preserve earlier records and repeat their dependent reviews. If Python is unavailable, perform equivalent checks manually and disclose the fallback.
