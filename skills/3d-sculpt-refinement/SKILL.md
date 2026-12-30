---
name: 3d-sculpt-refinement
description: Select, mask, evaluate and roll back local sculpt filters for curved tissue and designed planar surfaces.
---

# Sculpt Refinement

When inspecting imported proxy noise, [mask sharp and identity-bearing features](../../references/reference-comparison.md#surface-and-material-decisions). Compare a reversible local smoothing pass with the untouched input in the same views. Reject loss of silhouette or designed facets.

Use the [production contract](../../references/production.md) and [construction guide](../../references/construction.md). Preserve the current stage and scope.

Duplicate the working state or save a shape key before each change. Trace one defect to a view, cross-section and named surface. Mask its neighbours and mark a protected silhouette band. Work at the lowest level that can express the correction.

Use relax for uneven spacing, surface smoothing for ripples, a narrow crease for a real fold, inflate for deficient volume, scrape or flatten for authored planes and local sharpening at a supported break. Keep strength, radius in physical units, falloff and pass count in the filter log. Evaluate geometry as well as shading. Solving one defect may remove the rim beside it.

Capture identical before and after angles plus a held-out view. Reject collateral volume changes, pinches, grid imprints or coincident sheets. Roll back an unsuccessful pass. After two attempts without a visible gain change the surface construction, distribution of support or reference calibration. Record the new hypothesis.

Return the revision, evidence paths, findings, verdict, dependencies and next correction to the coordinator.

For organic work use 3d-organic-sculpting and the [sculpt and measurement protocol](../../references/sculpt-and-measure.md). Validate reference landmarks under uncertainty before fitting. Inspect the actual mesh across lighting changes. Use [component and motion evidence](../../references/assembly-index.md) for assembled work.
