# Composition and revision review

At reference, [assign regional authority](rotation.md) for anatomical subjects. Record how certain each camera is. An estimated camera is diagnostic and cannot silently relabel a required view.

Keep the four [production stages](production.md). Work on the object and its relationships first. A 1:1 design verdict means fidelity to the intended composition at the specified views and distances. Explain minor differences such as a shifted loose strand, a small fold or a change in highlight. Reject a small but conspicuous change to identity, proportion, construction, attachment, expression, negative space or silhouette. Several individually harmless changes may alter the whole. A photographer's crop and a character's pose are different variables.

## Reference order and authority

1. Record original artwork and design intent. List invariant relationships and acceptable variation before fitting. Preserve approved imagery, including inconsistent secondary studies.
2. When generating, establish front and profile anchors. Inspect scale, contact points, facing, feature spacing and major masses. Then add both sides at 35°, 54° and 72° and the rear. Validate the early volume before generating other views and detail crops. Repair individual unapproved views. When reusing approved references, perform these checks in the same order without regenerating.
3. Name the authority for each disputed feature. A profile often governs projection. A front view may govern spacing. Use obliques for plane turns and rear or overhead studies for attachment and occlusion. Evidence specific to the feature takes precedence over a blanket view ranking. An estimated volume has the lowest authority.
4. Record the evidence basis for decisions. **measured** means directly observed values with source and units. **generated** means supplied by synthesis. **inferred** means derived under stated assumptions. **artistic** means a deliberate design judgement. A measurement on a generated illustration remains an image measurement. Document secondary sources and uncertainty in the review.
5. For every view assign match, minor, conflict or unknown with a concrete reason. Resolve material conflicts before approval. Record harmless differences and the permitted use of uncertain regions. An unreliable reconstruction can remain rejected alongside a passing reference library.

## Run a reference study

