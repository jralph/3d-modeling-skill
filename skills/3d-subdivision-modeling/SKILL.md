---
name: 3d-subdivision-modeling
description: Plan, build and test light control cages, Catmull-Clark surfaces and multiresolution sculpts. Use when a smooth preview changes a contour or contact.
---

# Subdivision modelling

Keep the [production order](../../references/production.md) and a single project ledger. Apply the [construction decision](../../references/hybrid-construction.md) only within the current stage. Return the source, tested state, evidence, remaining risks and next correction to the coordinator.

Begin with the minimum cage that describes the silhouette, openings, support loops and articulated boundaries. Check uneven edge spacing, poles and termination before adding loops. Keep dense guide meshes unchanged. Capture a smooth and an edge view of the cage.

1. Split rigid and deforming regions. For a face, steer nested rings around the eyelid and lip openings, then carry the flow into the cheek. On a wing, place flexible rows at the fold. On a fairing, design the continuous parent skin before cutting the moving panel.
2. Duplicate the source. Evaluate the control mesh, each subdivision level, then each sculpt pass at the same poses and scale. Record Catmull-Clark versus Simple, limit surface, boundary interpolation, crease weights and render versus viewport settings. Simple provides samples only.
3. Use a Multires base edit for broad changes when higher detail needs to follow. Use a sculpt level for changes at its own scale. When the sculpt is a separate mesh, prove transfer on a copy before depending on cage edits. Compare a zero edit and a reversible perturbation.
4. Inspect highlights under a moving light. Compare actual edges and smooth normals. Recheck the [visibility of folds](../../references/fold-visibility.md), thickness, clearance, silhouette and compression at rest and in motion. If a fold opens after subdivision, correct the cage or isolate the surface. Never smooth across the opposing lip or eyelid.
5. Retain the simplest successful authoring stack and the high-resolution master. Record rejected levels and the evidence that justified the choice. A light control cage carries no automatic runtime approval.
