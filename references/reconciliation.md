# Spatial reference review

Keep the production order **reference, grey, textured, LOD**. All three passes below belong to reference. A neutral camera fixture is an aid to observation. Never use the proposed sculpt, its renders, a derivative or its fitted landmarks to teach the generator what the target should look like.

## 1. Establish the design

Preserve the original and every first-pass source at native size. Reuse existing artwork. For new work, establish front and profile first and complete the [view plan](sheets.md). For each group lock framing, side, pose, expression, lighting, accessories and intended asymmetries. Label every discrepancy by view and region. Consider camera, expression, illustration and anatomy separately. Assign [authority by feature](rotation.md). Front can establish spacing, profiles depth, obliques transitions. Unseen areas stay uncertain.

For an older six-angle set, retain the six. Add 35° with front and the corresponding 54° as context. Use 54° and profile for 72°. Record actual inputs and their roles. Never invent a missing first-pass image. Run initial [composition checks](composition.md) and target maps now. For an experiment test a small coherent group such as the bare head first. An experiment cannot close production.

## 2. Illustrate against a spatial reference

Use an independent stock head, mannequin, simple volume or previously established dimensional proxy. Keep the source, provenance, unit scale, orientation, frame and pivot. Use one rigid subject per turn. Frame each crop separately. Use separate rigs for different poses or fits. Never place a wearer inside an isolated equipment reference. An existing reconstruction may help only where supported by independent reference evidence. A splat can check visibility. A signed distance field can check volume. Neither establishes an unseen feature.

If the stock proportions obscure identity or opposite sides drift, [test a calibrated head](calibrated-guides.md). Reserve independent drawings before adjusting it. Report separately how well the rig matches the artwork, how closely each illustration follows the rig and how well opposite illustrations agree. A calibrated head requires kind calibrated and a trial record in its rig entry. Unmodified guides can retain the neutral format.

In a disposable Blender session use a saved scene, square pixels, upright unit-scale orthographic camera on the negative Y axis looking towards the pivot, Z up. Frame all views with clear margins and one contrast background. Remove lens shift, border, camera animation and render effects that move pixels. Set live scene resolution to the intended output. The capture script writes a fresh directory with PNGs and guides.json.

~~~sh
blender -b -Y neutral.blend --python-exit-code 1 -P scripts/blender_reference_guides.py -- guides --pivot 0 0 1.55 --source "Independent adult mannequin"
python3 scripts/reconcile.py guides --source neutral.blend --exclude candidate.blend
~~~

Replace the example pivot. Add --vertical to the Blender arguments for whole subjects. Omit --exclude when no candidate exists. Repeat it for extra withheld sources. Sheet yaw is negative towards anatomical left. A positive Blender Z orbit from −Y gives negative sheet yaw. The 5° sweep still requires distinct exact 54° and 72° captures. Verify the matrices, visibility, crop, pose and scale. Hashes can detect a reused file. They cannot prove the provenance of a derivative.

For every new second-pass image, supply the original design, relevant first-pass views, the exact corresponding spatial guide and the discrepancy list. Use the same approved front for identity and expression. Include an adjacent or opposite view when useful. If input slots are limited, keep the original, guide and at least one relevant first-pass anchor. Save the actual prompt, image inputs, transformations and generation ID if available. Ask for one native illustration in the original style. Keep the guide authoritative for projection and occlusion only. Require a recognisable individual with the same underlying volume, asymmetries, jaw articulation, gaze, handedness and attachment positions. Apply [native resolution](construction.md) to each new panel. Preserve both sets unchanged. Omit regeneration on a fixed-source request and keep all applicable evidence checks.

## 3. Validate before choosing

