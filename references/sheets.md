# Character and equipment sheets

These are the full sheets for main characters, base bodies, bosses and hero equipment. Other assets use [a scaled sheet](levels.md).

## Plan thirteen sheets across three editions

Run these examples from the tool root with project output paths. Python 3.9+ produces the plan. Assembly also requires Pillow.

```sh
python3 scripts/sheet.py /project/scout/base reference "Scout · Base" --state base
# Populate the PNGs listed in reference/plan.json before building.
python3 scripts/sheet.py /project/scout/base reference "Scout · Base" --state base --build
```

Use the selected targets from [spatial review](reconciliation.md). Use reference for ImageGen, grey, red, blue, green, matcap, normals, ao, wireframe, depth, ids and smooth for the eleven raw mesh sheets and engine for the finished textured asset. Repeat the plan and build steps in that order, keeping the same subject directory, title and detail labels. Link all thirteen sheets, including all eleven passes within the geometry edition. Use --link PATH repeatedly on builds to connect related index.html files. Paths are relative to the working directory or absolute. Keep the directory tree together. Rebuild after changes and check every link. Use a fresh directory for a new revision.

Each character state has 55 independent images. Each standalone equipment fit has the 53 common images below. Keep the turnaround pose and framing fixed within their own groups. Follow the contrast rules for backgrounds. Match studio lighting across reference, grey and textured sheets. Apply the prescribed key changes only in red, blue and green. Move the camera around a stationary subject. Yaw starts in front, negative towards the subject's anatomical left, positive towards its right. Elevation is measured from horizontal.

- Full subject, thirteen images. Front, left and right at 35°, 54° and 72°, left and right profiles at 90°, back, directly overhead with forward towards the bottom of the frame, front looking down from +54° and front looking up from −54°.
- Four detail groups, ten images each. Shins and feet including soles and knees, legs from hip to ankle, torso from collar to hips including arms and hands, head including hair and neck. For each use front, both sides at 35°, 54° and 72°, both profiles and back. Allow overlap at joints. Check that foreground geometry does not obstruct the intended detail.

Match the example's single-row composition on a cool grey studio gradient where contrast permits with a bold upper-left title, soft contact shadows and short uppercase captions beneath each panel. Lead with large front and profile portraits, front, left 54° and back full figures, then a large frontal torso or loadout detail. Reuse the six corresponding images for this overview. Follow with the complete labelled groups. Keep one character and one state per sheet. Maintain common scale and baseline within each group. Use portrait frames with comfortable margins, neutral orthographic projection where possible and no HUD.

## Paired poses

Add two **new** front orthographic full-body panels to each character state, in addition to all 53 common shots. Group by character. The paired page shows four images for each outfit.

| Pose | Unclothed base | Clothed character |
| --- | --- | --- |
| A-pose | Base in opaque modesty underwear, arms angled down | Same rig, pose and framing in the complete outfit |
| T-pose | Same base, arms horizontal | Same pose with all wearable layers fitted |

Use --state base and --state equipped respectively on every plan and build. Use --state equipment for standalone empty items. Run this from the tool root after the paired files are present.

```sh
python3 scripts/sheet.py /project/scout/equipped reference "Scout · Clothed" --state equipped
python3 scripts/poses.py /project/scout equipped reference
```

The second command uses pose_pairs from scope.json, mapping each equipped subject to its own base. Link the resulting poses.html page from both indexes with --link. Repeat for every geometry pass and engine. A character with several outfits keeps a single base and a pair for each outfit. Never insert a wearer into a standalone equipment sheet.

Use full-a-pose.png and full-t-pose.png. The default A stance has straight arms 54° below horizontal. T uses level arms. Keep palms consistently oriented, fingers separated, feet planted, spine neutral, head forward and shoulders relaxed. Capture both from one camera at a common scale. Allow square or landscape framing for the widest fingertip span. Show the entire body from hair to soles, include fingertips and preserve clearance around the silhouette. Leave handheld props on sockets or aside when necessary for open hands. Document that choice. An ordinary turnaround front cannot double as either panel.

Generate each pose independently at native 4K for the reference library. At grey capture both poses in all eleven in-engine passes. At textured capture both again in engine before reduction. Preserve bind transforms and rest pose. Reuse the same rig and pose actions. Inspect the neck join uncovered, shoulder lift, clavicles, armpits, elbows, sleeve openings, collar pressure, clipping and deformation through the sweep. Compare clothing against the base before signing off. Include both poses in any subsequent LOD deformation tests.

For reference, grey and textured rows add pose_review with state (base or equipped), revision, body_id, framing, report, verdict, blockers and poses keyed by full-a-pose and full-t-pose. Supply coverage, shoulders, neck and fit observations for each. Use the same body_id and framing IDs across the pair and editions. Capture real camera data in the report. Review pose and framing visually even when IDs agree.

## Shared in-engine capture rules

Capture every panel anew from the same subject revision within each edition running in the target engine. Drive the camera from plan.json, adapting axes to the engine. Lock exposure, projection, group framing, pose, lighting within each pass and simulation time. Use the unreduced master for all rendered sheets. Remove floor occlusion for underside shots. Record engine and version, asset revision, scene, camera transforms, projection, framing, source and output per shot. Keep raw captures. Never substitute generated art, painted fixes or modelling viewport previews for engine evidence.

## Geometry edition

After modelling and before texturing or generating LODs, capture eleven complete sheets in the target engine. Each character state requires 385 captures. A standalone equipment fit requires 363. Apply every shared capture, layout, coverage, linking and review rule. For existing assets use a separate capture scene and preserve the original materials and LODs.

- Render the original full-resolution mesh at every distance. Disable automatic LOD selection, simplification, impostors and adaptive detail. If the engine requires an LOD slot, verify that the selected mesh matches the source. Record the mesh ID and triangle count and flag any unverified substitution.
- Override every visible surface, including eyes, hair, underwear and attachments, with the specified override for each colour pass and the appropriate debug output for each diagnostic. Preserve geometry and skinning. Preserve mesh normals except for the temporary smooth override. Keep real shadows for lit passes and omit lighting from data passes. Disable all texture sampling, vertex colours, decals, normal and displacement maps, baked shading and material effects. Never desaturate textured captures. Show texture-dependent cards as actual geometry and flag limitations.
- Compare each view with the reference. Check silhouettes, proportions, planes, seams, thickness, intersections and fit. Fix geometry at source, repeat the independent review loop and rebuild all eleven geometry sheets before finishing materials. Recheck both rendered editions after any subsequent geometry change.

## Delivery

Deliver linked sheets for all subjects, individual images, source, requested exports and the stage verdicts with evidence and unresolved limitations. Verify links and exact revisions. Label incomplete work partial. Never present a rejected stage as finished.
