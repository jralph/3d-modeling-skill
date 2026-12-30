---
name: 3d-geometry-verification
description: Audit local source and evaluated mesh quality, shape changes, diagnostic passes, export integrity and neck compatibility.
---

# Geometry Verification

At every review and retest, request a [fresh blind critic](../../references/review.md#first-visual-verdict) wherever possible. Record the images-only verdict before discussion or diagnostics. Disclose unavailable independent review and keep self-checks provisional.

Use the [production contract](../../references/production.md) and [construction guide](../../references/construction.md). Preserve the current stage and scope.

For a fitted face replay the [rigid eye test](../../references/head-study.md#measured-eye-integrity) on the evaluated assembly. Inspect the cage and the evaluated surface for local reversals, especially within lid margins and mouth corners. Recheck after changing modifier order or levels. For a joined head, optionally [compare contacts by face pair](../../references/reference-comparison.md#static-socket-contacts-in-blender) before and after the edit. Inspect the rear walls independently of the visible lids.

For resting lips and similar folds, optionally [test sight lines in section](../../references/fold-visibility.md). Check whole-mesh intersections separately. Preserve the junctions and review the visible profile after changing the inner surfaces.

Use scripts/blender_detail.py on named feature groups and the complete visible scene. Inspect source and evaluated edge distributions, coverage, modifier state, shape keys and bidirectional sampled distance. A count increase alone proves no improvement. Verify that the object and the measured region correspond to the rendered revision.

Render flat, smooth without custom normals and intended style in the same projection. Inspect true geometric and shading normals separately, curvature, ambient occlusion, depth, wireframe, silhouette and moving light. Save linear float EXR evidence. Compare straight-line heatmaps against the frozen reference. Distinguish painted strokes, real creases, silhouette changes and renderer artefacts.

Check thickness, non-manifold edges, folds and deformation. Export a disposable copy and reimport into a clean scene. Compare scale, transforms, topology, sections and joins. Inspect the same poses in engine. Run scripts/neck.py on each modular interface. Record a specific verdict and remaining mismatches for both visual and technical review.

Return the revision, evidence paths, findings, verdict, dependencies and next correction to the coordinator.
