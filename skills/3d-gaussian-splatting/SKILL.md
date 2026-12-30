---
name: 3d-gaussian-splatting
description: Build and inspect Gaussian appearance proxies. Use for Gaussian splats, novel views, projection coverage or degree-zero PLY exports.
---

# Gaussian splatting

Follow the [production contract](../../references/production.md) and [reconstruction protocol](../../references/reconstruction.md). Work within the current stage. For a scoped conversion or analysis return only the requested outputs and review findings.

1. Obtain the camera manifest and masks from 3d-reference-reconstruction. Separate capture consistency from aesthetic similarity. Determine whether the goal is appearance, geometry evidence or a deliverable.
2. Use the CPU builder for a reproducible projected baseline. It samples occlusion-tested fit colours on the extracted hull, bins centres spatially and assigns isotropic extent. Keep unknown samples neutral. Do not infer clean texture, rigging or accurate surface geometry from plausible renders.
3. If a trained backend is requested, establish available hardware, licensing, camera conventions and the exact backend. Use a surface-oriented approach for geometric experiments, or a radiance approach for appearance. Store configuration, checkpoints, fit-only inputs and test renders. The packaged implementation has no neural optimiser.
4. Check opacity, coordinate handedness, SH basis, log scales and quaternion order after loading. Orbit slowly. Look for floating points, halos, artificial openings and view-dependent identity changes. Compare withheld masks and shared foreground colours separately.
5. Correct calibration or visibility weighting before adding density. Maintain a separate test set when tuning. Repeat the same views and reject if only training visibility improves. For delivery open the PLY in the intended renderer and disclose unsupported attributes.

Keep failures and their evidence. After two ineffective repairs change the method or report the unresolved limitation. Return decisions to the shared ledger.
