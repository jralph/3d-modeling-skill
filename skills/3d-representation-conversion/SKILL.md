---
name: 3d-representation-conversion
description: Convert meshes, fields and Gaussian point data. Use for mesh and SDF exchange, splat point previews, export loss and reimport tests.
---

# Representation conversion

Follow the [production contract](../../references/production.md) and [reconstruction protocol](../../references/reconstruction.md). Work within the current stage. For a scoped conversion or analysis return only the requested outputs and review findings.

1. Declare the authoritative source, target consumer, units, transforms, expected attributes and tolerated losses. Keep the original and generate conversions in fresh directories. Preserve each revision and manifest.
2. Choose an explicit supported path. Extract field zero crossings to triangles, rasterise closed meshes to a field, or inspect splat centres as coloured points. For reference colours use the separate projected splat builder. A point cloud loses Gaussian extent and opacity. It cannot stand in for a surface.
3. Reimport outputs. Compare bounds, axis conventions, continuity, signed samples and surface error in both directions where feasible. Check silhouette and thin features against the source from matched cameras. Reject accidental mirroring, cavities closed by resolution, new shells or normals flipped at export.
4. Report dropped UVs, materials, skinning, animation, custom normals and appearance parameters. Remesh or rebuild topology for deformation separately. Do not call a dense extracted surface game-ready.
5. When alternate outputs are requested, deliver each with its own consumer check and limitations. Reference-derived proxies remain distinct from conversions of the approved master. Preserve the four stage order and delay runtime reduction until LOD.

Keep failures and their evidence. After two ineffective repairs change the method or report the unresolved limitation. Return decisions to the shared ledger.
