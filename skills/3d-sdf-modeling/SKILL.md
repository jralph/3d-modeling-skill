---
name: 3d-sdf-modeling
description: Construct and validate signed distance fields. Use for distance volumes, shape constraints, clearance, collision and implicit geometry.
---

# Signed distance fields

Follow the [production contract](../../references/production.md) and [reconstruction protocol](../../references/reconstruction.md). Work within the current stage. For a scoped conversion or analysis return only the requested outputs and review findings.

1. Establish units, axis order, sample origin, padded bounds and the smallest required feature. Pick a spacing that samples that feature several times. Repeat at a finer spacing before claiming convergence.
2. During reference work intersect compatible fit silhouettes, compute signed grid distances and preserve unsupported cavities as unknown. Hair, straps and gaps between arms and torso often fuse. Inspect slices and contour crossings. A hull cannot establish hidden cheek hollows.
3. For a derived deliverable from an approved mesh use the closed mesh converter. Inspect self-intersections, nested shells, winding and boundaries first. Split overlapping clothing and bodies. Parity inside overlapping solids can cancel. Represent open cloth as an intentional shell with thickness or keep it as a mesh.
4. Verify negative inside, positive outside, units, padding and zero-surface residuals. Test known clearances against independent sections. Reject a clipped field, erased gap, unsupported sign or unresolved thin feature.
5. Keep the scalar field editable and separate from the styled surface. Only use confirmed regions for guidance. Send loss tests to 3d-representation-conversion and target comparisons to 3d-volumetric-review.

Keep failures and their evidence. After two ineffective repairs change the method or report the unresolved limitation. Return decisions to the shared ledger.
