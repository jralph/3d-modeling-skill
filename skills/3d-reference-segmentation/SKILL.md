---
name: 3d-reference-segmentation
description: Isolate registered components without losing silhouette or depth cues. Use when a reference mixes subjects, an outfit, overlapping equipment or background. Prepare masks for optional reconstruction.
---

# Reference segmentation

Follow the [production contract](../../references/production.md) and [optional reference comparison](../../references/reference-comparison.md). Preserve the originals and the project's existing review decisions.

1. Preserve every original. Name the character, component, fit, pose, occlusion and intended opening. Give the base body and removed garment separate masks. Pair left and right labels with anatomical anchors.
2. Use supplied masks, an alpha channel, manual boundaries or a verified colour rule. If SAM or another local segmenter is already available, offer it as an optional first pass. Inspect results around fingers, lashes, inner ears, hair gaps, straps and holes. A missing tool never blocks the normal route.
3. Keep the native image dimensions and orientation. Record any intentionally excluded rows, filled regions or temporary caps. Do not infer the hidden interior of clothing. Retain real openings on the master.
4. Check the masks without the coloured background and against the source. Request a fresh blind visual check where possible. Correct leakage or clipping before registration. Save unresolved regions for 2D review.

Record the decision and any exclusions with the subject. If two revisions fail to improve the result, change approach. Keep optional local work outside required stage approvals.
