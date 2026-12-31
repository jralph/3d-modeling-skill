# Fitting an existing human base in Blender

For new or rebuilt humanoids check [base selection and rights](humanoid-bases.md) first. Use a fresh copy of each suitable authorised neutral source. Verify a hidden source against the original, including its basis, keys, modifiers and transforms. A hidden object may already be fitted. The same [eye check](head-study.md#measured-eye-integrity) applies to direct construction. Preserve the four stages, the same evidence ledger and the latest accepted control.

## Assign each source one job

| Candidate | Test | Failure to watch for |
| --- | --- | --- |
| Integrated realistic body | Scale, head carriage, uncovered neck and shoulder sections, joint centres, garment clearance | Inheriting the default face or transferring body deformation into the eyes |
| Dedicated sculpting head | Fit the individual on its native cage and sculpt levels with the eyes, ears and neck present | Sculpted proportions that fail to meet the torso or survive a blink |
| Animation head | Test eyelid closure, lip seal, mouth interior and expression loops with a comparable fit | Assuming a convenient loop layout gives a better likeness |
| Planar study | Identify changes of direction on the brow, cheek and jaw | Copying another identity or treating its polygon boundaries as the target style |
| Rigged generator | Benchmark movement, restoration and export on a separate character | Counting bones or transferring a successful test to a different mesh |

For [Blender Studio Human Base Meshes](https://www.blender.org/download/demo-files/), inspect the version's included notes. In the 1.4.1 bundle, append the relevant **collection** from a working copy using File → Append → Collection. Examples include Body Female - Realistic, Head (Sculpting) - Realistic and Head (Animation) - Realistic. Preserve parents, sclerae, irises, face sets, UVs, Multires and source coordinates. Individual object origins can be shared. Transform the hierarchy once. Inspect actual bounds and locate eye centres from geometry. Do not assume the object pivot is an anatomical pivot.

Keep source and authoring copies separate. Inspect the native cage, evaluated surface, flat shading and a reversible smooth-shading diagnostic at identical resolution. With an existing Multires stack, toggle Set Shade Smooth after evaluation. Compare positions with the toggle on and off. If a square grid vanishes without vertex motion, investigate normals before changing form. If a silhouette is wrong in both views, fix geometry. Keep style planes editable and supported by many polygons.

## Before editing

1. Write a short fitting plan with subject, authoring mesh, registration, corrections in physical units, protected regions, tolerances, holdout angles and a rejection condition. Give each modeller a region. Keep one assembly owner. Send only clean pairs to a [fresh critic](review.md#first-visual-verdict).
2. Register once using a similarity transform. Freeze units, handedness, eye line, neutral pose and cameras. Separate camera error, conflicting artwork and actual anatomy. Record reference planes and silhouette at front, both sides at 35°, 54° and 72°, profiles and back. Reserve at least one view outside the fit.
3. Capture a rigid baseline for each approved eye design, including its iris and rigid attachments. Keep lids, lashes and deforming tissue out of this set. For intentional changes of eye design, reopen the design decision and recapture the baseline before fitting. Never reset the baseline to the failed fit.

## Transfer and refine

- For compatible topology, transfer corresponding offsets on a new shape key. Across unlike meshes, use registered broad displacement from the same source and fitted pair. Average nearby offsets with a finite radius, restrict support by anatomical region and normal direction, then taper at boundaries. Refuse weak matches and cross-surface jumps. Preserve sockets, lid edges, lip seam, mouth interior and ear folds for local reconstruction. Keep rigid accessories out of the warp. A fresh-build instruction excludes prior fitted deltas.
- Inspect the evaluated mesh at intermediate weights and endpoints. Reduce the step or rebuild local support for flipped faces, pinching, collisions or displaced anchors. Save the native cage. Add detail at the feature's working scale. Keep shape-key dependencies and recovery steps explicit.
- Seat each eye by translation and rotation. Fit the rims around it. Compare centres, aperture, far-eye occlusion, lid contact, nostril height and lip corners at native detail and whole-head scales. Validate the smooth result and the intended style separately. Match the character's planes from the reference, using the planar source only to understand anatomy.
- Compare cross-sections through the jaw, upper and lower neck and clavicles against the body in the same frame. Check the actual [interface and movement](construction.md) uncovered. A guide ring or aligned silhouette alone cannot verify a seam. Reopen the file, restore neutral, repeat and log residuals.

## Rig benchmark

When useful, create an independent subject with [MPFB](https://static.makehumancommunity.org/mpfb.html) in an isolated Blender profile. Record versions, macro settings, assets, rest pose and units. Use the same saved neutral subject per comparison. Add the chosen rig **with weights** and attach actual eyes. Inspect the available controls by name. Probe head nod, each gaze separately, jaw and blink where supported. A 12° movement is a useful small test. Verify the intended part moves, the opposite eye and distant body stay stable where appropriate and neutral restores. Record peak motion, rigid residuals and missing controls. Never assume a preset supplies a blink or independent gaze.

Repeat the needed tests on the fitted character and after export. A test on a generator establishes only that configuration's behaviour. Keep an absent control marked untested. Never use a successful benchmark to approve an unrigged character.

## Equipment and iteration

Use the authoritative reference body, measurements or an existing approved mannequin to constrain reference scale, pose, garment openings, sockets and negative space. Keep those guides outside empty-item images. Where the body is still inferred, record uncertainty. Resolve conflicting evidence before freezing a connected library. During grey, fit to the accepted base and measure intersections and clearance in neutral, A and T poses and relevant movements. Revalidate dependent variants when the body or a socket changes. Preserve separate unworn fit sheets and a later equipped assembly verdict.

Record the blind verdict before reviewing the diagnostics. Compare the same views to the previous best revision, including protected features and held-out angles. Keep improvements that survive both checks. After two ineffective edits change the construction method. Report partial tests as partial. Keep the project grey until the complete review passes.
