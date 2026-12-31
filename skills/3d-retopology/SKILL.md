---
name: 3d-retopology
description: Build new surface flow against an existing shape. Plan deformation topology, projection, attributes and recovery of sculpted detail for animation or export.
---

# Retopology

Keep the [production order](../../references/production.md) and a single project ledger. Apply the [construction decision](../../references/hybrid-construction.md) only within the current stage. Return the source, tested state, evidence, remaining risks and next correction to the coordinator.

State whether the target is a full-resolution editable rebuild or a later runtime mesh. Plan flow at blockout. Keep production reductions in the LOD stage. Save an untouched source and a transfer map.

1. Identify the silhouette, negative space, hinge axes, stretch paths, folds and seams that need independent support. Establish rings first. Keep poles away from high compression, the pupil boundary and reflected edges. Use open strips for articulated membranes and preserve their thickness.
2. Retopologise one asymmetric working region. Check it in isolation and on its host. Constrain projection by component, local normals, distance and side of each fold. Inspect misses and back-facing hits. Keep hard parts separate. Do not assume matching vertex indices after remeshing.
3. Compare surface distance in both directions, signed section error, contact and landmark displacement. Inspect without subdivision, with it and through the motion. Exercise half closure as well as the extremes. Correct a fold that snaps to the wrong side before transferring detail.
4. Rebind and compare all weights, corrections, UV boundaries, tangent orientation and face sets. In the material stage, cage-bake from the correct source only, inspect tangent seams with a moving light and rebuild any missing silhouettes in geometry.
5. Reimport the actual exported triangles. Check split vertices, texture seams, bind pose and animation in the consumer. Keep the failed transfer and the recovery procedure alongside the accepted result.

For eyelids, lips, membranes and paired surfaces apply the [directed patch test](../../references/hybrid-construction.md#directed-patch-test). Compare the rest and half-closed shape after actual subdivision and transfer. Reject a remesh whose flow cuts across a moving fold. Density and an all-quad count cannot demonstrate suitable deformation.
