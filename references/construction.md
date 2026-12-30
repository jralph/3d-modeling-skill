# Construction and evidence

Use these controls inside the [four stages](production.md). They refine the existing checks. A study has its own limited subject, assumptions, reference list and verdict. A failed or incomplete trial can supply findings only. Never use it as a character-stage pass.

## Reference acquisition

Keep originals at native size, including older approved illustrations. Use a dedicated generation for each new panel. A crop can help the generator and reviewer locate a feature. It is never the deliverable. Hold the parent portrait authoritative for placement, expression, width and proportions. Review the new generation against it before using any invented detail. Preserve the source, prompt, generation ID when available and camera intent. Reject mirrored sides or an inconsistent opening, attachment or silhouette. For hidden features use the most comparable approved bare angle.

Aim for a native 4K long edge throughout. Require at least 4,096 px per full character view and 2,048 px per other panel, including equipment, bare, hair and standalone features. Keep natural aspect and enough surrounding anatomy for registration. Frame the feature to fill about 80 to 90 percent along its limiting dimension. Record its actual bounds. An oversized border, interpolation or a large collage cannot supply missing detail. Inspect the real pixel count after generation. If unavailable, record the missed target and retain the source as provisional. A separate diagnostic run can investigate an issue without certifying production.

Generate front, both 35°, 54° and 72° turns and profiles where visible for eyes, lips and nose. Include the frontal eye pair and each orbit. Include separate left and right ears in profile and the corresponding 35°, 54° and 72° views plus visible attachment evidence from behind. Do not infer the other side by reflection. Include a bare head, hair alone and fitted identity at each required angle. Use the [portrait checks](portrait.md). Before construction collect an outline, landmarks, plane map, straight-line baseline, expected contacts and uncertainty for each new source. Inspect relative heatmaps early and at every review. Never convert a painted boundary to a crease without shape evidence.

## Physical support and framing

Budget geometry by the smallest feature that must survive. These are initial **median editable edge lengths** in mm for human scale, subject to camera and curvature. Record a justified alternative for stylisation or non-human scale. Sample across the fold as well as along its length. Check the worst visible gaps directly.

| Region | Starting range | Verify |
| --- | --- | --- |
| Body | 2 to 4 | Shoulder, joint, contour in bend |
| Head | 0.5 to 1 | Planes, jaw, orbit and bridge |
| Ear | 0.25 to 0.5 | Rolled rim, concha, root and lobule |
| Lips and eyelids | 0.1 to 0.25 | Inner return, corners and thickness |
| Trim and hardware | Relative to the thinnest edge | Several support rows across each bevel or turn |

For each visible feature and angle render a fresh orthographic 1×, 2×, 4× and 8× series at fixed output dimensions. Set the initial world span to show the whole feature, divide by zoom and centre on the defect. Record the focal landmark. Confirm the same revision at every scale. Preserve contextual renders at original framing. Recheck sections, obliques and the whole face after a local adjustment.

## Blender operation selection

| Objective | Operation | Verify |
| --- | --- | --- |
| Primary form | Lattice or cage for proportion, Multires for progressive sculpting | Check level zero, control levels and the highest sculpt level separately |
| Free shape search | Local Dyntopo while topology is disposable, voxel remesh for joining primary masses | Preserve a separate copy. Stop before margins, skinning, UVs or locked loops |
| Protected editing | Face Sets, vertex groups, sculpt masks and corrective shape keys | Save neutral and individual increments. Check combinations and limit spill |
| Filter pass | Relax, surface smooth, crease, sharpen, scrape, flatten or inflate | Save before, mask, intended effect, radius, strength, after and rollback decision |
| Repeated details | Curves or Geometry Nodes for locks, braid strands, piping, leaf plates and strap guides | Check roots, taper, orientation, realised geometry and variation |
| Clothing | Shrinkwrap to the body, Solidify outwards, then a limited Bevel | Check thickness at corners and with movement. Retain deliberate stand-off |
| Boundary and planes | Shared master surface, selective sharp edges, weighted normals or Data Transfer | Inspect geometric and actual shading normals in isolation and across seams |

Choose an appropriate subset. The evidence is the shape change and control retained. Use planned planes supported across multiple polygons for the [faceted look](specialists.md). Keep smooth transitions where the reference has them. Never count Simple subdivision as sculpt detail. A style experiment stays on a separate copy. No LOD or texture work during grey.