Use paths relative to the tool root for commands. Inside each config, file paths resolve from its own directory. Ledger paths resolve from PROJECT. Create a fresh output directory per attempt. Keep images and masks registered to the [frozen 2D targets](specialists.md#reference-targets).

```sh
python3 scripts/composition.py study PROJECT/study.json PROJECT/study
```

Example study.json for one view. Expand views to every camera and add a cameras path to the [camera manifest](reconstruction.md#camera-manifest) when compatible. The camera subset can be smaller than the sheet. Specify band_fraction for cross-projection. Use an evidence-based value below 0.1, for example 0.015 of foreground height for approximate mask alignment. Set it before inspecting residuals. Record why it suits this subject.

```json
{"canonical":["front"],"views":{"front":{"image":"front.png","mask":"mask.png"}}}
```

For each registered level view, intersect all other compatible silhouettes and project the resulting voxels into that omitted camera. This cross-validation rotates the omission through the set. Keep it separate from any untouched final evaluation set. A later leave-one-out experiment using all cameras cannot be cited as an independent final test. The heatmap shows warm excess projection, blue missing coverage, light grey disagreement within the band and dark teal shared foreground. Brighter means farther beyond the band. Compare IoU and beyond-band area relative to the union. A hull fills concavities and occluded gaps. Check the opposing view and adjacent angles before blaming an illustration. No threshold determines the verdict.

Inspect all seven layers against the original. Reflectance divides colour by broad luminance, lighting is a masked low-pass estimate, occlusion highlights local darkening, depth measures distance from the silhouette, normals encode gradients of apparent relief, material highlights chromatic changes and planes respond to local luminance breaks. These single-image hypotheses are confounded by pigment, shadow and lighting. They are unsuitable for metric depth, true normal claims, direct baking or automatic material generation.

Add composition and history to each reference.json subject, alongside its reconstruction_assessment. Use projection_limit when no cameras are supplied. Each decision must cover a named planned view.

```json
{
  "composition":{
    "config":"study.json","bundle":"study",
    "authority":"Approved front governs stance and clasp position",
    "invariants":"Clasp below collar between overlapping panels",
    "variation":"Small edge folds and highlights",
    "review":"composition.md","projection_limit":"Only one drawing exists",
    "decisions":{"front":{"result":"minor","reason":"Cuff fold changed without moving the seam","basis":"artistic"}}
  },
  "history":"history/00000.json"
}
```

## Section checks

```sh
python3 scripts/composition.py sections PROJECT/sections.json PROJECT/sections
```

```json
{"field":"target/field.npz","mesh":"master.obj","levels":{"jaw":1.53,"cheek":1.58},"band":0.018}
```

Use project units and actual landmarks. The current tool intersects a Y-up triangulated mesh with horizontal planes snapped to the nearest field row. Screen right is +X and down is +Z. Orange traces every intersected triangle segment. Cyan shows the field boundary and darker teal indicates the chosen symmetric uncertainty band. This is a display allowance, not statistical confidence. Check all loops. Extents include hair, garments and equipment. Export isolated parts for anatomy. Use external section tools for vertical cuts. Record measured cuts separately from the inferred envelope.

## Camera fitting and regression

```sh
python3 scripts/composition.py compare PROJECT/compare.json PROJECT/comparisons
```

```json
{"views":{"front":{
  "reference_mask":"mask.png","candidate_mask":"candidate-mask.png",
  "before":"previous.png","after":"current.png","split":0.6,"limit_px":8,"zoom":0.025,
  "regions":{"eye":{"box":[100,100,160,135],"pixel_limit":12,"fraction_limit":0.02}}
}}}
```

The camera proposal uses inverse bilinear sampling of a signed silhouette field, bounded least squares and a robust loss. It fits the upper rows above the split, then reports IoU on both partitions. Positive dx moves right and positive dy moves down. Scale acts around frame centre. Keep the raw baseline. Reject a limit hit, degraded held-out fit, or a camera change that masks an anatomical error. Validate again on another camera and recapture the model before adopting any change. The lower rows offer a spatial check within the same image. Full differentiable mesh or material optimisation requires a separate backend.

The regression tool uses raw aligned RGB pairs, independent of the fitted transform. It reports the fraction of pixels whose largest absolute channel change exceeds pixel_limit. Boxes use exclusive right and bottom. Recheck marked regions, their neighbours and the whole assembly. Check mesh deltas where possible. Render noise and matched silhouettes can conceal or simulate a regression.

Add regional_review to each grey, textured and LOD subject. Cover all components and subdivide salient areas. Preserve rejected, provisional and blocked states in working records. Only accepted regions pass. Include section and optimisation report paths or a reason why the method is unsuitable. Store all supporting captures and configurations under evidence.

```json
{"revision":"v3","report":"regions.md","retested":["jaw","mouth"],
 "regions":{
   "jaw":{"basis":"measured","status":"accepted","changed":true,"neighbours":["mouth"],"finding":"Profile and both 54° views agree"},
   "mouth":{"basis":"artistic","status":"accepted","changed":false,"neighbours":["jaw"],"finding":"Expression preserved"}
 },
 "sections":{"report":"sections/report.json"},"optimisation":{"reason":"Fixed calibrated cameras"}}
```

## Persistent history

Read the project history first. Keep one writer per journal. Each numbered entry records one attempt. Keep the linked evidence unchanged and append later corrections. Refer to a durable report that includes sources, controls, expected and actual effects and affected regions. After two ineffective attempts change technique. Earlier projects supply hypotheses only.

```sh
python3 scripts/decisions.py PROJECT/history
python3 scripts/decisions.py PROJECT/history --append PROJECT/event.json
```

In event.json use the exact stage, subject and revision. Evidence resolves from the journal directory. Allowed outcomes are TRIAL, REJECT, BLOCKED and PASS. Link each passing ledger subject to its numbered entry via history. The checker verifies that prefix, so appending a later attempt preserves old approvals. Hashes detect changes against the sealed ledger. They are not signatures.

```json
{"subject":"base","stage":"grey","revision":"v3","method":"Paired section comparison","observation":"The jaw is closer but the lip seam moved","outcome":"REJECT","next":"Restore the seam and repeat both profiles","evidence":"../v3-review.md"}
```

Apply the [geometry fitting and head evidence rules](shape-fitting.md) at grey review. Keep composition locked through fitting. Separate skull, hair and assembly findings. Reject regressions even when average landmark error falls.

## Opposite views

Before fitting, compare front with back and left profile with right profile where available. An orthographic camera rotated exactly 180° about the same vertical axis, at zero elevation and zero roll, with scale, pose, included components and crop fixed, sees the same outer width on each horizontal row. This holds for asymmetric meshes. Occlusion, painted outlines or uncertain segmentation still require inspection. Left and right 54° cameras are **not** opposite.

Use registered, isolated black and white PNG masks in the same frame. Run the following for each relevant pair, with the row interval, tolerance and heat scale chosen in the project. The first row is included and the last excluded.

~~~sh
python3 scripts/head_width.py left.png right.png pair-check --top 88 --bottom 557 --tolerance 8 --scale 24 --opposed
~~~

Read the width column and the pair summary. The heat image also includes translation and asymmetric side differences. For widths A and B and one fixed orthographic width W, the two absolute errors sum to at least |A−B|. Their minimum possible average is |A−B| / 2. A difference above twice the tolerance means that no single row width meets both bands. This bound tests a proposed shared projection. It cannot calibrate unknown art or prove an anatomy error.

Inspect the cause before sculpting. Keep the originals. Correct a registration error once using independent anchors and record the transform. When the art genuinely differs, name a primary source per feature and retain secondary views with limitations. Keep raw errors visible. Never subtract the bound from scores, adjust a camera to favour a candidate, or excuse an incorrect feature. Verify the same test on opposite renders to detect pipeline drift.
