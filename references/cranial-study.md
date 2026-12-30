# Compare cranial proportions at fixed posture

Use this optional diagnostic when the vault looks too tall, the forehead too upright, or the rear skull too full. First review [placement](posture.md). For a spatial reference experiment use an independent neutral guide, keep the original art and stay in reference. In grey, work on reversible copies of the same master. All existing [review requirements](production.md) still apply.

1. Record the bald front, both profiles, neighbouring turns, back and the underlying design. Identify which views share a source and which are genuine checks on the fit. Never treat an extra generation as another independent vote by default.
2. Freeze the crown, chin, nose tip, ears, neck and shoulders. Keep the camera, scale, expression and pose unchanged. Change one region at a time. Vary the forehead across the brow and upper vault with a smooth lateral falloff. Test more and less depth behind the ears. Test eye height by moving both globes with their rims and sockets. Verify [globe rigidity](head-study.md), lid contact and clearance separately.
3. Review profiles and the turn together. If an adjustment reads well at 90° and fails at 54°, inspect its lateral extent. Check the original side of each view. A poor ear-to-rear distance may come from the ear placement, head turn or the silhouette behind it. Compare brow-to-rear and nose-to-rear distances before reshaping the back.
4. Review anonymous rows without scores, then obtain a separate assessment against the artwork. Test combined changes only after the isolated trials. Keep the least disruptive supported option. Check surface continuity, jaw, sides, back, eye closure where applicable, and the actual hair or collar fit before approval. Save a provisional direction when the evidence conflicts.

## Run

Capture each state with the [posture map and camera setup](posture.md#3-capture-and-measure). Supply a config like this one with paths relative to the config. Replace all coordinates and thresholds with measurements from your own project. Positive eye movement here means **down** in millimetres. The anchor tolerance is a numerical drift allowance for the fixed sites.

```json
{
  "revision":"study-1", "control":"base", "anchor_tolerance_mm":0.01, "pitch_deg":[-2,0,2],
  "references":{
    "original":{
      "front":{"image":"art/front.png","crown":100,"eye":555,"chin":1010},
      "left":{"image":"art/left.png","mask":"art/left-mask.png","crown":90,"eye":550,"chin":995},
      "right":{"image":"art/right.png","mask":"art/right-mask.png","crown":95,"eye":545,"chin":990}
    }
  },
  "trials":{
    "base":{"source":"base.blend","folder":"base","mapping":"map.json","eye_down_mm":0,
            "separation":{"method":"red","threshold":55}},
    "lower":{"source":"lower.blend","folder":"lower","mapping":"map.json","eye_down_mm":2,
             "separation":{"method":"red","threshold":55}}
  }
}
```

Run `python scripts/cranial.py study.json report.json`. Use an unused output path. Supply front and both profiles in every drawing group. Additional turns come in pairs such as `left54` and `right54`. The three coordinates are native pixel rows from the top. Mark the same eye site consistently, averaging both sides in front. Record pupil direction and uncertainty. A painted pupil and an anatomical globe centre are different landmarks.

For each drawing use a white-on-black mask with matching dimensions, or use the image's red channel (`red`) or red minus blue (`red_minus_blue`) and an integer threshold. For captures use `separation` or supply `"separation":{}` and a `masks` dictionary indexed by all eight non-frontal, non-rear side views. Inspect separation manually. A mask with clothing, hair or disconnected noise can produce plausible measurements.

## Interpretation

- The forehead angle is the apparent slope from vertical between two median edge samples. These cover 18–22% and 35–39% of the crown-to-chin interval. A right view is reflected only for the calculation. Use the actual profiles to assess slope. Obliques show how the contour changes around the head.
- Rear extent uses the median posterior edge at 30–41% of head height. The report measures its distance from the lower forehead, the foremost point at 55–72%, and the rear edge at 11–16%. All three are projected percentages of head height. A silhouette alone cannot give a volume in cubic units.
- Eye height is the percentage down from crown to chin. The optional pitch sweep projects the same three 3D sites from hypothetical frontal elevations. It neither changes the model nor estimates the illustration's camera. Check sensitivity to manual marks, thresholds and framing before treating a small gap as meaningful.
- REVIEW means the inputs were comparable under the declared controls. The tool checks nine anchors and the capture rig. It cannot detect every other mesh edit, confirm source provenance or approve likeness. Recheck the chosen combination against [the accepted posture](posture.md) and repeat affected reviews after any change.
