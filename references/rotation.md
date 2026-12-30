# Anatomy through a full turn

Ask two questions independently. Does the character hold together through a complete rotation? Does that same geometry preserve the approved design? Record the first judgement before showing any art. Both must pass. An attractive front view cannot cancel a weak profile. An anatomically plausible stranger also fails.

## Decide what the drawings establish

Keep the original brief, artwork and complete [reference library](composition.md). Identify which view best describes each feature and why. Work through head width, vault, forehead, sockets, gaze, nasal bridge, cheek, ear attachment, lips, chin, jaw and neck as applicable. For a body include posture, proportions and joint centres. For a creature include support, articulation, attachments, silhouette and negative spaces. Let a side view constrain depth without giving it authority over expression.

Add identity to each applicable reference.json subject. Paths are project relative. The primary view must be a canonical view in that subject's composition config. Use an actual image for original and a written assessment or measured report for camera_review. Expand this fragment to cover every material decision.

```json
{
  "identity": {
    "revision": "r1", "original": "art/concept.png",
    "camera_review": "analysis/cameras.md",
    "invariants": "Preserve the interocular distance, gaze, expression and head to neck fit.",
    "regions": {
      "eyes": {
        "primary": "front", "support": ["left54","right54"],
        "confidence": "high", "mode": "constraint",
        "basis": "All three views agree on tilt and spacing.",
        "protected": "Keep the globes rigid and preserve their centres."
      },
      "vault": {
        "primary": "left", "support": ["right","back"],
        "confidence": "low", "mode": "disputed",
        "basis": "The two profiles disagree on depth.",
        "protected": "Keep front width and ear roots.",
        "resolution": "Retain the coherent volume and test both contours through the turn."
      }
    }
  }
}
```

Use high, medium or low confidence. A constraint must be supported. Use guide for approximate evidence. Low confidence can only guide or be disputed. Record a competing view and resolution for disputed evidence. Never replace an awkward reference with a render to improve the score. Preserve genuine asymmetry, straight lines and intended planes. Use target maps early. Aim for the same design, allowing explained local differences within the approved composition.

## Test the camera before editing the mesh

Keep the original labelled cameras. Distinguish yaw, projection, pitch, roll, crop, pose and expression. Use clear distributed correspondences on an existing trusted shape, never a blind fit to the disputed feature. If there is no such shape, report the uncertainty and repeat at blockout. Use perspective calibration for known perspective views. For a roughly orthographic design, run the optional diagnostic below.

```sh
python3 scripts/view_fit.py anchors.json fitted.json
```

The input maps view IDs to records with nominal and bounds arrays in the order yaw, pitch, roll in degrees, pixels per world unit, image centre x and y in pixels. Bounds are positive symmetric search distances. At zero yaw the camera looks from −Y with +Z up. Pixels run right and down. Each points entry maps a name to [X,Y,Z,u,v]. Reserve feature names in held_out. Use at least six other well spread, non-coplanar anchors with redundant depth. The estimator reports individual errors in pixels, near-bound parameter indices and the range of yaw estimates when dropping one training point at a time.

Compare errors on withheld points and vary landmark choices. Treat unstable results, poor coverage, bounds hits or a fit that only helps training points as inconclusive. Even a good fit is an estimate conditional on that shape. Inspect the nominal and diagnostic projections side by side. Preserve exact ±35°, ±54° and ±72° captures. Never warp an image, change a label or average conflicting facial features to satisfy an error metric.

## Render the turn

Apply at grey and textured. Full character states require head and assembly separately. A designated face requires head. Creatures and anatomical bodies require assembly. For another subject add its ID to the turntables list in scope.json. Inspect full silhouette and close detail at their own scale. Keep the specified sheet views, A and T poses, isolated pieces, movement tests, lights, thermal and straight-line maps. A level turn cannot assess a top or underside.

Fix pose, lighting, expression, focal length or orthographic scale, crop, distance and vertical axis. Rotate around a fixed pivot in 72 steps from 0° to 355° with no duplicate closing frame. Use level, upright +Z and a front camera at pivot height. Keep limbs, ears and hair inside the frame. Reject missing parts, cropping, lighting flicker or other evidence failures. In a disposable Blender process with a saved scene and a fresh output directory, use for example

