# Fit and test a head guide

For unresolved forehead, rear skull or eye-line differences, [test each region independently](cranial-study.md) before proposing another full fit.

Use this branch of [reference reconciliation](reconciliation.md) for unexplained changes to the underlying skull between drawings. Stay at reference. Keep all source images. Use a neutral, independently sourced head or a simple authored proxy. Never read a production candidate or a derivative to construct, fit, render or choose the guide. Honour fixed-source requests. A fitted guide can fail even if the illustrations it inspired look convincing.

## Prepare the test before fitting

1. Record the stock asset, rights, revision, coordinate frame and scale. Record the accepted design, fit drawings, uncertain features and a **separate** test set. A useful split is front plus one level profile for fitting, opposite profile and both 54° views for testing. Reserve another pair, such as 72°, for an illustration experiment. Mark dependent drawings and known contradictions. Missing evidence leaves the experiment provisional.
2. Check [camera uncertainty](rotation.md) and crop first. Work with a bald, neutral head. Register the crown, chin, ear roots, nasal root and tip, eye centres, lip seam and jaw corners. Use the frontal drawing for width and spacing, the profile for depth. Establish height from supported landmarks. Preserve supported asymmetry and record occlusion. A reflected profile is useful for diagnosis only. Never count it as new evidence.
3. Save the controls and a per-view allowance in **percentage points of head height** before seeing test scores. Bound that allowance using repeat measurements, segmentation and pose uncertainty. Large changes to recognisable features always require visual review. If you change the method after reading the scores, label the next result exploratory and obtain fresh evidence for confirmation.

## Build one reversible guide

Use one continuous deformation of the independent volume. Preserve a neutral basis and a separate fitted shape key. Keep both eyes rigid, check eyelid contact and protect the neck junction. Treat a drawing as evidence only along axes it can constrain. If width is well supported but profile depth is disputed, try changing X alone. Leave Y and Z unchanged, including eye translations. Never mirror a whole face, smooth away character or adjust individual angles independently.

Blender sculpt layers, a cage or the optional solver below can create the guide. For the solver, export only the proxy skin as an NPZ with x (N by 3 vertex positions in millimetres) and t (M by 3 zero-based integer triangles). Keep the order for import. X is lateral, Y is depth and Z is up. Save the mesh transform and the original, unreduced topology. Keep an immutable record of which drawings supported each control. The following tiny example demonstrates the fields. Replace all values for the subject.

~~~json
{
  "units":"millimetres", "neck_fade_z":[-160,-125],
  "orbit_radii":[15,34], "regularisation":0.05, "area_limits":[0.5,1.8],
  "eyes":{
    "L":{"centre":[32,-77,0],"translation":[0.5,0,0]},
    "R":{"centre":[-32,-77,0],"translation":[-0.5,0,0]}
  },
  "anchors":[
    {"name":"left temple","source":[71,4,35],"target":[68,null,null],"radius":40},
    {"name":"right temple","source":[-71,4,35],"target":[-68,null,null],"radius":40},
    {"name":"bridge","source":[0,-98,0],"target":[0,-97,-1],"radius":27}
  ]
}
~~~

~~~sh
python3 scripts/guide_volume.py skin.npz controls.json solution
~~~

The regularised Gaussian radial basis fit solves each axis separately. A null target supplies no constraint for that axis at that point. To freeze an axis everywhere, omit its targets throughout and keep its orbital translations zero. The inner radius moves the orbital skin rigidly. Falloff ends at the outer radius. Translate each independent eyeball by its matching vector without scaling. Neck displacement ramps from zero to full over the two Z values. The solver rejects degenerate triangles, severe normal rotation and area ratios outside declared limits. Check solution/fit.json for each control residual and inspect the eyes, under-jaw, ears and neck for collisions or stretching. Those numerical checks cannot detect every intersection.

