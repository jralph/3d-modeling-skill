# Record visual reviews

This page describes full subjects. For gear, creatures, buildings, scenery, clutter and animation at another level use [the scaled records](levels.md#stage-records). The commands, stage order and ledger are the same.

Apply the [rotation evidence rules](rotation.md) for anatomical subjects. Include identity in reference.json and turntables in grey.json and textured.json. Keep the required stills, poses, heatmaps and matched reviews.

For animals and monsters use [creature modelling](creatures.md). For living forms apply [regional fitting, sculpting and evidence checks](sculpt-and-measure.md). All multi-part or moving builds require a revision-bound [component index](assembly-index.md) at grey and textured review. Declare moving subjects and creatures at planning. Apply these checks alongside the existing stage evidence.

Use one project ledger across all modules. Keep it beside the work. The agent writes these records. No manual sign-off is implied. The checker verifies recorded decisions, coverage and file fingerprints. Only direct visual inspection can establish fidelity.

Apply the [reconstruction protocol](reconstruction.md) inside the four existing stages. Assess every reference subject after the 2D studies. Verify approved spatial targets against the grey master. Keep diagnostic proxies separate from requested final exports.

Apply [composition and revision review](composition.md) inside each stage. Read project history first. Preserve the intended composition, identity and construction. Allow explained local variations. Maintain separate decisions for the artwork and the estimated volume.

## Freeze the scope before construction

For each humanoid base, add the [anatomy decisions](#record-humanoid-anatomy) to the example below. Record both regions for full builds. Verify the corresponding comparison evidence within grey and textured reviews.

Plan [two reference passes and independent validation](reconciliation.md) inside the reference stage. Include the reconciliation record for sheet and rotation subjects and the paired evidence for complete bare heads.

Create scope.json in the project root. List every subject before starting. For a character use the subject directory relative to that root and the literal value "sheet". This requires all 55 character PNGs or 53 standalone equipment PNGs per subject in each of reference, grey, red, blue, green, matcap, normals, ao, wireframe, depth, ids, smooth and engine. Include each connected state and fit. Declare character projects with "character": true. Keep generic projects separate. List every component per subject. For sheets give every subject a fits list. An empty list requires a written unfitted reason for a base or non-wearable prop. Never exempt a wearable. Expand the illustrative item list to the actual parts and list every required worn fit under fits. For other assets substitute an array of required view IDs. Set lod_views to the planned evidence IDs for each subject, including every level and transition. Omit lod_views if no LOD is in scope.

```json
{
  "subjects": {"base":"sheet", "equipped":"sheet", "kit/male":"sheet", "kit/female":"sheet"},
  "character": true,
  "components": {
    "base":["head","face","hair","body","hands","feet","wrap"],
    "equipped":["head","face","hair","body","hands","feet","cloak","staff"],
    "kit/male":["cloak","staff"], "kit/female":["cloak","staff"]
  },
  "pose_pairs":{"equipped":"base"},
  "neck": {
    "base":{"head":"head","body":"body","interface":"human-v1","lods":["L1-L1"]},
    "equipped":{"head":"head","body":"body","interface":"human-v1","lods":["L1-L1"]}
  },
  "unfitted":{"base":"Body without removable equipment"},
  "fits":{"base":[], "kit/male":["male"],"kit/female":["female"],"equipped":["female"]},
  "lod_views": {
    "base":["L1-front","L1-side","transition"],
    "equipped":["L1-front","L1-side","transition"],
    "kit/male":["L1-front","L1-side","transition"],
    "kit/female":["L1-front","L1-side","transition"]
  }
}
```

Add the [native detail, construction and neck records](construction.md#ledger-update). Give each swappable pairing its own test. List only LOD pair IDs during planning. Create the reduced geometry after the textured gate.

Every subject at every stage requires [three decisions and classified findings](findings.md#evidence-format) in visual_review. Use a fresh stage and revision. Reconcile contradictory cues before they can excuse a deviation. Keep rejected attempts in history.

Every subject row at every stage needs [blind evidence](review.md#first-visual-verdict), even for a small repair. Full character rows at reference, grey and textured also need [paired pose evidence](sheets.md#paired-poses). Preserve failed attempts separately.

## Before each stage

Run `python3 scripts/gate.py PROJECT STAGE` from the tool root. Use reference, grey, textured or lod, in order. After a successful --pass-review the checker writes STAGE.approved. Preserve each file with the ledger. Only rerun --pass-review after a fresh review. A zero exit on entry verifies prior stages and prints the parent fingerprint for the new record. A failure blocks entry. Restore missing evidence or repeat the earliest invalid review. Never copy a new fingerprint into an old decision.

## Required reference and specialist evidence

Generate [reference targets](specialists.md#reference-targets) for every view before entering grey. Follow the [ordered reviews](specialists.md#ordered-evidence) alongside the records below. Include facial comparisons for faces and projected distribution plus mesh labels for high-res-low-poly. These records are cumulative.

## Geometry and textured evidence

Keep the four existing stage names. The grey stage includes grey, red, blue, green, matcap, normals, ao, wireframe, depth, ids and smooth PNGs for every subject and camera. Use Pillow. For sheet subjects put each pass in its own sibling directory using identical filenames. For generic assets keep grey in views and add a passes object with the other ten pass maps keyed like views. Use equal dimensions and distinct native outputs for all eleven modes except a documented identical smooth and grey pair.

For BOTH grey and textured, include the following fields in each subject record in addition to the common example below. Expand matches to every planned ID. At grey inspect structure across all eleven passes and judge 1:1 form and shading on the styled grey master. Record any supported appearance-only question as a deferred finding with a mandatory texture retest. At textured judge the entire reference including finish. Only enter 1:1 after inspecting that view. Explain harmless differences in comparisons. Record each unresolved design mismatch under discrepancies and reject until fixed. Missing evidence blocks review.

```json
{
  "matches": {"front":"1:1","side":"1:1"},
  "discrepancies": [],
  "comparisons": "asset/grey/comparisons.md"
}
```

The comparisons file must record reference and capture IDs, overlay and crop paths, observed feature differences and retests per view. Include the actual comparison images and capture metadata in evidence. The checker verifies records and detects duplicate pixels within each eleven-pass group. Reviewers verify lighting, camera alignment and likeness. Old grey-only reviews require fresh inspection before continuing.

## Comparison protocol

Use Pillow, NumPy and SciPy with scripts/compare.py. For every grey and textured view, preserve the originals and record one global camera, scale and translation registration on a common pixel grid. Set the shared grid before locking the targets. Match the render camera to that grid. Keep the entire intended subject visible. Never warp features, crop away defects or rescale parts independently. Verify white foreground masks against black backgrounds including holes. Use actual object mattes or reviewed reference outlines. A colour threshold alone can misclassify clothing or shadows.

Provide points.json with named reference and candidate pixel coordinates measured from top left, for example `{"chin":[[91,210],[94,212]],"left_eye":[[75,96],[73,94]]}`. Use structural landmarks for non-character objects. Include points independent of registration. Run from the tool root with actual project paths, using a fresh output directory per view. Add --finish only for matched-light textured comparisons.

```sh
python3 scripts/compare.py ref.png model.png ref-mask.png model-mask.png points.json review/front
```

Inspect pair.png, overlay.png (50%), silhouette.png (orange missing, cyan excess), measurements.json and heat.png. Black through purple, red and yellow to white means increasing distance to the other silhouette or nearest internal edge. White saturates at 3% of frame height by default. Keep --white fixed across comparisons. The separate finish.png measures mean absolute RGB difference within the shared foreground. Inspect landmarks, folds and thin boundaries even in dark areas. Lighting and edge density can mislead. Trace bright regions back to the native images before diagnosing geometry. Never set a universal pixel cutoff.

## Mandatory surface checks

This is part of grey. Use the same tools and ledger in every module. Install Pillow, NumPy and SciPy in the modelling environment. Preserve the source topology. Export the evaluated unreduced mesh as a triangulated OBJ copy with consistent winding and shared position indices. Record export settings, revision, triangle count and the source file under evidence. Run once per subject revision from the project directory, using the installed script path.

```sh
python3 "$SKILL/scripts/surface.py" mesh base/master.obj base/mesh-maps
```

Inspect both coloured PLYs with vertex colours enabled. In bend.ply white begins at a maximum incident face angle of 45 degrees, excluding open or non-manifold edges. In alignment.ply intensity rises between 165 and 180 degrees for the straightest pair of incident edges. Confirm actual chains and genuine surface breaks in wireframe. Triangulation, seams, occlusion boundaries and split vertices can mislead. Review the degeneracy and boundary counts, which are flags for investigation.

For each required camera register the reference to the native grey frame. Use the exact reference, grey and two white-on-black masks from compare.py. Keep all geometry captures on that grid. Set SKILL to the tool root. Set D to the view's existing analysis directory from the subject record. For example, with the registered inputs beside that directory:

```sh
K=head-front
D=review/head-front/maps
python3 "$SKILL/scripts/surface.py" view "$D/surface" \
  --reference "$D/../reference.png" --ref-mask "$D/../outline.png" --mask "$D/../mask.png" \
  --grey "base/grey/$K.png" --smooth "base/smooth/$K.png" --matcap "base/matcap/$K.png" \
  --normals "base/normals/$K.png" --normal-encoding linear
```

Use linear for directly encoded RGB unit normals and srgb for a standard sRGB transfer curve on that encoding. Disable tone mapping. Use a fresh output directory. The tool caps the analysis grid at 720 pixels on its long side. Capture closer detail when needed. Optional --roi LEFT TOP RIGHT BOTTOM restricts numerical profiles only. Add --angle DEGREES for a suspected off-axis direction. The default tests twelve orientations in 15-degree increments. Strength is based on sustained signed edge contrast across three run lengths.

Open surface/index.html to switch maps and adjust display brightness without changing the analysis. Inspect the 26 absolute thermal PNGs and both [relative maps](#reference-relative-review) per camera. Each of reference, grey, smooth, matcap and normals has vertical, horizontal, straight (strongest sampled direction), grid (perpendicular edge density) and repetition (three approximately equally spaced parallel responses) maps. The curvature.png map shows local normal change, saturating at 20 degrees per sample. It approximates visible bending, not intrinsic mesh curvature. Brighter means stronger within each map type. No universal brightness cutoff certifies quality. Inspect the forehead, cheeks, eyelids, chin and neck independently. Compare neighbouring views to distinguish camera alignment, lighting and actual modelling defects. Preserve the raw maps and surface.json reports.

Add a surface object to each grey subject. Its revision must match the current master. Include every camera ID under views. Put underlying form review images, paired comparisons, revision history, topology observations, repair and retest notes in evidence. Document which changes between smooth and styled captures are intentional and verify them against the reference. If smooth and grey captures are pixel-identical, explain the reason in identical_reason for that view. Never duplicate a capture to satisfy the check.

```json
{
  "surface": {
    "revision":"r3", "verdict":"PASS", "blockers":[],
    "structure":"PASS", "topology":"PASS",
    "obj":"base/master.obj", "mesh_maps":"base/mesh-maps",
    "report":"base/surface-review.md",
    "views":{"head-front":{"verdict":"PASS","relative_lines":"Brow direction matches the oblique.","relative_form":"Cheek plane preserved in profile.","observation":"The brow edge follows the arch. No repeated transverse bands remain across the cheeks."}}
  }
}
```

Old approvals lack the required evidence. Reinspect before proceeding. The checker verifies files and recorded decisions. Reviewers judge whether the visible pattern is faithful.

## Background checks

In each grey and textured subject record set contrast to a project-relative JSON file. Key it by all eleven geometry pass names for grey or by engine for textured. Include every view under each pass. Example of a single entry inside one pass below.

```json
{"head-front":{"backdrop":"charcoal and ivory","colour":true,"greyscale":true,"coverage":"complete","paired":true,"light":"checks/light.png","dark":"checks/dark.png"}}
```

For a single sufficient background set paired to false and omit light and dark. For paired checks record the two distinct project-relative captures. Coverage means every edge remains distinguishable in colour and greyscale across the pair. Include inspection previews, masks and findings in evidence. Reviewers check actual contrast. The checker verifies recorded coverage and file integrity. Record reference and LOD contrast observations in their findings logs.

## Required review records

In both grey and textured subject records add analysis mapping every view ID to its comparison output directory. Keep all inputs inside the project. Measurements store relative input paths and fingerprints. Include the registered inputs, masks, points and native logs in evidence. Provide components keyed exactly as planned, assembly for the whole subject, and fit_checks for every required fitted body. Use the same review object format for each. The revision must match the subject. Sheet subjects require native_engine true and a capture_log path. Record actual engine backend, mesh ID, camera transforms and output paths. For textured only, include reconstruction with independent and fresh_context true after the blind assessment. These fields attest to actual checks. The validator cannot detect a false attestation.

```json
{
  "contrast":"review/contrast.json",
  "analysis":{"front":"review/front"},
  "components":{"cloak":{"revision":"r3","reviewer":"form reviewer","verdict":"PASS","report":"reports/cloak.md"}},
  "assembly":{"revision":"r3","reviewer":"assembly reviewer","verdict":"PASS","report":"reports/assembly.md"},
  "fit_checks":{"male":{"revision":"r3","reviewer":"fit reviewer","verdict":"PASS","report":"reports/male.md","actual_body":true}},
  "native_engine":true,
  "capture_log":"captures/native.json",
  "reconstruction":{"revision":"r3","reviewer":"fresh reviewer","verdict":"PASS","report":"reports/blind.md","independent":true,"fresh_context":true}
}
```

Each report must identify actual evidence, verdict, observed differences, change attempted and regression checks. For fit reports include the body revision, worn views and attachment checks. After two ineffective repairs name the replacement technique and compare it against the original baseline. Old approvals without these records require reinspection.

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
      "retest":"Repeated both profiles and the rear after reshaping the jaw. All required views inspected across eleven passes.",
      "verdict":"PASS",
      "blockers":[],
      "evidence":["base/grey/source.blend","base/grey/findings.md"]
    }
  }
}
```

Use actual observations. Record REJECT for mismatches and BLOCKED for missing evidence. Preserve previous attempts separately. After repairs compare again before changing the verdict. Run `python3 scripts/gate.py PROJECT STAGE --pass-review` to verify the record and files. Require success before advancing or declaring that stage complete. A changed upstream file invalidates downstream decisions. Preserve earlier records and repeat their dependent reviews. If Python is unavailable, perform equivalent checks manually and disclose the fallback.

## Facet comparison

For `"style":"high-res-low-poly"` only, annotate the evaluated OBJ used for the mesh maps. Export one JSON array of deliberate region names in OBJ triangle order. Use the same region ID for all faces supporting one visual facet and the reserved name `smooth` for continuous areas. Use separate names for disconnected islands. Preserve the mapping through triangulation. A small example is `["cheek-L","cheek-L","smooth","smooth"]`.

Run `python3 scripts/facets.py base/master.obj base/regions.json base/facets.json` from the tool root with actual project paths. Inspect the report even on rejection. It counts support triangles, tests shared-edge connectivity and reports geometric bends inside and between regions. It cannot infer intent, evaluate custom normals or judge appearance. Verify the labels against visible edges, surface normals and wireframe overlays. Reject one face per visible plane, disconnected groups, misleading labels or tessellation leaking through. Two connected faces are a minimum structural check. Prefer many supporting faces as needed for fidelity.

Include the following object in each grey subject record and add the actual overlay images and foundation evidence to the evidence list. The checker recomputes the report from the current geometry and labels.

```json
{"facets":{"revision":"r3","labels":"base/regions.json","measurements":"base/facets.json","report":"base/facet-review.md","verdict":"PASS","blockers":[]}}
```

An unguided Decimate experiment may guide plane placement. It cannot supply master evidence or a production LOD. The provisional [guided route](same-planes.md#guided-decimate) can supply the styled grey master when declared in scope.json, and is the only full route that accepts single-triangle planes. Production reduction still requires textured approval.

## Reference-relative review

Include a non-empty form_study file path per reference subject in reference.json. For example, use "form_study":"base/planes.md" and list any companion overlays in evidence. Include annotated coordinates or diagrams, cue classification, confidence and cross-view checks. Older approvals need revalidation. The stage checker fingerprints the study.

The same surface.py view command produces two additional mandatory PNGs beside the 26 absolute maps. Compare registered native evidence without local warping. Keep the common framing fixed across revisions.

* **relative-lines.png** compares illustrated luminance with grey using twelve sampled orientations, local axial support as a length proxy, contrast strength and nearby position in both directions. Green indicates local agreement, red an extra model response, blue a missing response and yellow an offset or changed response. Black indicates no significant response, white weak or ambiguous evidence. Intensity tracks response strength within the class. This is a neighbourhood test, not exact segment assignment. Inspect clipped or mismatched silhouettes in the separate contour comparison.
* **relative-form.png** estimates apparent relief at two scales from luminance slopes under a common frontal-light assumption. Red indicates stronger model variation, blue possible over-smoothing, green similar relief and grey unreliable or weak evidence. Black is background. These are shading proxies, not recovered physical normals, depth or signed curvature. Colour changes, conflicting scales and boundaries lower confidence. Unknown lighting, paint and material can still create false signals even in green areas.

For each view record reference-relative line and form findings, including preserved intentional features, possible excess and missing detail, uncertainties and adjacent-view verification. Compare transition direction, density, proportion, planes, silhouette and hardness. Use actual normals, depth, grazing light, overlays and wireframe to separate form from shading. Fix only corroborated mismatches. Compare with the previous revision in the same framing. A darker map alone never passes review.

Apply the [geometry fitting and head evidence rules](shape-fitting.md) at grey review. Keep composition locked through fitting. Separate skull, hair and assembly findings. Reject regressions even when average landmark error falls.

For facial work apply the [head study protocol](head-study.md) at both reference and grey review. Lock reference evidence before modelling. Require a bare head verdict before fitting hair.

Apply the [portrait protocol](portrait.md) to facial subjects from reference capture through grey review.

## Record humanoid anatomy

For new humanoids and rebuilds, use an authorised, compatible neutral base mesh for each region where one is available. Record each unequipped character once in `scope.json` under `anatomy`, keyed by subject. A full humanoid requires both `head` and `body`. A scoped study records its own region. Omit equipment. Reuse the same anatomy for equipped variants. Preserve existing approved ledgers. Add these fields on the next relevant revision and renew affected reviews.

For example, include this entry in the scope. Substitute real values and the 64-character lowercase SHA-256 of the actual source file.

```json
"anatomy": {
  "base": {
    "head": {
      "route": "neutral", "source": "Studio collection", "version": "2",
      "object": "Head", "sha256": "<source digest>", "allowed_use": "Internal study",
      "verified_neutral": true, "control": "Portrait study 4"
    },
    "body": {
      "route": "direct", "exception": "incompatible", "suitable_available": false,
      "checked": "Project, supplied files and permitted library",
      "reason": "Only a fused seated torso was available. It lacks limbs for the required rig.",
      "control": "First body study, use original drawings"
    }
  }
}
```

Identify the best prior comparison for each region in `control`, or state why only the original art is available. Verify neutrality in the authoring tool. Keep source files and licences in the authorised asset store. For a direct build record the checked locations and a concrete reason under `unavailable`, `rights` or `incompatible`. For an explicit user prohibition instead use `exception: opt-out`, `instruction` with the actual request, `explicit_no_base: true` and `reason`. A fresh build alone does not qualify. Only for an existing repair use `route: repair` with the same source identifiers as neutral, `rebuild: false` and `repair_scope` in place of `verified_neutral`.

Include an `anatomy_review` entry in the corresponding subject row of both grey.json and textured.json. Supply one entry per declared region. For a neutral source or repair, verify the source recorded in the working scene and copy its actual digest to `source_sha256`. Omit that field for direct work.

```json
"anatomy_review": {
  "head": {
    "working_object": "Head fit 02", "source_sha256": "<verified source digest>",
    "comparison": "reviews/grey-head.png", "verdict": "PASS", "regression": false,
    "findings": "Upper lids cover the iris as drawn. Earlier cheek width is retained in profile."
  },
  "body": {
    "working_object": "Body fit 03", "comparison": "reviews/grey-body.png",
    "verdict": "PASS", "regression": false, "findings": "Shoulder height agrees in front and side views."
  }
}
```

Use actual findings and new renders for each stage. The PNG can be an existing comparison sheet covering the original target, prior control where available and the current revision at matched scale, front, both 54° views and both profiles. Inspect the bald head through the shoulders and the minimally clothed body separately. Recheck the textured export. A single combined sheet may serve both if it shows sufficient detail.

Within grey, after verifying the reference pass, run `python3 scripts/anatomy_start.py PROJECT base` with the actual subject ID before fitting gear. Correct any failed comparison first. The ordinary stage checker also verifies records, source consistency and comparison files and fingerprints the evidence. These checks cannot verify a licence, prove scene ancestry or judge likeness. Inspect the scene and images directly. No additional approval stage is created.
