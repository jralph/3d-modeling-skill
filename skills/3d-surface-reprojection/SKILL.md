---
name: 3d-surface-reprojection
description: Inspect occlusion, coverage and disagreement on a registered mesh. Use to reproject fixed reference views onto a candidate surface and compare against reserved camera angles.
---

# Surface reprojection

Follow the [production contract](../../references/production.md) and [optional reference comparison](../../references/reference-comparison.md). Preserve the originals and the project's existing review decisions.

1. Freeze a mesh and one registration. Verify a front projection and both sides before interpreting the test images. Separate the calibration of the input drawings from the placement of a generated proxy.
2. Use only fitting views to supply samples. Reject out-of-frame, masked and occluded points. Record the visibility tolerance. Check thin parts, cutouts and grazing surfaces separately. Never interpret unsupported pixels as a perfect match.
3. Compare support, shared silhouette and visible colour disagreement independently. For a region, check carefully for duplicated features, shadows, different camera angles and painted highlights. Keep errors outside coverage visible. Repeat under tighter and looser tolerances.
4. Inspect both sides and turns, first blind where possible and then against the design. No aggregate score accepts the surface. Use results as reference diagnostics. Only transfer actual materials after the entire grey assembly passes.

Record the decision and any exclusions with the subject. If two revisions fail to improve the result, change approach. Keep optional local work outside required stage approvals.
