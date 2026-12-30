---
name: 3d-inverse-rendering
description: Fit bounded camera and shape parameters. Use for camera alignment, differentiable silhouette studies or constrained geometry experiments.
---

# Inverse rendering

Follow the [production contract](../../references/production.md) and [composition and revision protocol](../../references/composition.md). Stay within the active stage. A scoped experiment provides evidence only.

1. Freeze the original, camera convention, intended anchors, parameter ranges, fit observations and independent checks. Keep geometry and material unchanged for the camera solve. Preserve neutral and styled renders.
2. Run compare for an image-space orthographic translation and scale proposal. Inspect fit and withheld errors, overlays and limits. Reject implausible or bound-limited solutions and deteriorating withheld views. Preserve the original framing until the proposal survives a real recapture.
3. For geometry optimisation use an actual renderer or a measured projection model on an editable duplicate. Expose a few interpretable parameters at a time. Penalise silhouette, landmark and section residuals with robust losses. Constrain symmetry where appropriate and keep attachments, feature loops and accepted neighbours protected.
4. Capture the candidate with identical lighting and camera, including views excluded from fitting. Inspect both metrics and appearance. A reduction in average distance cannot justify identity drift. Check anatomy and normals after any change.
5. Restore the prior revision on regressions. Save parameters, bounds and solver evidence. Require an external differentiable renderer for full image-to-geometry optimisation. The bundled camera solver does not train meshes or infer hidden structure.

Return the observations, limitations, decision and evidence paths to the shared ledger.

For local grey corrections use 3d-constrained-optimisation and the [fitting and head review protocol](../../references/shape-fitting.md). Route hair to 3d-hair-modeling. Compare bare, isolated hair and fitted captures before attributing a facial mismatch. Preserve deliberately bald designs.
