# Checking a closed-looking fold

A mouth can look closed because the lips intersect. Separating them can expose a slit from below. Compare **intersections**, **visibility** and **appearance** independently. Use this optional study for resting lips, an eyelid closure or a similar fold. It does not certify contact, motion or production readiness.

## Before moving a surface

1. Preserve the approved reference, expression, pose, lighting and an evaluated baseline. Capture the front, both profiles, intermediate turns, a close-up under reversed light and the complete head. Identify the intended contact region and any intentional opening.
2. Check the entire evaluated mesh for non-adjacent intersections. For a joined head with labelled eye groups the [Blender contact comparison](reference-comparison.md#static-socket-contacts-in-blender) also reports tissue contacts away from the sockets. Inspect both triangles of each pair. A count of pairs can describe one connected fault.
3. Inspect sections near the centre and both corners. Preserve the attachment where the two surfaces join. If they overlap, spread the correction along mesh edges on each side, with local support and a fixed perimeter. Smoothing across a spatial neighbourhood can mix the two sheets. Keep separation, the inner curve and visible expression on distinct editable controls.
4. Check area changes, normal rotation and any new intersections after **each** edit. A large local stretch or a turned face needs attention even when the total intersection count drops. A change to the inner curve can introduce a new crossing away from the original fault.

## Fixed section test

Use a real-size, upright copy. X crosses the fold, +Z points up and the viewer looks towards +Y. Set one depth window that starts in front of the lips and ends inside the cavity, ahead of any teeth, tongue or backing geometry that might hide an opening. Isolate occluders on a comparison copy where necessary. Choose a height band that crosses the crease with substantial tissue above and below at every pitch. Lock the window before comparing candidates.

Supply a NumPy archive with XYZ in millimetres in xyz and zero-based triangle indices in tri. With one Blender unit per metre, this example exports world coordinates in millimetres. Inspect the exported bounds. For other scales, --units is the number of scene units per millimetre. Include the same surfaces in each export.

```sh
blender -b -Y original.blend --python-exit-code 1 -P scripts/blender_projection_mesh.py -- before.npz --units 0.001
blender -b -Y fitted.blend --python-exit-code 1 -P scripts/blender_projection_mesh.py -- after.npz --units 0.001
python scripts/seam_visibility.py before.npz probe.json before.json
python scripts/seam_visibility.py after.npz probe.json after.json
```

Example probe for a local coordinate system centred near the mouth. Replace the values with measured bounds. Include cuts on both sides, through the central dip and near each corner. Add intermediate angles and finer cuts around any change in visibility.

```json
{
  "x_mm": [-20.25, -12.25, -5.25, 0.25, 5.25, 12.25, 20.25],
  "depth_mm": [-18, 6],
  "pivot_y_mm": 0,
  "band_z_mm": [-5, 5],
  "pitch_deg": [-30, -15, 0, 15, 30]
}
```

Each X plane cuts the triangle mesh into line segments. The tool clips segments to the depth window. For a chosen angle, every point on a ray has the same height at the pivot, z − (y − pivot) × tan(pitch). Positive pitch looks upwards from below. Merging the projected segments gives the blocked intervals. This resolves gaps below a pixel without choosing a raster resolution. A fully coplanar triangle requires a slightly offset section. Use the same offset for each asset.

| Result | Interpretation |
|---|---|
| BLOCKED | All heights within the band hit some triangle inside the window. Overlap also blocks rays. |
| OPEN | At least one interval has a clear line of sight within the bounded window. Inspect its projected height and section. |
| UNFRAMED | One or both ends of the band lack coverage. Check the frame or a gross opening. Never count this cut as closed. |

The report binds both files by SHA-256. Compare only matching configurations and registrations. Gap widths are vertical distances at the pivot. For the orthographic screen height multiply by cos(pitch). The numeric merge tolerance is 0.0000001 mm. This is a floating-point tolerance, not a fabrication allowance.

## Review the result

Keep REVIEW as the decision. Check the depth limit against nearby anatomy, vary it slightly, and inspect the actual section. A tooth, hidden wall, folded face or unrelated mesh can block a ray. The sampled X planes and pitches do not cover all rays, particularly those with sideways yaw. A rest pose cannot establish an airtight seal or validate deformation. Check both obliques and fine turns in matched lighting. For animation, retest the intended expressions, intermediate frames and contact states on the deformed mesh.
