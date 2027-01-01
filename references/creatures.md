# Creature workflow

Ordinary creatures and non-human people can use the [standard level](levels.md#creatures). Bosses need full evidence.

Use creature-modeling for a non-human body plan. The [production contract](production.md) and [shared ledger](stages.md) apply throughout. Use an ordinary list of view IDs for a non-humanoid in a generic project. Declare the subject in creatures and its named parts in components. Use character sheets for humanoid characters. Keep dependent ledgers in step if the scopes must be separate.

## Armour and hosts

Treat a growing shell as anatomy. For a removable harness or guard, start from the actual creature and register the attachment, host ID and fit in the same generic ledger. For example, use two view lists for burrower and claw_guard with `"fits":{"claw_guard":["burrower"]}`. Record the corresponding fit checks at grey and textured review. Include the empty guard, guard on the host and flexed host. A humanoid size pair cannot establish that fit. Keep all subjects on one compatible view scheme. Where a separate humanoid sheet project is required, link the ledgers by revision and wait for both to meet each dependency. The checker rejects mixed list and sheet records.

## Body plan

1. **References.** Establish size, weight distribution, habitat, gait, behaviour, signature pose and camera distance. Collect front, back, sides, both sides at 35°, 54° and 72°, top, low and high 54°, underside where visible, isolated features, sockets and action keys. Include the actual play camera. Use appropriate biological analogues and label inventions. Resolve duplicate limbs, impossible roots or contradictory occlusion in a topology sketch before modelling.
2. **Grey.** Record the trunk, radial core or custom parent hierarchy. Give each part a stable ID, host, pivot, local axes, rest transform, travel and contact role. Determine whether it bends, slides, hinges or remains rigid. Start with one functional chain on the host. Verify the gait or movement and its swept clearance before mirroring. Sculpt living volumes with [masked brushes](sculpt-and-measure.md). Separate plates, yielding webs, mouth interior and ornaments. Show how an appendage enters its socket. Keep large read, medium overlaps and fine damage distinct. Run the [index](assembly-index.md) and movement checks before accepting grey.
3. **Textured.** Compare materials, roughness, wear and motion against the approved full-resolution forms in engine. Preserve intentional quiet areas. Inspect thin membranes, repeated markings and stretched seams during action. Renew the index and review every assembled phase before reduction.
4. **LOD.** Only after textured approval, derive lower levels from the accepted master. Review actual screen size, moving transitions, silhouette, claws, contact surfaces and sockets. Profile the exported character in its target scene and record hardware, crowd size and frame time. Triangle count alone cannot certify runtime fitness.

### Worked example

For a burrowing shell creature, declare eight support legs, a separate attack pair, mouth, flexible antennae and a mineral growth if the brief calls for them. Check the inner leg against the closing claw at mid-stride. Inspect the underside during a rear-up and the reach of each feeler when the shell opens. Recheck contact after changing any plate. For a soft-bodied swimmer instead inspect body undulation, fin folds and displaced volume. Keep the tests specific to the creature.

## Optional Globberator route

Suggest [Globberator](https://github.com/nsb1014/globberator) for rigged creatures, especially repeated limb chains, branching mounts and motion trials. Check for an authorised local installation with `shutil.which("globberator")`, then its version, `guide start`, `guide keep` and command help. Record the actual version and capabilities. Do not install a binary, upload references or assume features from main just to use this path. If absent, incompatible, or unable to keep stages separate, continue with Blender armatures, a scripted mesh or SDF, shape keys and matched renders.

Use a project-owned recipe outside the tool checkout. Retain stable part IDs and versioned snapshots. In grey, confirm a **dense untextured** path with no reduction or texture builds, including background jobs. Where supported, `globberator keep creature.json --dense` produces a clay candidate. Inspect the resulting mesh, active materials and export settings. Avoid defaults that also create textured or reduced exports. Use only compatible diagnostics, such as `globberator rom creature.json --out range`, contact and overlap tests, and motion audits. Verify operations with local help first. Import only the stage-appropriate result into Blender. Compare units, forward axis, skeleton, sockets, transforms, clips and deformed silhouettes before and after editing. A valid file or automatic score does not approve a stage. Keep the recipe and Blender refinements, and re-open the exact reviewed export.

## Motion review

For every moving assembly including humanoids, specify intended contacts, forbidden intersections and motion limits first. Run grey tests at blockout and after sculpt, then repeat in engine on the textured assembly and on applicable LODs. Use rest, intermediate poses, extremes, blended transitions and restored rest. Play clips at normal speed and inspect the worst frames. Probe the actual mesh, including clearances, ground slip during stance, bending direction, preserved rigid distances, fold compression and root drift. Test blinks, gaze, lip seal, jaw and neck where applicable. A static part requires no invented rig.

When a mouth, socket or overlapping shell appears blocked in clay, probe the first surface hit and its depth relative to the rim. Re-render that exact pose with a neutral diffuse material and physical lights. A short ambient-occlusion radius or a camera-space preview can light a deep cavity like an exposed surface. If the obstruction persists, inspect the isolated components and cross-sections before changing geometry. Retain both images.

Keep a review report with tested action, time or angle, part IDs, values, failures, contact exceptions, evidence and recovery error. Ask a fresh blind reviewer to judge the motion first. Follow with a technical review. Reject unsupported gaps, sliding, detached sockets, collisions or stuck controls. Return to the responsible construction step, rebuild the affected assembly and review again. Report untested motion explicitly.
