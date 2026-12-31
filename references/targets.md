# Target checks

Combine the applicable sections. Derive thresholds from the brief, actual process and destination. Avoid universal polygon budgets, wall thicknesses, lighting rigs and material counts.

## Game assets

- Judge the silhouette at gameplay scale and inspect close-ups for shading. Check normals, tangents, winding, unwanted openings, z-fighting, duplicate faces and degenerate triangles. Separate intended open surfaces from defects.
- Measure the requested budget after relevant modifiers and triangulation. Compare against the exported vertex and triangle counts, including UV or normal splits. State how repeated instances and levels of detail were counted.
- Check consistent texel density, padding and deliberate UV sharing. Test lightmap UVs separately if required. Bake unsupported procedural features. Verify colour spaces, channel packing, texture paths and material slots after import. [Check that the export carries the maps it needs](techniques.md#surface-maps).
- Test pivots, scale, collision, level transitions and named components in the intended engine if available. Check the intended camera distance and lighting there.
- Look for gaps that let light through walls, joints and layered parts. Rays from inside find holes that pictures miss.

## Characters, animation and organic forms

- Check gesture, balance, anatomical landmarks, support and silhouette in multiple poses. Preserve deliberate stylisation. Test volume around shoulders, hands, eyes and other high-deformation areas.
- Inspect edge flow and skin weights at the extremes and between poses. Verify rest pose, hierarchy, joint axes, attachments, ground contact and exported motion. For rigid parts check the swept volume and both end stops.

## Product, concept and stylised rendering

- Compare reference-matched views and an unfamiliar angle. Check silhouette at thumbnail size, recognisability in flat colour and the visual hierarchy of values. Test an alternative light direction for baked-in highlights and surface ripples.
- For realistic finishes, check reflectivity, roughness, transparency, edge highlights, grain scale, contact shadows and wear locations. Keep texture and construction consistent across close-ups. For stylised work check deliberate exaggeration against the chosen shape rules.

## Mechanical assemblies

- Identify mating datums and constraints. Verify minimum and maximum clearances using tolerance extremes, access for assembly and removal, contact areas and interference across travel. Check sections and parts separately. Keep replaceable components editable.
- Reopen solids and check solid count, units, face validity, bounding extents and critical dimensions. A render cannot establish structural strength or fit under load.

## Additive manufacturing

- Verify physical size in the slicer, especially with unitless formats. Check connected shells, watertightness, internal walls, trapped volumes, self-intersections, normals and minimum feature sizes.
- Account for process, material, orientation, resolution, shrinkage, support removal and clearances. Inspect sliced layers for missing features or unsupported islands. Use a fit coupon when tolerance depends on the machine. Distinguish design checks from successful fabrication.

## CNC machining

- Define stock, material, datums, fixture access and available cutter dimensions. Check internal radii against cutter radius, flute length and holder clearance, reach, undercuts, workholding and setup changes.
- Preserve precise curves or solids where the CAM workflow supports them. Confirm units and contour closure on re-import. State assumptions about unprovided tooling. Keep geometry checks distinct from CAM simulation and machine verification.

## Blender inspection

Run in a fresh background Blender process with an asset-only collection and a new output folder per revision. Tested with Blender 4.3.2. Replace the example paths and collection.

```sh
blender --background --factory-startup --disable-autoexec revision-1.blend \
  --python-exit-code 1 --python scripts/blender_inspect.py -- \
  --collection Product --out r1 --views
blender --background --factory-startup --disable-autoexec revision-2.blend \
  --python-exit-code 1 --python scripts/blender_inspect.py -- \
  --collection Product --out r2 --views --match r1/metrics.json
```

- Omit `--views` for measurements only. Set `--pixels 1024` for larger square previews. The script leaves the source file unchanged. Use trusted or appropriately isolated input files.
- Inspect `metrics.json` and the object list. Bounds are world-axis aligned in Blender units. Multiply by `metres_per_unit` for metres where defined. Counts include evaluated visible instances in the active view layer at the current frame. Omit `--collection` only when the entire visible scene is the subject.
- These are viewport dependency graph measurements. Check differences in modifier visibility, subdivision, render-only geometry, instances, simulations, disabled drivers and exporter behaviour separately. Check winding and edge flags alongside intersections, interior faces, normals, disconnected shells and process-specific tests. Zero flags alone cannot certify a mesh.
- The four diagnostic clay images use a disposable scene with the front camera on negative Y, right on positive X and top on positive Z. Check framing for clipping when using `--match`. Reframe both revisions together if necessary. Capture reference-specific, wireframe, material or animation evidence separately.

## Measure against the drawing

Overlay the model's outline on the drawing at one scale, and tabulate widths and heights at the same levels. Average proportions are only a sense check. If front and back drawings disagree, choose one as the authority and record it. See [the face checks](face-finish.md#1-get-the-likeness-on-a-smooth-master).
