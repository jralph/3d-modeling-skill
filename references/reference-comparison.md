# Comparing spatial references

This is an optional experiment inside [reference review](reconstruction.md). Continue with the existing drawings and ordinary 2D or CPU review if any tool, mask, calibrated camera or device is unavailable. No project needs local inference, a GPU, a new download or a handoff. Do not wait for optional evidence. A skipped trial makes no claim about the model. Keep the [stage order](production.md) and all existing review requirements. Optional evidence can be added to a subject's report without changing its schema or approval status.

## One question per trial

Separate three questions.

* **Coverage.** On one fixed mesh, what extra visible area and detail do additional images support? Use the same test views, cameras and surface for both runs.
* **Geometry.** Does a generated shape fit the reserved views better than another? Keep the reference cameras and scoring protocol fixed, compare silhouettes, features, contact and cross-sections. Review each generated mesh in grey. Model weights, pose, seed or preprocessing changes confound a view-count comparison.
* **Production suitability.** Can the chosen design deform, assemble and render well? A good reconstruction does not establish any of these. Carry confirmed regional observations into editable construction.

Use nominal level views from the [camera convention](sheets.md). Fit front first and optionally both profiles and back. Withhold the 35°, 54° and 72° pairs when available. Keep all withheld views outside any prompt, mask tuning, geometry fit and generator input for a new test. If existing work has already seen them, label the result exploratory. Repeated views derived from a common design share errors. Agreement among a fitted base, a visual hull, a splat and a generated mesh is evidence to inspect, never a majority vote.

## Native masks and registration

Pick one isolated component per set. Store the originals, native greyscale masks, exclusion reasons and labelled angles together. Retain the full pose, camera and dimensions. A local SAM result, a hand-painted mask and an existing alpha all use the same mask convention. White includes a pixel. Black excludes it. The helper thresholds at 128. For example, take a supplied alpha or select a single seeded component from a local result.

```sh
python scripts/segment_reference.py front.png front-mask.png --alpha
python scripts/segment_reference.py left.png left-mask.png --mask left-selection.png --seed 310 420
```

Choose actual foreground coordinates. Omit the seed for disconnected pieces. A warm subject against a cool background may suit `--red-minus-blue 5`. Vary the threshold and verify the source edges by eye. A stable mask can still be wrong. Do not fill real openings. Use `--cutoff Y` only to declare an excluded lower region. Check wisps, negative spaces, specular patches and edges at full size. Preserve the uncut views for assembly review.

For level projections specify a square sampling window in original pixels. Centre coordinates use pixel edges, so the centre of a 1086 by 1448 image is [543,724]. All images retain their aspect. Windows can extend beyond the frame into transparent padding. The subject needs at least one output pixel of margin. Register measured anchors and projection, without warping the design. Use the [rotation review](rotation.md) and existing view_fit.py when uncertain. This adapter does not solve arbitrary perspective, camera shifts or elevation.

In this minimal example, both images have the same centre and scale. Replace them with actual values. Window width maps to the world span at the orbit centre. A span of 1.1 covers a unit-sized subject with 10% extra width. Set fov_deg to zero for parallel rays. No generator file is emitted for zero. Keep any perspective approximation separate and record how it was selected.

```json
{
  "subject": "Component study",
  "registration": "Nominal level views, common pivot, calibrated window",
  "size": 1024, "span": 1.1, "fov_deg": 0,
  "fit": ["front"],
  "views": {
    "front": {"image":"front.png","mask":"front-mask.png","centre":[543,724],"window":1448},
    "left": {"image":"left.png","mask":"left-mask.png","centre":[543,724],"window":1448}
  }
}
```

```sh
python scripts/reference_views.py views.json registered
python scripts/lens_sensitivity.py guide/guides.json lens.json --fov 2 5 20
```

Use fresh output names. The second command is optional for a square [posture guide](posture.md). It holds the span at the pivot fixed and projects the recorded 3D anchors with different lenses. Compare eye span, head height and shifts in all ten views. A stable height can conceal a large eye displacement. The test cannot infer the artwork's lens.

