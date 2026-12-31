---
name: 3d-component-modeling
description: Author individual reusable parts with explicit interfaces, attachment surfaces, geometry ownership and isolated and assembled tests.
---

# Component modelling

Keep the [production order](../../references/production.md) and a single project ledger. Apply the [construction decision](../../references/hybrid-construction.md) only within the current stage. Return the source, tested state, evidence, remaining risks and next correction to the coordinator.

Use one persistent part ID per independent unit. Record its parent, material family, origin, handedness, local axes, scale, boundaries, intended contacts, operating clearance, visibility, dependencies and the owner of each mating dimension. Keep deforming regions on a common continuous mesh where separation would tear skin.

1. Locate the part on a calibrated whole-object envelope. Derive hidden geometry from function and label the inference. Define a compact fixture exposing the socket, surrounding skin or neighbouring panels.
2. Work on a single representative part with its host. Capture isolated, socket exposed and assembled views from matched angles. Include obscured rear surfaces. Verify the mounted version before mirroring, instancing or authoring other sizes.
3. Test at least a neutral and a stressed state for soft fits. Test withdrawal, seating, rotation and clearance for rigid fits. Classify contact, interpenetration and slack separately. Compare the actual wearer for each fit.
4. Confirm the template can be edited and rebuilt without losing IDs, pivots or attachment frames. Invalidate all affected assemblies when an interface changes.
5. Hand off the editable construction, interface record, exceptions, fit evidence and links to the [assembly index](../../references/assembly-index.md). Recheck isolated and mounted scale in the destination tool.
