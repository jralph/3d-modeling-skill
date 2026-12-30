---
name: 3d-constrained-optimisation
description: Fit bounded geometry changes to matched multi-view references while protecting accepted forms. Use during grey modelling for persistent local silhouette, spacing, profile or landmark errors.
---

# Constrained geometry optimisation

Follow the [production contract](../../references/production.md) and [fitting protocol](../../references/shape-fitting.md). Keep the source immutable and work at full resolution.

Protect rigid assemblies from all non-rigid fields. Across different human meshes [transfer broad offsets](../../references/blender-humanoid.md#transfer-and-refine) in anatomical regions, then reconstruct local features on the destination.

1. Confirm composition, camera calibration, units and correspondence first. Identify which view owns each dimension. Label uncertainty, occlusion and contradictions. Reserve a different direction for validation.
2. Isolate the cause. Remove hair or clothing from inspection when they obscure structure. If the underlying form or topology is missing, rebuild that form separately before fitting.
3. Define a few interpretable, coupled displacement fields with protected anchors, finite bounds, falloff and a displacement budget. Test each alone in all views. Record the starting mesh and planned subjects.
4. Run the bounded solver. Inspect every residual and the safety report. Discard rejected proposals. Never absorb errors by changing the lens, widening tolerances or moving a protected feature.
5. Apply a reviewable proposal to a duplicate. Re-export, verify correspondence, rerender all affected and adjacent views and compare against the previous best and approved references. Check normals, sections, contacts and expression. A numerical improvement can still fail visually.
6. Record decisions, rollback and retest. Change the basis or reconstruct the region after two ineffective iterations. Return evidence to grey review. Texture and LOD remain locked.

## Head studies

Localise width errors by row. Protect eye spacing and distinguish excess width from lateral displacement. Follow the [head study protocol](../../references/head-study.md).

For organic work use 3d-organic-sculpting and the [sculpt and measurement protocol](../../references/sculpt-and-measure.md). Validate reference landmarks under uncertainty before fitting. Inspect the actual mesh across lighting changes. Use [component and motion evidence](../../references/assembly-index.md) for assembled work.
