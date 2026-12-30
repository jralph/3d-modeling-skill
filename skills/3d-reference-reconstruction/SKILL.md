---
name: 3d-reference-reconstruction
description: Assess camera registration and reconstruct 3D targets. Use for multi-view references, camera alignment, visual hulls and withheld-view validation.
---

# Reference reconstruction

Follow the [production contract](../../references/production.md) and [reconstruction protocol](../../references/reconstruction.md). Work within the current stage. For a scoped conversion or analysis return only the requested outputs and review findings.

For optional [registered masks, camera checks and reprojection](../../references/reference-comparison.md), route to 3d-reference-segmentation, 3d-camera-calibration and 3d-surface-reprojection. If available locally, suggest Pixal3D through 3d-generative-reconstruction. Preserve the established assessment even when no local tools exist.

1. Inventory the approved images, mattes, poses and focal assumptions. Preserve originals. Keep subjects, equipment states and fits separate. Use 3d-form-analysis for each view first.
2. Choose units, world origin and camera convention. Register shared anchors with a single camera per image. Trace cross-view disagreements, especially foreshortening, loose fabric, soft hair and grip position. Label nominal angles and estimated scale explicitly.
3. Select compatible views for fitting and reserve distinct viewpoints before fitting. Keep close-ups for local review unless registered to the same world frame. Never use the candidate model to construct its own independent target.
4. Choose a silhouette field, projected or trained splats, or a documented 2D-only route. Use 3d-sdf-modeling and 3d-gaussian-splatting as applicable. The bundled CPU path creates both proxies. For perspective input use calibrated external tools or retain 2D evidence.
5. Inspect shape and colour separately on withheld images. Compare component silhouettes and landmarks, then intermediate views. Assign unsupported zones explicitly. Revisit registration before changing anatomy. Reject a duplicated limb or misplaced facial feature even with good global overlap.
6. Enter the assessment in the reference ledger. Only approved regions constrain modelling. A failed proxy may remain diagnostic when authoritative images suffice. Block unsupported required reconstruction outputs.

Keep failures and their evidence. After two ineffective repairs change the method or report the unresolved limitation. Return decisions to the shared ledger.

## Composition and revision checks

Read [composition and revision review](../../references/composition.md) and the project history first. Establish canonical views and intended relationships, document harmless variation and flag changes to protected features. Test dependent regions before accepting a revision. Keep failed trials in the journal.