## CPU comparison

Use a triangle mesh registered independently of the test images. Supply a NumPy archive with xyz as N by 3 coordinates and tri as M by 3 zero-based indices, no pickle. +Z is up. View the front from negative Y. Use the same frame and units as the sampling window.

```sh
blender -b -Y comparison.blend --python-exit-code 1 -P scripts/blender_projection_mesh.py -- guide.npz
python scripts/reproject_views.py registered guide.npz front-only --single
python scripts/reproject_views.py registered guide.npz several
```

The Blender adapter uses all render-visible evaluated meshes. Isolate the subject and realise instances on a copy. Use --origin X Y Z in scene units, --euler X Y Z in degrees and --units S to translate, rotate and divide by a single positive scale. Check orientation, facing, framing and size once against fitting images. Keep that transform for all test views. Exclude auxiliary parts and match any declared neck or equipment cut. Document cuts and any invalid borders.

The CPU rasteriser keeps the nearest triangle per pixel and unprojects it to the candidate surface. It projects each point into the fitting cameras, accepting visible mask samples within a depth tolerance. The default is 1.5 pixels converted to world depth at the pivot. Repeat with --tolerance-px 0.75 and 2.25 and review thin surfaces. It is a visibility approximation. Colours use the mean of visible source pixels. No hidden detail is synthesised. No UVs are written.

* **overlap** shows shared silhouette in grey, excess mesh in coral and missing shape in cyan. Shape IoU is fixed for the same mesh and cameras.
* **support** shows zero, one and several source views in slate, amber and teal. Supported fraction divides visible matched pixels by all foreground pixels in the test artwork. Inspect areas with no support separately.
* **colour** shows mean absolute RGB difference in display values from dark blue at zero to yellow at 80 or above, with unmeasured artwork in grey. Compare front_mae_common to combined_mae_common on the same pixels within a run. The whole supported region varies across trials. Lighting, paint, alignment, colour space and seams can all contribute. No number is an acceptance threshold.

## Optional local generation

