# Sculpting and measurement

Use these steps inside the [four stages](production.md). Start from the accepted references and existing target maps. Keep assembly registration fixed, isolate a disputed feature, then return to the full silhouette. Preserve the design's planar or rounded character.

## Plan regional sources

One mesh may serve many jobs. Select extra sources only where they improve a specific requirement. Keep all models outside the skill. Record project permission, URL, version, file hash, licence, modifications, intended role and redistribution conditions per region. Retain the original files. Use editable copies. Verify the licence of any additional asset separately from code. Direct sculpting remains available.

| Source | Useful role | Validate |
| --- | --- | --- |
| [GNM Head](https://github.com/google/GNM) | Shared identity across multiple views, expression and gaze | Head and Body identity coefficients differ. Test on the actual artwork, far-side visibility and neutral before expressions. |
| [ICT-FaceKit Light](https://github.com/USC-ICT/ICT-FaceKit) | Eyelid, ear and lip anatomy, independent blink, smile and jaw targets | Use the Light release's own topology and licence. Compare source and fitted movement separately. |
| [MakeHuman](https://github.com/makehumancommunity/makehuman) or [Blender Studio](blender-humanoid.md) | Body, head, hands, feet and rig comparisons | Register wrist, ankle and neck interfaces, deformation and rig controls. |
| [Écorché](https://github.com/Charleeh/ecorche) | Adult male skeletal and muscle reference | Standard ecorche.glb for Blender, check root scale. Preserve attribution and applicable share-alike conditions. Keep guides outside exports. |

Assign each source a role such as shape prior, motion reference, or geometry transfer. Transfer deltas in aligned local anatomical frames with signed depth, visibility and surface masks. Use a dedicated correspondence map for unlike topologies. Never assume equal vertex indices. Inspect the seam, motion extremes, eye rigidity and restored rest. Rebuild unsupported regions. [Human in Motion](https://human-in-motion.ai/) illustrates a regional approach. Use independently licensed inputs and respect its [terms](https://human-in-motion.ai/terms).

## Confidence before correction

For each camera record occlusion, conflicts and usable features before fitting. Save a confidence layer beside the deviation heatmaps. Use an annotated visibility mask when automated landmarks are inapplicable. With detection, perturb the input window and compare paired lighting tests on a fixed mesh. Store matching IDs in original pixels. Hold out at least one view. Resolve disagreement between cameras before changing anatomy.

For one fixed camera create an NPZ containing xy [trials,points,2], sigma [trials,points] as pixel standard deviations, visible [trials,points] as booleans, scalar width in pixels of the original input region and image_size [width,height]. Project back to the same image frame before comparing trials. Run `python3 scripts/landmark_confidence.py trials.npz report.json --limit 0.03`. Set the tolerance in advance from the intended precision. The example is illustrative. The SVG uses cyan for candidates, amber for instability or uncertainty, purple for hidden or excluded points. Compare the worst predicted uncertainty and maximum distance to the coordinate median against the chosen fraction of width. A stable point can be wrong. Never infer a face on a rear view.

Use visible, corroborated reference points to constrain the initial fit. On a candidate read vertex anchors, rim curves, ray hits and sections directly from its evaluated geometry through the locked camera. Do not drive corrections from a detector finding the model's face a second time. Preserve confidence maps and raw deviations separately. An unreliable observation stays unresolved unless supported independently. A single critical visual miss still rejects the stage.

## Sculpt living forms

Make a dedicated surface pass in grey for organic construction. Start with weight, skull and silhouette. Next resolve load-bearing folds, anatomical insertions, lid margins and lip rolls. Finally work at native feature scale. Keep rigid objects out of soft tissue brushes. Increase local resolution or use Multires before a fine brush runs out of support. Do not remesh away UVs, correspondences or shape keys. Keep a reversible source or transfer the approved sculpt to the animation surface. Preserve reference-supported planar breaks and quiet areas.

Use Blender Sculpt Mode with masks and face sets or the surface brushes in scripts/sculpt.py. Supply millimetre positions and triangle indices. A positive mask is editable, zero is locked. Surface distance prevents crossing disconnected sheets. The following stroke represents one example on an already selected point.

```python
from sculpt import Surface
surface = Surface(points_mm, triangles)
surface.stroke("inflate", seed, 6.0, 0.35, cheek_mask, "malar support")
```

Inflate follows local normals. Grab moves along a supplied direction. Pinch draws vertices towards the seed in their tangent planes. Flatten moves towards a plane through the seed. Smooth relaxes spacing. Keep surface.p as a new shape key after converting back to object coordinates. Save surface.log with the masks and checkpoint. Verify actual displacement, no change in protected areas, local orientation, contact, volume, silhouettes, neutral lighting, grazing light and the held-out camera. A normals edit or denser mesh alone cannot count as sculpting. The local fold guard does not check global collisions. Retest the assembled motion.

If brush strokes create spokes or bands, compare plain geometric shading against the normal pass. Take a copy with `before = surface.p.copy()` before a group of strokes. Try `surface.relax_displacement(before, 3, "cheek")` afterwards. This diffuses only the changed offsets on connected triangles and pins untouched vertices. Check the displacement and the profile again. Use a coherent checkpoint for a single region, with masks protecting any nearby crease. If the marks exist only under split normals, recompute those on the final evaluated shape.

## Build a tool when needed

If general brushes cannot express the missing construction, make a focused tool, such as a claw clearance sampler, tooth placement along an authored jaw curve or eyelid wrap around a rigid globe. Define input units, coordinate frame, masks, seed, named outputs and undo before use. Test a known positive case, a forbidden change and a boundary case. Preserve editable outputs, compare against the previous best with identical cameras, and record the tool version. After two ineffective revisions switch approach. Run the independent visual review before exposing scores or previous findings.
