---
name: 3d-facial-sculpting
description: Sculpt a continuous high-resolution head from portrait references. Use when building facial planes, correcting identity drift or replacing patch-built faces, before hair, texture or LOD.
---

# Facial sculpting

For a humanoid build or rebuild, confirm the [anatomical source](../../references/humanoid-bases.md) and use a clean copy of the suitable authorised head where available. Exclude prior fitted deltas on fresh builds. Confirm the initial skull and shoulder placement with 3d-posture-review before local sculpting. Reopen the check if the head moves or the shoulder line changes. Follow the [posture protocol](../../references/posture.md).

Use the [rotation protocol](../../references/rotation.md) for the bald sculpt. Test actual lid clearance, contact and gaze. Keep sculpt fixes local and inspect adjacent angles before accepting a change.

Read the [production contract](../../references/production.md), [head study](../../references/head-study.md) and [portrait protocol](../../references/portrait.md). Coordinate with 3d-facial-modeling and the chosen art direction. Never change stages through a local review.

For resting lips and similar folds, optionally [test sight lines in section](../../references/fold-visibility.md). Check whole-mesh intersections separately. Preserve the junctions and review the visible profile after changing the inner surfaces.

For a reusable head preserve the native cage, levels, masks and rigid parts. Use [bounded transfer and local reconstruction](../../references/blender-humanoid.md#transfer-and-refine) and check the uncovered neck against the body before adding hair.

For the order from smooth likeness to expressions, planes, brows and makeup, follow [finish a face](../../references/face-finish.md). Keep facets drawn in a reference out of the smooth sculpt.

1. Lock the reference library and classify observed, inferred and contradictory features. For a fresh rebuild, start empty. Keep old controls, prior meshes and derived volumes outside construction. Open prior output only for a separate retrospective after independent review.
2. Mark forehead, orbital rims, zygoma, muzzle, mandibular angle and chin. Block primary masses, neck insertion and skull depth. Lay out the intended plane hierarchy immediately. Compare all ten angles and sections before detailing.
3. Use a connected high-resolution surface. Multiresolution sculpting, local remeshing, implicit fusion or a sampled surface with adaptive topology are viable. Preserve landmarks through each resample. Join the brow shelf to the frontal bone, roll the cheek into the muzzle and build an actual nasal base. Separate the alar groove from the nostril. Resolve the philtrum, paired peaks, oral seam and corner insertion without gluing tubes to skin.
4. Seat anatomical globes in orbital cavities. Wrap eyelid margins with thickness and unequal upper and lower contours. Tie both corners into the socket. Review sections, grazing light and silhouettes. Build each ear separately from its own evidence, including root, concha, tragus, antihelix, helix and lobe.
5. Inspect normals, signed sections and depth changes beside the inferred targets. For a faceted style use groups of supporting polygons, retaining quiet areas. Check seams, orientation, thin sheets, hidden contacts and deformation. Do not treat raw mesh triangles as designed facets.
6. Run a separate images-only recognition review on the bare head. Resolve disagreements before hair fitting. Then review the hair envelope, isolated hair and assembled identity. Save revision-bound findings. Reject significant drift even when technical checks pass. After two ineffective edits change method.

Apply the [construction guide](../../references/construction.md) at the relevant scale. Keep native detail studies independent and check modular character joins uncovered before fitting equipment.

For organic work use 3d-organic-sculpting and the [sculpt and measurement protocol](../../references/sculpt-and-measure.md). Validate reference landmarks under uncertainty before fitting. Inspect the actual mesh across lighting changes. Use [component and motion evidence](../../references/assembly-index.md) for assembled work.

Do not automatically subdivide a repaired fold. Compare the original and revised section sweep, clearances and expression on the evaluated surface. See [construction choices](../../references/hybrid-construction.md).