Where an existing [Pixal3D](https://github.com/TencentARC/Pixal3D) installation supports posed multiview inputs, offer it as an additional spatial reference. Confirm the specific interface, weights, resource budget and rights for the intended use. Do not fetch services, weights or software automatically. Skip unavailable features. Other compatible tools may use the same split. Preserve the CPU results independently.

For a positive horizontal field of view, the fit subdirectory includes the square RGBA views and transforms.json. Each entry contains a camera-to-world matrix with local -Z forward and +Y up. The first frame is front. The JSON angle is in radians. Orbit distance is half the span divided by the tangent of the half angle. For a four-view trial set fit to ["front","left","back","right"] and include at least one more test view. Do not silently reuse a sample perspective rig for orthographic art.

```sh
python scripts/pixal_plan.py registered /path/to/Pixal3D generated
```

The planner reads local files only. It prints two argument arrays and their working directory, never executes them. It checks for the expected CLI flags, not working GPU support or installed weights. With a compatible local setup, use its Python environment to compare one versus all fitting views with the same multiview checkpoint. If the installed version cannot accept a single view, mark that trial unavailable. A separate single-image model is a different experiment. A node-based interface needs equivalent pose and masking support. Supplying a contact sheet is invalid.

Keep raw outputs outside production. Stock exporters may automatically texture, remesh and simplify proxy files. They must never set production materials, topology or LOD. For a GLB use a disposable background process and the reviewed transformation as above.

```sh
blender --factory-startup -b -Y --python-exit-code 1 -P scripts/blender_projection_mesh.py -- candidate.npz --glb generated/views-4.glb
python scripts/reproject_views.py registered candidate.npz candidate-check
```

Score the returned meshes with the same support sources and reserved angles. The option --single on the CPU scorer changes only the projected colours. Review shapes without any original generated textures. Retain both runs, camera and input hashes, software revision, inference settings, runtime and blind verdicts. Never update the approved guide from a score alone.

## Eyes and orbits

Record opening widths, vertical exposure, canthal slope, globe positions and actual surface intersections before editing. Separate globe placement from the brow, lid sweep, fold, tear lake and cheek. Move each globe rigidly. Check both sides with [rigidity measurements](head-study.md#measured-eye-integrity), triangle orientation, clearance and a contact test on evaluated geometry. Distinguish inherited rear self-contact from globe crossings. Verify any proposed repair again on the full head.

Compare the unchanged and edited head in matching grey, grazing and reversed light. Optional neutral markers should follow the real globe. Use them to judge exposure and gaze, then hide them and inspect the rims. Do not count a marker as finished iris work. Keep the iris partly behind the lid where the reference shows overlap. Report the difference between exposed-globe endpoints and anatomical canthi. Check inner-corner depth, brow height, folds and far-eye occlusion at intermediate angles. For a rigged asset test blinks and eye turns. A static exercise cannot clear motion.

### Static socket contacts in Blender

On a joined mesh, separate three faults before shaping the lids. A globe can cut through the skin, the wall can fold into itself behind a clear globe, and an unrelated part of the face can already intersect. Capture the whole mesh before a change so a local repair cannot hide a regression elsewhere.

For a saved Blender scene with real units, select a head by name and supply two complete globe vertex groups in anatomical left and right order. Include disconnected eye surfaces you intend to measure. Every other triangle on the named mesh counts as tissue. Group weights of at least 0.5 count as membership. Inspect the groups first. Use the same settings and an unchanged polygon layout for each comparison.

```sh
blender -b -Y original.blend --python-exit-code 1 -P scripts/blender_orbit_contacts.py -- original.json --object Head --groups Eye.L Eye.R --radius-mm 20
blender -b -Y revised.blend --python-exit-code 1 -P scripts/blender_orbit_contacts.py -- revised.json --object Head --groups Eye.L Eye.R --radius-mm 20 --baseline original.json
```

Choose the radius for the asset. It only labels tissue self-intersections by the nearer globe's mean vertex position. The example uses 20 mm. Every pair stays in the report, including pairs outside that radius. Inspect the two face triples at each finding. The reported position is the mean of their six corners. It approximates the location. Compare added, removed and retained pairs by their vertex identities. Investigate moved zones and changes to quad diagonals before inferring that the same defect persists. Rebuild the baseline after retopology.

Use the evaluated viewport mesh in a clean scene with matched render settings. Select a pose with `--frame N`. The check covers only one named mesh. Separate objects, instances, render-only geometry or unsupported group layouts need equivalent checks on a verified evaluation copy. The overlap test skips faces sharing a vertex and can miss tangencies, coplanar overlap or a buried part with no surface crossing. A zero count cannot establish clearance, correspondence, good normals or an acceptable blink.

If the rear wall is folded, preserve its intact boundary and reconstruct the affected patch separately from the visible lids. Validate winding towards the cavity, triangle quality, clearance, bilateral sections and surface contact on the evaluated model. Verify unchanged outer coordinates against the previous pose. Interpolating from a folded patch may reintroduce folds. Keep that repair active. Recheck every delivered pose. For the visible lids, try distributing a taper along the globe's curvature if a direct push compresses triangles. Test actual surfaces again because an anatomical globe can deviate from a sphere.

## Surface and material decisions

* Segment components at their source resolution. If a generator invents deep interiors, try temporary closures on a disposable conditioning copy of the cuff, leg or waist. Label and remove any false cap before construction. Review the actual interior and rim in the unequipped and fitted states.
* Preserve the untreated mesh. Mark seams, intended planes, ridges and moving interfaces. Compare selective smoothing on a duplicate against unfiltered silhouettes, normals, contact and small details. Reject a polished result that erases deliberate faceting or lid folds. Never merge across seams indiscriminately.
* Only after grey approval, allocate texels by closest intended screen coverage. Record local density and recheck seams, padding, mip levels and material boundaries after packing. Preserve shared strips at moving joins. Defer any reduction and LOD baking until the full textured assembly passes.
