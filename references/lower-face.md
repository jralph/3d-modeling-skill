# Jaw, chin and ears at fixed posture

Use this optional comparison when the chin recedes, the throat looks square or the back of the head looks too full. In reference, work on an independent neutral guide. In grey, use reversible copies of the same master. Keep the original artwork and follow the [production stages](production.md).

## Separate the causes

If the corner changes as the light moves, [separate cheek geometry from lighting](plane-study.md) before sharpening the edge.

1. Start with [posture](posture.md) and [cranial proportions](cranial-study.md). Use a neutral expression and an unobstructed bald head. Keep crown, chin base, nose, eyes and shoulders stationary. Lock the camera, scale, illumination and pose. Keep the source and a zero setting for every change.
2. Separate the **visible silhouette under the chin** from the **shaded jaw plane**. First test the rise towards the throat without moving the chin pad. Then test definition near the jaw angle. Inspect the underside and both turns for a hollow, a rigid diagonal ridge or a shadow continuing into the chin.
3. Check how the jaw meets the throat. A correct rise can still end in a sharp corner. Inspect a centre section in millimetres and compare its change of tangent over the same interval. A wider transition can help if the drawings support one. Keep bone landmarks and the lower neck fixed. Avoid imposing either straightness or curvature.
4. Test chin projection alone. Compare the pad to both nose and lips. If only one distance agrees, inspect the other feature before moving the chin further. Preserve lower-lip support and the fold beneath it.
5. Test ear height and setback separately. Move each ear as a unit and blend only at its attachment. Check that its shape survives and inspect the back. A shift changes the space behind the ear even if the skull stays still. Compare total profile depth before altering the vault. Preserve supported asymmetry.
6. First obtain an unaided review of anonymous rows, then a separate review against the art. Test promising combinations through the whole turn. Record disagreements, counterexamples and any unresolved issue. Check contacts, skin continuity, eye rigidity, collar and hair fit on the assembled model. Recheck the accepted placement using the original posture checks. This experiment cannot approve a stage.

## Run the optional profile measurement

Use the [cranial config](cranial-study.md#run) with these changes.

* Give each reference group just `left` and `right` level profiles with native `image`, `crown`, `chin` and a matching white foreground mask or documented channel separation. Allow at least 10% of head height below the chin.
* Keep all ten calibrated renders, the saved scene and the same [posture mapping](posture.md#3-capture-and-measure) for every trial. Replace `eye_down_mm` with `ear_back_up_mm`, a pair of signed millimetre offsets. Use `[0,0]` for the control and for jaw-only edits. For example, `[2,1]` moves both anchors 2 mm back (+Y) and 1 mm up (+Z). These are examples, never targets. Per-view masks require only the two profiles. Set `anchor_tolerance_mm` for numerical precision.
* Run `python scripts/lower_face.py study.json result.json` with an unused output path. Check the reported sample pixels against each original image. A changed mapping, undeclared anchor movement, missing boundary, clipped silhouette or changed camera invalidates the trial. Fixed points alone cannot establish rigidity across the whole surface.

## Interpret the evidence

All percentages use projected crown-to-chin height. The right profile is reflected only for arithmetic. Output pixel coordinates refer to the original view.

* Foremost points sampled every 1% from the crown in the 55–72%, 72–81% and 88–95% bands estimate nose, lip and chin pad. Positive gaps mean the chin is further back.
* At 18% and 30% of head height behind the nose, take the median first background pixel over five columns below the chin. Positive `rise_pct` means the second boundary is higher. This chord cannot measure the internal jaw edge or the shape of the entire bend.
* The rear contour uses the median over 30–41%. Compare total depth with the distances either side of the projected model ear anchor. Use the same named point on every model. A painted ear rim and a vertex at the ear root have different meanings.

The bands are heuristics for compatible humanoid profiles. Inspect masks and sample locations for hair, adornments, unusual proportions, bad registration and camera tilt. Discard misleading comparisons. Report each artwork separately, including variation and pixel uncertainty. Never fit a score, infer absolute anatomy from one painting, or count correlated generations as independent evidence. The result is always `REVIEW`.
