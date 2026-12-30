---
name: 3d-volumetric-review
description: Review signed distances, normals and local curvature. Use for 3D deviation heatmaps, reference confidence and geometric fidelity.
---

# Volumetric review

Follow the [production contract](../../references/production.md) and [reconstruction protocol](../../references/reconstruction.md). Work within the current stage. For a scoped conversion or analysis return only the requested outputs and review findings.

1. Register the evaluated triangulated master to the target using its recorded axes and scale. Check neutral pose, contacts and independently selected landmarks. Log systematic shifts before local edits.
2. Inspect support coverage first. Use the review command on the exact exported master. Open the coloured PLYs with vertex colours and compare front, both sides at 35°, 54° and 72°, profiles, back and sections through flagged regions. Inspect world-space values in the sample archive.
3. Separate displacement, normal angle and curvature. Check whether a spike follows tessellation, a crease, a component boundary or an actual form change. Examine the styled grey captures and facet distribution alongside the maps. Protect intentional planes.
4. Candidate points within a visual hull can be valid concavities. Outside points require checking camera, mask, pose and source consistency. A grey or absent measurement is unknown. Check for missing components in the reverse direction using silhouette and boundary overlays.
5. Record location, magnitude, units, support, counter-evidence, decision and retest. Reopen the earliest responsible step. Repeat on the same grid. Never approve from a percentile or let proxy agreement overrule an unresolved reference mismatch.

Keep failures and their evidence. After two ineffective repairs change the method or report the unresolved limitation. Return decisions to the shared ledger.

## Composition and revision checks

Read [composition and revision review](../../references/composition.md) and the project history first. Establish canonical views and intended relationships, document harmless variation and flag changes to protected features. Test dependent regions before accepting a revision. Keep failed trials in the journal.