```sh
blender -b -Y PROJECT/head.blend --python-exit-code 1 -P scripts/blender_turntable.py -- PROJECT/turn --revision r2 --height 1024 --pivot 0 0 1.6
python3 scripts/turntable.py PROJECT/turn PROJECT/head.blend r2
```

Use the actual pivot in scene units. Set --frame to select the saved front camera. The script changes the in-memory scene only. A target engine must use its own native capture for textured review. Export the same orbit.json format. The top level holds revision, source_sha256 of the saved source or immutable build manifest, engine, frame, projection (ORTHO or PERSP), positive lens and ortho_scale, shift, pixel_aspect, dimensions [width,height], pivot [x,y,z], front and frames. Convert world transforms to the documented basis. The front and every camera are row-major 4×4 camera-to-world matrices with right, up and backward axes as columns. Each ordered frame carries yaw in degrees around +Z, image (000.png to 355.png), sha256 of the image bytes and camera. Keep the native log and dependency fingerprints. The checker tests consistency, including changed and repeated pixels. It cannot prove provenance or judge the work.

## Two independent decisions

1. **Unaided.** Request a fresh visual critic with only anonymous ordered frames or a looping movie made from them. Watch both ways, then stop at every frame including the join. Identify the weakest intervals. Check silhouette, changes of identity, disappearing forms and occlusion, continuity, expression and construction. Keep all 72 observations covered and record any missed frames. Save the initial verdict before revealing art or diagnostics.
2. **Matched.** Ask a different fresh critic for the [blind comparison](review.md) of original anchors and current views. Include the intervening views when assessing continuity. Keep the first verdict private. Report each region, camera uncertainty, conflicts and independent artistic preference. The existing blind record and its per-view bindings remain required. Its matched critic may also perform this second review.

Request both whenever possible. Missing independent evidence is provisional. Record the gap, continue useful work within the stage and withhold approval. Keep all refusals and failures. Then inspect masks and heatmaps. Compare smooth and styled normals and reverse the light. On heads check lid returns, skin and globe intersections, rigid gaze clearance, tear ducts, ears, the lower jaw and neck. Separate a rigid gaze test from a blink or facial rig test. Repair confirmed causes locally. Recheck neighbours, the complete turn and the sheets with fresh critics. If two passes stall, change method and test the cause again.

## Binding evidence

Add turntables to each grey.json and textured.json subject. Use exactly the required keys. Each head or assembly entry has the following fields.

| Field | Evidence |
| --- | --- |
| stage, revision, source, folder | Current stage and revision, path to the native source or build manifest and the orbit folder |
| manifest_sha256 | The digest printed by turntable.py |
| review_order | ["unaided","matched"] |
| unaided, matched | Each contains reviewer, report path, manifest_sha256, independent, fresh_context, images_only, before_feedback, references_visible, verdict and blockers |
| unaided only | angles with all 72 yaw values in order and written observations for anatomy, continuity, identity and wraparound |
| matched only | regions mapping every reference region to a finding, plus camera_fit, reference_conflicts and artistic_preference |

For approval both independent critics must give PASS with empty blockers. The first four review flags are true for each. references_visible is false for the first and true for the second. Use distinct reports. Retain revision history and [classify findings](findings.md) separately. Claims of independence require genuine fresh reviews.

## Establish the geometric baseline

Once all reference and grey evidence passes, a more coherent design interpretation can become the geometric baseline. Preserve the original art as design authority. Register a separate record for future fitting, clothing and motion work. Recheck it before reuse.

```sh
python3 scripts/geometry_baseline.py PROJECT hero PROJECT/hero-geometry.json
python3 scripts/geometry_baseline.py PROJECT hero PROJECT/hero-geometry.json --verify
```

The tool revalidates both existing approval seals. It cannot grant approval. Changing the art, geometry or reviewed evidence requires a fresh decision and a new record. A beauty study cannot promote a rejected sculpt. Texturing follows approved grey. LOD work follows approved unreduced textured assembly and in-engine review.