1. Present both sets in unlabelled, counterbalanced order to a fresh images-only critic. Check recognition, eye-line, transitions, silhouette, proportions and plausible motion. Record the verdict before giving feedback, metrics or the original. Have a separate critic examine the source design, both sets and spatial guides independently. Withhold the candidate from both. Keep any self-review provisional.
2. Inspect consecutive turns together at comparable scale. At 35° examine the far cheek and eye spacing. At 54° examine bridge overlap, cheek projection and jaw turn. At 72° verify the transition to profile, ear root and far-eye occlusion. Test both directions. Use the geometry of the specific face to interpret visibility. A generic eye visibility rule can distort an unusual design.
3. Test nominal and estimated [camera poses](rotation.md#test-the-camera-before-editing-the-mesh) independently of the candidate. Use independent proxy landmarks or frontal spacing and paired profile depth. Withhold eye or mouth features. Report bounds, sensitivity, residuals and limitations. Numerical agreement never replaces visual review. Keep nominal labels. Never bend anatomy to satisfy the wrong angle.
4. Record the selected image per view and the authority, protected features and disputed areas per region. Preserve the original expression and design. A cleaner illustration can be a worse match. Recompute composition, target maps, spatial evidence and dependent detail studies from the selected sources. Test the unchanged candidate only after this choice.
5. Repair one failed view and reassess both neighbours, its opposite and the full sweep. If framing improves but shape regresses, reject the edit. After two unproductive attempts change method, for example use a calibrated independent volume. Keep disputed evidence advisory. Block progression if required views or the identity remain unresolved. Never mirror the artwork into a missing panel, average incompatible faces, relabel an estimated angle or sculpt one compensating distortion per camera.

## Paired heads

Compare bare heads in both directions at 35°, 54°, 72° and 90°. Inspect raw framing first, then compare at a common crown-to-chin height with the right side reflected for inspection only. Keep pose, elevation, pitch and roll fixed. Isolate the vault, forehead, socket positions, ears, nose, lower jaw and neck. Document changes to the silhouette separately from internal landmarks. An outer contour cannot describe eyelid or lip shape.

For one level orthographic head the true opposite profiles project the same outer silhouette after reflection, even if the two halves differ. At intermediate pairs an approximate match is useful for an approximately bilateral design. Surface detail, ears, brows, scars, gaze and expression can legitimately differ. Preserve an intentional structural asymmetry if it remains anchored to the same side across neighbouring views and is supported by the design. Never enforce a universal symmetry threshold. Investigate broad unexplained drift in the vault, jaw spacing or eye placement before accepting the set.

Prepare paired.json next to the images. Each entry supplies the image, an aligned foreground mask and native crown and chin rows. Use black background, white subject. Trace the same extent on both sides, removing obstructions. Use a head-specific frame. Preserve the untouched source and record any mask limitations.

~~~json
{
  "left72":{"image":"a.png","mask":"a-mask.png","crown":120,"chin":1550},
  "right72":{"image":"b.png","mask":"b-mask.png","crown":128,"chin":1541}
}
~~~

~~~sh
python3 scripts/bilateral.py paired.json paired-report.json
~~~

Use left35, right35, left54, right54, left72, right72, left and right for production. For clear studio renders a validated red or red_minus_blue method with threshold in 8-bit channel units may replace mask. Inspect separation by eye. Use a traced mask if ambiguous. The diagnostic records size difference relative to mean frame fill. It centres each outline at the median of the midpoints from 20 through 35 percent of head height and samples 101 horizontal rows. It applies translation, uniform scale and inspection reflection only. Span is the absolute difference in projected widths. Outline compares both edges separately. Values use head height as the denominator. The vault band covers 6% to below 38%. Bands are approximate and may include ear, brow, jaw or neck. Check landmark uncertainty, actual anatomy and the separate [opposed width test](composition.md#opposite-views) before reaching a verdict.

For facial sheets and complete named head turns put bilateral in the reference and grey subject rows, with config, report and findings keyed by 35, 54, 72 and 90. Each finding records camera, vault, jaw, asymmetry, decision, verdict and blockers. The gate recomputes both sides from the actual bare images. Review the same views with final materials for shading differences.

## Ledger format

All sheet subjects and subjects with a required rotation supply reconciliation in the reference row. It points to a project-relative JSON file. Other subjects may opt in. Paths in that file are project-relative. The following fragment shows one view. Repeat for every planned key and every related rig.

~~~json
{
  "mode":"guided", "revision":"r1", "original":"art/design.png",
  "first":{"front":"art/first/front.png"}, "discrepancies":"art/conflicts.md",
  "candidate_hidden":true, "withheld":["locked/head.blend"],
  "rigs":{"head":{"source":"stock.blend","folder":"guides","independent":true,"provenance":"Stock mannequin"}},
  "views":{"front":{
    "rig":"head","shot":"front","guide_sha256":"GUIDE_HASH","design_sha256":"DESIGN_HASH",
    "context":{"front":"FIRST_HASH"},"prompt":"One level front portrait with neutral expression",
    "generator":"ImageGen","second":"art/second/front.png","resampled":false,
    "camera":"Both ears visible","anatomy":"Vault and jaw consistent",
    "selected":"first","decision":"First preserves brow spacing","verdict":"PASS","blockers":[]
  }},
  "blind":{"reviewer":"critic A","report":"reviews/blind.md","views":{"front":{"first":"FIRST_HASH","second":"SECOND_HASH"}},
    "fresh_context":true,"independent":true,"before_feedback":true,"images_only":true,
    "design_visible":false,"candidate_hidden":true,"verdict":"PASS","blockers":[]},
  "matched":{"reviewer":"critic B","report":"reviews/matched.md","views":{"front":{"first":"FIRST_HASH","second":"SECOND_HASH"}},
    "fresh_context":true,"independent":true,"before_feedback":true,"images_only":true,
    "design_visible":true,"candidate_hidden":true,"verdict":"PASS","blockers":[]},
  "verdict":"PASS","blockers":[]
}
~~~

Use real SHA-256 values. Keep withheld empty for a new design. Supply context hashes for all first-pass inputs to each generation, including the corresponding old angle when present. When a key is new provide neighbouring anchors and omit that key's first hash in each review. Review verdicts concern the selected set. Record failed alternatives in the reports and history. The sheet must contain the selected file byte for byte. For fixed art use mode fixed, a reason and an authority path to the brief or source record. Provide first for every view, select first throughout and omit the second-pass and guide fields. Fixed mode cannot waive the sheet, resolution or review requirements. Reseal the reference stage after any change.