## Reusable construction

Use scripts/blender_parts.py from Blender Python. Pass an ordered H by W by 3 array to patch. Set wrap for a ring without a repeated endpoint. Check winding. Supply matching arrays to correction and a Boolean region to masked_relax. Use path for editable spline guides and garment for an outward offset shell. Keep dimensions, controls, clamps, guide curves and test poses alongside each asset.

* Build eyes from orbital sections, independent globes and wrapped upper and lower margins. Include the medial corner. Check contact on both sides through the blink.
* Use opposed lip loops with a recessed meeting edge, cupid's bow, return and corner falloff. Keep thickness beyond the front silhouette. Test parting.
* Connect the helix, fork, concha, tragus and lobe to the head through a continuous root. Inspect the back, profile and oblique before adding hair.
* Generate hands and feet from joint chains and cross-sections. Check opposing fingers, heel load, flexion and equipment clearance.
* Sweep hair from root guides and test the envelope over the bare head. Build straps from centre paths, buckles from bevelled sections and hems from turned edges. Check attachment depth.
* Study a collar separately around the real neck. Mark the centre opening, side rise, back height, thickness and overlaps. Fit the pattern to the shoulders and check under-jaw clearance. Keep collar and neck dimensions independent.

## Head and body interface

Default to separate interchangeable head and body assets for a complete game character. Use a single, continuous design surface and bind skeleton. The head owns the upper neck. The body owns the lower neck, trapezius and shoulders. Choose a low-strain boundary using pose tests. One shared interface version defines a coordinate basis, rest transforms, stable start vertex, winding, positions, count, bone names and skin weights. Copy from the same master loop. Preserve adjacent guard rings and interpolate density outside them. Never draw two nearly matching borders.

Record head height relative to shoulder width, jaw to shoulder, ear root to clavicle, chin to collar and neck width relative to jaw. Inspect shoulder angle, trapezius volume and negative space under the chin. Calibrate in front, profile and both sides at 35°, 54° and 72°. Keep protected curves under the same skeleton through resizing. Test with hair and collar removed first.

Transfer split normals from the joined, evaluated surface. At textured review test tangent basis and signs, material parameters, skin colour, roughness and texel density. Use a common seam UV strip, even with separate head and body tiles. Compare UVs in shared strip coordinates after documented tile offsets. Check both sides in directional light. Export and reimport with the same bind transforms. Verify each permitted body and head combination and test mixed LODs when runtime levels switch independently. Lock boundary vertices or synchronise incompatible levels. Never hide a failed join with equipment.

## Executable evidence

Use the project root for relative evidence paths. Run these from the suite directory.

```sh
blender -b master.blend --python-exit-code 1 -P scripts/blender_detail.py -- revision-7 audit.json
blender -b master.blend --python-exit-code 1 -P scripts/blender_detail.py -- revision-7 lid.json LidSupport
blender -b master.blend --python-exit-code 1 -P scripts/blender_passes.py -- diagnostics 2048
blender -b --factory-startup --python-exit-code 1 -P scripts/neck_fixture.py -- synthetic
python3 scripts/neck.py project/neck.json
```

Use fresh output directories. Run the pass renderer in a disposable process with a framed orthographic camera. It saves a 32-bit multilayer EXR with Z and Normal, plus display previews. The two camera-space normal AOVs use 0.5 + 0.5 times (x, y, -z) before the display transform. Pointiness is a curvature proxy. Choose a contrasting background for final inspection. Shaded uses existing normals. Capture the unmodified styled render and a separate smooth override without custom normals. The synthetic seam fixture needs the Blender glTF extension. It exports a rigged pair of test bands, reimports them, measures six poses and injects one displaced point. This exercises the tool, separate from the actual project evidence.

Define metric scale first. The optional vertex group limits samples to weights of at least 0.5. Review source and evaluated p10, median, p90, collapsed edges, shape keys, active modifiers and two-way sampled point-to-surface distances. Distances are against the full opposite surface. They diagnose change and do not measure likeness. The audit inspects the active dependency graph. Independently check render settings, especially differing subdivision levels, and compare the actual export.

