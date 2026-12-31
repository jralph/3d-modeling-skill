# Body and wearable fit

Use this diagnostic inside the [existing stage](production.md). Keep decisions separate for the anatomical base, empty item, static mount, complete outfit and movement. A successful portrait review supplies no evidence about the rest of the body or the fit of an item.

## Establish the wearer

Choose the canonical opaque base layer. Preserve the neutral shape even when the delivery mesh omits hidden surfaces. Record scale, floor, camera, side convention, load-bearing foot and which references describe each pose. Use the [posture checks](posture.md) and [regional sculpt tests](sculpt-and-measure.md). Carry the same approach used for eyelids and the lip seam to the wrist, armpit, hip crease and ankle.

- Track skeletal landmarks independently from soft tissue. Mark the sternum, ribcage depth, waist, iliac crests, crotch, elbow, wrist, patella, ankle and heel. Compare front, both sides, back and intermediate views. Preserve evidence for bare hands and feet.
- Measure the silhouette and a section above, across and below a joint. Review the cage, each subdivision level, final sculpt and imported surface with the same camera. Inspect for abrupt volume loss at joined loops and for caps visible inside a sleeve.
- When a pose differs, articulate the current wearer first. Compare segment lengths and keep an unclothed diagnostic duplicate in the agreed opaque base layers. Mark a separately constructed pose as such. An offset silhouette alone cannot verify that the skeleton can reach the pose.

## Fit each layer

1. Record the host part and mount in the [assembly index](assembly-index.md). Identify whether the attachment should bear weight, touch, slide, compress or stay clear. Decide acceptable distances from the intended thickness, material, movement and target scale before testing.
2. Compare the projected support point, the piece and their relative position. A hand and its staff can both shift under pose error. Moving the staff alone can spoil an accurate grip. Use withheld landmarks and report raw displacement alongside the offset. Mark unseen surfaces as inferred.
3. Inspect both the empty piece and the entire layer stack in one registered pose. Look along the seams as well as across them. Check the inner cuff against the sleeve, the trouser against the boot, the belt against the waist, the palm and thumb against the shaft, and the scabbard against thigh and hem. Inspect the reverse and the clearance to the floor. Do this independently on every required wearer.
4. Cut sections through likely contact regions. Select the actual facing surfaces separately. A cut through the outer face of a double wall measures an envelope, not inner clearance. Treat multiple hits, an off-centre origin, an open garment, coplanar triangles and a tangential sample as uncertain. Use triangle contact and closest-point checks on non-radial parts. Never infer absence of intersections between samples.
5. Check rest, reach, flexion and intermediate motion using the target deformation setup. Watch the attachment during the whole motion. Retain the neutral revision and repeat after modifying topology, UV boundaries, cloth thickness or mounting. Record untested movement or absent targets explicitly. Verify the exported asset with [UV and fold diagnostics](hybrid-construction.md) and an independent visual review.

## Run the optional measurement

Use the suite root or the installed specialist directory. The utility only reports evidence. It has no approval effect.

```sh
python3 scripts/wearable_fit.py sample.json report.json --meshes cut.npz
```

The archive holds two arrays of evaluated triangle corners of shape `N × 3 × 3` in one millimetre frame. Omit the archive and sections for a screen-only comparison. Each point stores the reference and observed coordinates in that order on a common pixel canvas. The centre must lie inside both selected contours. The axis is the plane normal. The projected zero vector is the first ray.

```json
{
  "body": "base A",
  "pose": "standing",
  "camera": "front orthographic",
  "equipment": "boot",
  "revision": "study 02",
  "points": {"ankle": [[60, 490], [63, 490]], "rim": [[61, 412], [64, 413]]},
  "pairs": [["ankle", "rim"]],
  "sections": {
    "upper": {"inner": "leg", "outer": "lining",
              "centre": [82, 0, 370], "axis": [0, 0, 1], "zero": [1, 0, 0], "count": 72}
  }
}
```

The signed radial distance is the outer hit minus the inner hit. Its magnitude depends on ray direction. A negative sample indicates reversed layer order along that ray. Missing and multiple crossings have no clearance value and are excluded from the summary. Retain the sample angles and investigate them. Confirm marginal values in adjacent sections and on a denser sweep.