Transfer solution/guide.npy into a **new shape key** after restoring the original units and local coordinates. Verify neutral and fitted endpoints. Save separate stock and fitted scenes. Capture the same [orthographic rig](reconciliation.md#2-illustrate-against-a-spatial-reference) for each. Match lights, samples, materials, background and lens settings. Verify all ten views. Do not change cameras to flatter the fit.

## Compare both volumes with the drawings

Put a config next to its input directories. Each named view must have separate reference, stock and fitted measurements using [paired head mask conventions](reconciliation.md#paired-heads). Below is a complete minimal split. Prefer more than one withheld direction. Supply real masks and crown and chin rows. Paths are relative to the config. The allowance shown is illustrative.

~~~json
{
  "revision":"guide-01","controls":"controls.json","stock":"stock","fitted":"fitted",
  "fit":["front","left"],"held_out":["right"],"max_regression_pct":0.15,
  "views":{
    "front":{
      "reference":{"image":"art/front.png","mask":"art/front-mask.png","crown":215,"chin":1540},
      "stock":{"image":"stock/front.png","mask":"masks/stock-front.png","crown":221,"chin":1538},
      "fitted":{"image":"fitted/front.png","mask":"masks/fit-front.png","crown":222,"chin":1541}
    },
    "left":{
      "reference":{"image":"art/left.png","mask":"art/left-mask.png","crown":196,"chin":1520},
      "stock":{"image":"stock/left.png","mask":"masks/stock-left.png","crown":221,"chin":1538},
      "fitted":{"image":"fitted/left.png","mask":"masks/fit-left.png","crown":222,"chin":1541}
    },
    "right":{
      "reference":{"image":"art/right.png","mask":"art/right-mask.png","crown":215,"chin":1541},
      "stock":{"image":"stock/right.png","mask":"masks/stock-right.png","crown":221,"chin":1538},
      "fitted":{"image":"fitted/right.png","mask":"masks/fit-right.png","crown":222,"chin":1541}
    }
  }
}
~~~

~~~sh
python3 scripts/guide_trial.py trial.json result.json --exclude candidate.blend
~~~

Omit the exclusion for a new subject. Repeat it for additional withheld assets. The check verifies the rig, drawings, controls digest and captures. At matched head height it averages absolute displacement of both visible edges over rows 6 to 95 percent. Each view has equal weight within its group. Inspect the bands and framing separately. Ears, neck, lighting and segmentation affect these measurements. Repeat with plausible landmark and mask changes.

A regression beyond the allowance in **any** measured view or failure to improve either group mean produces REJECT and exit code 1. Preserve the failed report. REVIEW permits independent inspection only. Treat changes below measurement uncertainty as unresolved. A repeated failed fit calls for a different approach, such as retaining only supported axes, revisiting camera assumptions or replacing the independent base. Never optimise to a score on already inspected drawings and claim it as a fresh test.

## Keep three questions separate

- Does the guide preserve the intended person in the fit and withheld drawings? Check shape, landmark placement, expression, believable rotation and original artwork with fresh critics.
- Does each new drawing follow its own guide? In a scoped experiment change only the guide. Hold the original, neighbouring artwork, instructions and camera constant per side. Measure the output against its assigned guide and a common control. Inspect yaw, far-eye visibility and ear roots. One sample per condition cannot establish repeatability.
- Do the new drawings describe a single skull? Show blinded, counterbalanced pairs at original framing and matched height. Measure [bilateral spans](reconciliation.md#paired-heads). Keep plausible feature asymmetry. A pair can agree on the wrong anatomy. Preserve disagreements between critics.

Retain speculative illustrations for diagnosis only. Recheck independent landmarks from another angle before using any revised reference. Every production image still needs the native resolution, coverage, independent reviews and evidence required by the [production contract](production.md).

## Bind an adopted guide

For a fitted head set kind to calibrated in its reconciliation rig entry. Include the following fields alongside source, folder, independent and provenance. Existing unmodified guides default to neutral. Paths in the trial record below are project relative. The prefix maps a view name to its first-pass key, for example head-front via head-. Use an empty prefix for front.

~~~json
{
  "kind":"calibrated",
  "trial":{
    "revision":"guide-01","config":"test/trial.json","report":"test/result.json",
    "stock_source":"stock.blend","prefix":"head-","review":"review/volume.md",
    "landmarks":"Front spacing and left depth, eyelids held back",
    "uncertainty":"Jaw tested against alternate chin rows and pitch",
    "retest":"Checked opposite profile and both intermediate turns",
    "verdict":"PASS","blockers":[]
  }
}
~~~

Use PASS only after resolving the visual findings. The reference check recomputes the report, matches the archived drawing for each angle, checks both rig sources and rejects missing, stale, unrelated or failed trials. File checks cannot establish the origin of a derivative or verify that a drawing was genuinely unseen. Record those judgements explicitly.