At grey attach construction for sheets and facial subjects. Set construction_audit true in the scope to require it elsewhere. Include revision, verdict, blockers, paths macro, meso, micro, filter_log, modifiers, sections, export, audit, findings keyed by audited object name and diagnostics keyed by flat, smooth, styled, geometric_normals, shading_normals, curvature, ao, depth, silhouette, wireframe, light_left, light_right and linear_exr. Use float multilayer EXR for linear normals and depth, plus PNG previews. Compare fixed geometry under moving light. Inspect [required surface checks](stages.md) and the raw evidence. Colour, smoothing, normal tricks and exposure cannot rescue a missing shape.

### Ledger update

* Reference rows for sheets and portrait subjects contain generations by view, with origin set to generated, prompt, generator, registration, finding, sha256, native_px as [width,height] and resampled false. For each additional bare and hair image put the same record in head_library.views by view under generations.bare or generations.hair. An already bald original can serve as its own bare panel.
* Each eye or portrait feature entry includes anchor (SHA-256 of its parent image), revision, verdict, blockers and finding. At reference add image plus the fields of a generation above. At grey use the matching parent render as anchor, origin camera and shots with string keys 1, 2, 4 and 8. Each shot contains image, sha256, native_px, resampled false, focus, revision and span_mm. Keep the independent full-frame isolated eye assembly and sections.
* For full characters put neck in the plan keyed by subject. Include head and body component names, interface version and lods listing every allowed level pair. Reference rows include anatomical_targets. Later rows contain neck as a path to the seam report, which includes revision, stage, interface, verdict, blockers and evidence paths uncovered, fitted, landmarks and guard_loops.
* In that report levels contains master before LOD, then the configured pair names at LOD. Each level contains source and reimport, each mapping bind, left, right, flexion, extension and compression to head and body records. For each part export ordered ids, bones, xyz_mm in common world coordinates, unit normals and weights ordered by bones. Add tangents with handedness and uv from textured onwards. Reorder by stable IDs after import. Each numeric array has one row per boundary vertex. Inspect any discrepancy over 0.01 mm or 0.0001 for attributes. Test actual animation between sampled poses separately.

The gate verifies dimensions, evidence associations, recorded measurements and required reviews. It cannot detect fabricated provenance from pixels alone, judge identity or prove that a movement was performed. Inspect the original captures, neutral assembly and runtime transitions. A failed check returns to the relevant stage. Preserve the failed attempt and change approach after two attempts without meaningful improvement.

## Movement after an edit

For articulated work, plan part names, parents, pivots, moving seams and clearances from the reference sheet. Define a neutral pose and the intended motion envelope for this asset. Use a temporary rig or linked controls in grey. A rigid shell needs pivots and clearance. Skin needs deformation and volume checks. Use both for a clothed or armoured character.

- Capture the neutral pose and sweep each relevant joint through intermediate positions and extremes in both directions. Include combined motions such as turn plus nod against a collar, shoulder lift with a bent elbow or crouch with a tilted pelvis. Test both sides. Do not copy unrelated joint limits.
- Record the tested angles, pose, affected parts, minimum clearance or intersections, visible stretching and evidence. Distinguish designed contact from penetration. Report a sampled range as sampled. A temporary rig or a partial body cannot certify final animation.
- After changing proportions, surface thickness, weights, pivots, attachments or equipment, invalidate every affected result. Repeat the identical sweep with the new geometry including adjacent parts. Recheck the neutral silhouette and required A and T poses. Preserve the previous revision and record the first failing pose. Repair the source of collisions and retest before advancing. Repeat on the assembled export at the applicable stage.

### Verify the captured pose

For keyed parts use `blender_parts.correction` or create a neutral Basis before writing any pose key, including on accessories without earlier corrections. A first shape key holds the basis even when its slider reads zero. Keep source, adapted and pose variants distinct. Switch to neutral, save, reopen and check the evaluated assembly at rest and at the tested pose.

When vertex correspondence is stable, use `blender_parts.verify_pose(expected, tolerance)` from Blender. Supply every intended mesh name mapped to its independently saved N × 3 world-space coordinates in scene units. Pass an absolute tolerance in those units. Include small separate objects such as brows, eye shells, clasps and straps. The helper returns the worst distance per supplied mesh or raises on a mismatch. An omitted object is unchecked. Ensure the evaluated topology and modifier settings match capture. Use landmark and visual comparisons when topology changes. Rebuild all affected renders, masks and reviewer packets after a failure.
