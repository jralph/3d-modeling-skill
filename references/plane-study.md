# Separate the cheek plane from the light

Run this optional experiment when a jaw looks sharp in one profile and soft in the other. Work on a bare spatial guide in reference or a reversible copy in grey. Use the [lower face review](lower-face.md) first. It distinguishes a silhouette problem from a shading problem.

## Compare like with like

1. Mark the actual transition on both drawings. Fix the camera rig, lighting convention, exposure, expression, head height and anchor mapping before changing geometry. Keep any uncertainty about angle or painted shadow explicit. Record the location of sample pairs in advance. Never warp the drawing to fit the model.
2. Render the unchanged surface with the existing key and a horizontal reversal. Include a higher key if useful. Keep fill and occlusion documented. Check whether the clearer side follows the light. Inspect the normal pass for a transition where the light loses the edge.
3. Change one cause at a time. Test the jaw corner, cheek relief and border height separately. Look for a pinched corner below the ear, a hollow cheek or a step behind the chin. Test any front taper independently. A narrower front can damage the profile.
4. Compare selected combinations through every light and both turns. Inspect any new crease at 35°, 54° and 72°. Use the original orientation and identical camera heights. Check an unlit normal pass and sample the direction change on the actual mesh where possible.
5. Obtain an independent anonymous review, then compare with the original illustrations. Log any trade-offs and check for intersections. Prefer a shape that works through the turn. Keep the original and rejected settings available. Recheck the assembly and the intended style before advancing.

## Optional measurement

Use a single static, evaluated, smooth mesh without instances, displacement, shader normal edits, hidden layers or render-only modifiers. Bake procedural geometry on a study copy if necessary. Match [the posture rig](posture.md#3-capture-and-measure) and use frame 1. Save one scene for each combination of geometry and lighting. The only changes within a geometry group should be lighting or diagnostic output. Match the light controls across geometry groups. Verify them visually and in the scene.

Capture ten profiles and turns per file. In the normal scene write unit camera-space shading normals to RGB as `0.5 * normal + 0.5`, with the camera-facing direction positive blue. Output raw RGB without display conversion. Keep the sign convention identical for every surface. For each saved scene also run the following, changing paths for that capture.

```sh
blender -b -Y base-studio.blend --python-exit-code 1 -P scripts/blender_plane_lock.py -- base-studio-lock.json
```

Each record binds the scene file to its evaluated positions, world transform, triangle indices and corner normals. It catches drift within a lighting comparison. It cannot verify illumination, renderer overrides or changes made during render. Inspect those separately.

Set the sites on the artwork before comparing shapes. Here is a complete configuration for two shapes, two lighting setups and a normal pass.

```json
{
  "revision": "study-1",
  "control": "base",
  "anchor_tolerance_mm": 0.001,
  "sites": [[0.34, 0.92], [0.40, 0.90], [0.46, 0.87]],
  "offset": 0.02,
  "radius": 0.005,
  "states": {
    "base": {
      "studio": {"folder": "base-studio", "source": "base-studio.blend", "mapping": "map.json", "lock": "base-studio-lock.json"},
      "reverse": {"folder": "base-reverse", "source": "base-reverse.blend", "mapping": "map.json", "lock": "base-reverse-lock.json"},
      "normal": {"folder": "base-normal", "source": "base-normal.blend", "mapping": "map.json", "lock": "base-normal-lock.json"}
    },
    "candidate": {
      "studio": {"folder": "candidate-studio", "source": "candidate-studio.blend", "mapping": "map.json", "lock": "candidate-studio-lock.json"},
      "reverse": {"folder": "candidate-reverse", "source": "candidate-reverse.blend", "mapping": "map.json", "lock": "candidate-reverse-lock.json"},
      "normal": {"folder": "candidate-normal", "source": "candidate-normal.blend", "mapping": "map.json", "lock": "candidate-normal-lock.json"}
    }
  }
}
```

Run `python scripts/plane_study.py study.json results.json` with an unused destination. Paths are relative to the config. Include at least two matching lighting names plus `normal` for every state. The tool checks the calibrated captures and uses the original control landmarks for all samples.

Each site gives horizontal distance behind the tip of the nose and vertical distance below the crown, both as fractions of head height in profile. The tool samples square patches above and below that site by the given offset and uses a channel-wise median per patch. Inspect the returned pixel locations. Both patches must be on visible skin. Discard pairs crossing the silhouette, ear, clothing or occlusion. Never move a pair separately to follow one edit.

* The signed difference in displayed brightness is upper minus lower on a 0–255 scale, using RGB weights of 0.2126, 0.7152 and 0.0722. Keep both sides and every light. A darkening under a new light alone is weak evidence for a structural change.
* The normal angle measures the direction difference between the two corresponding screen patches within a render. It can change as visibility changes. It differs from the rotation of one mesh normal between sculpts.

The report always requests review. Neither number defines a target or proves likeness. Retain the artwork, unchanged light controls, all comparisons and the existing stage requirements.
