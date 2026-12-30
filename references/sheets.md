# Character and equipment sheets

## Plan thirteen sheets across three editions

Run these examples from the tool root with project output paths. Python 3.9+ produces the plan. Assembly also requires Pillow.

```sh
python3 scripts/sheet.py /project/scout/base reference "Scout · Base"
# Populate the PNGs listed in reference/plan.json before building.
python3 scripts/sheet.py /project/scout/base reference "Scout · Base" --build
```

Use reference for ImageGen, grey, red, blue, green, matcap, normals, ao, wireframe, depth, ids and smooth for the eleven raw mesh sheets and engine for the finished textured asset. Repeat the plan and build steps in that order, keeping the same subject directory, title and detail labels. Link all thirteen sheets, including all eleven passes within the geometry edition. Use --link PATH repeatedly on builds to connect related index.html files. Paths are relative to the working directory or absolute. Keep the directory tree together. Rebuild after changes and check every link. Use a fresh directory for a new revision.

Each sheet has 33 independent images. Keep framing, pose and order fixed. Follow the contrast rules for backgrounds. Match studio lighting across reference, grey and textured sheets. Apply the prescribed key changes only in red, blue and green. Move the camera around a stationary subject. Yaw starts in front, negative towards the subject's anatomical left, positive towards its right. Elevation is measured from horizontal.

- Full subject, nine images. Front, left and right 54°, left and right profiles at 90°, back, directly overhead with forward towards the bottom of the frame, front looking down from +54° and front looking up from −54°.
- Four detail groups, six images each. Shins and feet including soles and knees, legs from hip to ankle, torso from collar to hips including arms and hands, head including hair and neck. For each use front, both 54° angles, both profiles and back. Allow overlap at joints. Check that foreground geometry does not obstruct the intended detail.

Match the example's single-row composition on a cool grey studio gradient where contrast permits with a bold upper-left title, soft contact shadows and short uppercase captions beneath each panel. Lead with large front and profile portraits, front, left 54° and back full figures, then a large frontal torso or loadout detail. Reuse the six corresponding images for this overview. Follow with the complete labelled groups. Keep one character and one state per sheet. Maintain common scale and baseline within each group. Use portrait frames with comfortable margins, neutral orthographic projection where possible and no HUD.

## Shared in-engine capture rules

Capture every panel anew from the same subject revision within each edition running in the target engine. Drive the camera from plan.json, adapting axes to the engine. Lock exposure, projection, group framing, pose, lighting within each pass and simulation time. Use the unreduced master for all rendered sheets. Remove floor occlusion for underside shots. Record engine and version, asset revision, scene, camera transforms, projection, framing, source and output per shot. Keep raw captures. Never substitute generated art, painted fixes or modelling viewport previews for engine evidence.

## Geometry edition

After modelling and before texturing or generating LODs, capture eleven complete 33-view sheets (363 captures) in the target engine for each base, equipped variant and standalone equipment fit. Apply every shared capture, layout, coverage, linking and review rule. For existing assets use a separate capture scene and preserve the original materials and LODs.

- Render the original full-resolution mesh at every distance. Disable automatic LOD selection, simplification, impostors and adaptive detail. If the engine requires an LOD slot, verify that the selected mesh matches the source. Record the mesh ID and triangle count and flag any unverified substitution.
- Override every visible surface, including eyes, hair, underwear and attachments, with the specified override for each colour pass and the appropriate debug output for each diagnostic. Preserve geometry and skinning. Preserve mesh normals except for the temporary smooth override. Keep real shadows for lit passes and omit lighting from data passes. Disable all texture sampling, vertex colours, decals, normal and displacement maps, baked shading and material effects. Never desaturate textured captures. Show texture-dependent cards as actual geometry and flag limitations.
- Compare each view with the reference. Check silhouettes, proportions, planes, seams, thickness, intersections and fit. Fix geometry at source, repeat the independent review loop and rebuild all eleven geometry sheets before finishing materials. Recheck both rendered editions after any subsequent geometry change.

## Delivery

Deliver linked sheets for all subjects, individual images, source, requested exports and the stage verdicts with evidence and unresolved limitations. Verify links and exact revisions. Label incomplete work partial. Never present a rejected stage as finished.
