# Specialist routing and review

For animals and monsters use [creature modelling](creatures.md). For living forms apply [regional fitting, sculpting and evidence checks](sculpt-and-measure.md). All multi-part or moving builds require a revision-bound [component index](assembly-index.md) at grey and textured review. Declare moving subjects and creatures at planning. Apply these checks alongside the existing stage evidence.

The [coordinator](production.md) owns stage transitions. Specialists contribute to one revision, one set of cameras and one ledger. Work may start with any entry point. Read relevant peers from the suite or the installed references/modules directory. Do not start nested production pipelines. A body, garment and fastener each need a component verdict, even when one agent creates all three.

Apply [composition and revision review](composition.md) inside each stage. Read project history first. Preserve the intended composition, identity and construction. Allow explained local variations. Maintain separate decisions for the artwork and the estimated volume.

## Dispatch by component

| Component | Lead | Additional guidance |
| --- | --- | --- |
| Character, likeness, assembly | character-modeling | 3d-facial-modeling, 3d-body-modeling, 3d-hair-modeling |
| Cage, folds or sculpt levels | 3d-subdivision-modeling | 3d-retopology for animated loops and directed recovery |
| New topology on a retained surface | 3d-retopology | 3d-articulation-review for transfer in motion |
| Engineered shell or fabricated armour | 3d-hard-surface-modeling | 3d-component-modeling for fittings and supports |
| Reusable part or attachment | 3d-component-modeling | 3d-assembly-review for host and assembly |
| Hinge, linkage or moving group | 3d-mechanical-assembly | 3d-assembly-review for clearance through travel |
| Creature armour | creature-modeling | 3d-exoskeleton for natural plates, equipment-modeling for removable gear fitted to named hosts |
| Base garments, outfits and armour | 3d-clothing-modeling | equipment-modeling coordinates detachable pieces and male and female fits |
| Prop, staff, tool or accessory | 3d-item-modeling | equipment-modeling for worn and carried states |
| Draped fabric or lining | 3d-cloth | folds, seam and collision checks |
| Shaped hides, boots and straps | 3d-leather | closures, layers and flex zones |
| Plates, hinges, buckles or settings | 3d-metal | edges, joints and travel |
| Handle, carving or branch | 3d-wood | growth, cut direction and sockets |

Select by physical behaviour. A corset can require cloth lining, leather panels and metal closures. A staff can require wood, leather and metal. Start material construction during grey. Reserve texture maps, UV finish, production materials and baking for the textured stage. Apply the selected visual style throughout. Return the component revision, marked comparisons, failed observations, repair, affected neighbours and retest to the lead. Check contacts again on the assembled grey model and on the textured assembly before LOD.

## Reference targets

As soon as a reference is available, preserve the original, establish camera, pose and crop, and create a foreground mask. White is subject, black is background. Inspect fine silhouettes, openings and occlusion by hand. Generate a target per view including every equipment variant and every reused image. This happens inside reference review, before geometry. Diagnostic overlays stay separate from sheet artwork.

Create a directory T for one view and put target.json inside it. Input paths resolve from T. The image must match the planned reference PNG. Use registered pixels with origin at top left. Choose boxes for the entire subject and distinctive local forms. Use exclusive right and bottom bounds. Here is a non-facial view.

```json
{"reference":"../../reference/torso-front.png","mask":"outline.png","regions":{"whole":[0,0,540,720],"clasp":[220,130,310,248]}}
```

For facial views add a face object using the [facial schema](#facial-evidence) below. Store **only one [x,y] reference point** per name at this stage. Keep scale_px and hidden. For instance the paired hairline example becomes [180,60]. Review both sides where visible. A missing model is expected at this stage.

```sh
python3 scripts/form_review.py target "$T"
```

Inspect the following in T/target with the original beside them.

- study.png locates regions and cyan facial anchors. edges.png marks the silhouette white, sharper interior edges gold and softer ones cyan.
- density.png maps local projected boundary density. Brighter areas have more edge evidence. Use report.json for regional orientation, angular spread, estimated enclosed area and transition rates.
- straight.png, vertical.png, horizontal.png, grid.png and repetition.png use the same scanner as grey review. Bright means stronger support for the pattern. The longest side is capped at 720 pixels for these five maps. Other maps use source dimensions.
- These maps describe visible evidence. Deviation, real surface normals, depth, topology and curvature require further evidence. Do not synthesise a model to fill missing data or treat a painted shadow as a structural target.

Trace key edges across views and annotate expected geometry, shading, finish, quiet regions and uncertainty in form_study. Resolve contradictory landmarks or crops before freezing the set. Give the modeller the maps alongside the artwork. At blockout compare silhouette and anchor positions, at primary forms compare plane direction, then check secondary edge density and transition hardness. Repeat as soon as a feature changes. Check the complete model again at the formal review.

In each reference.json subject add a targets dictionary mapping every camera ID to its project-relative T directory, for example `"targets":{"torso-front":"base/targets/torso-front"}` expanded to all cameras. Include form_study and supporting evidence. The checker recomputes all target maps and seals the inputs with reference approval. Reuse the exact reference and mask with compare.py for grey and textured reviews. Copy regions unchanged to distribution.json and append model coordinates to the locked facial points for face.json. At comparison time statistics use the common interior, so coverage can differ from the standalone target. Inspect the silhouette separately. Correct a bad target through a new reference revision and revalidate affected work. Never move an anchor to accommodate the model.

## Ordered evidence

On each grey subject record surface.structure as PASS for coherent anatomy or construction and surface.topology as PASS for sound mesh structure. Do not ask an unstyled smooth render to match a faceted reference. Keep its editable source separate from the smooth shading diagnostic on the styled mesh. Foundation review checks support, proportion and placement. Only the fully styled grey master receives the 1:1 appearance verdict. A failed style review can reopen the foundation.

For high-res-low-poly, set foundation_source to the editable foundation file. Include style_steps in this order.

1. foundation
2. primary_planes
3. secondary_planes
4. shading
5. styled_grey

For full character states and nominated posture subjects, follow the [posture protocol](posture.md) after the rough skull and before forehead_sockets. Record the returned posture_seal on the forehead_sockets step. Recheck at grey completion.

For faces use face_steps in the following order. Apply style while constructing each feature. Final artistic treatment refines and rechecks the assembled head. The two sequences overlap within grey.

1. skull
2. forehead_sockets
3. cheek_jaw
4. eyes
5. lids
6. nose_mouth
7. brows_hairline
8. identity
9. artistic_treatment

Each array contains review objects shaped like this example. Use the actual subject revision. Keep chronological captures and reasons for rejections in the report. An ordered array checks recorded coverage, not the real time at which an operation ran.

```json
{"step":"primary_planes","revision":"r3","verdict":"PASS","blockers":[],"observation":"The orbital rim turns into a broad cheek plane in both 54° views.","report":"base/planes-review.md"}
```

## Facial evidence

List the component as face for a modelled face. Face, head or facial tokens automatically trigger the portrait checks. For generic assets with a named face the default is all views. Set face_views in scope.json to map subject IDs to applicable view IDs for unusual names or custom views. Sheet faces always require head-front, head-left35, head-right35, head-left54, head-right54, head-left72, head-right72, head-left and head-right. Do not tag a helmet alone as a head. For a fully concealed equipped head provide a matched unobstructed inspection of the same component or keep the review blocked. Never invent hidden landmarks.

For each checked grey view use its existing registered comparison folder D. Save D/face.json as below. Name left and right consistently by anatomical side. Add as many suffixed coordinates as needed to trace both lid margins, brow peaks, forehead widths and temple contours. Each pair is [reference, model] in registered top-left pixel coordinates. Use a fixed reference scale per camera such as visible hairline to chin height. Explain scale, uncertainty and pose in the report. Annotate every visible family. Use hidden only with a concrete occlusion reason. Missing features on the model are failures. Never label them as occluded to obtain a pass.

```json
{
  "scale_px": 230,
  "points": {
    "hairline.centre":[[180,60],[180,62]],
    "forehead.left":[[235,96],[236,97]],
    "temple.left":[[242,120],[240,123]],
    "brow.left":[[226,121],[226,125]],
    "inner_eye.left":[[198,143],[199,141]],
    "outer_eye.left":[[231,141],[232,143]],
    "upper_lid.left":[[215,136],[214,138]],
    "lower_lid.left":[[215,148],[214,149]],
    "cheek.left":[[231,165],[229,161]],
    "nose.tip":[[180,176],[181,177]],
    "mouth.left":[[205,205],[208,203]],
    "jaw.left":[[222,222],[218,219]],
    "chin.tip":[[180,245],[181,246]]
  },
  "hidden": {}
}
```

Run `python3 scripts/form_review.py face "$D"`. In D/face, landmarks.png connects cyan reference markers to magenta model markers. displacement.png shows local heat around sampled points. White begins at 10% of scale_px. Black space between points does not establish agreement. Inspect report.json for signed model-minus-reference components and distances. If several offsets share direction and magnitude, verify camera, pose and crop against independent anchors before sculpting. Do not recenter individual features. Verify temple depth using a profile, overhead view or actual sections. A single portrait cannot measure depth. Record the verdict in surface.views[view].face and repeat checks after any affected edit.

## Facet distribution

For every high-res-low-poly grey view copy the locked regions into D/distribution.json. Include the whole subject and smaller named areas to avoid hiding local failures. Boxes are [left, top, right, bottom] with exclusive right and bottom. Use the actual dimensions.

```json
{"regions":{"portrait":[0,0,540,720],"forehead":[220,145,315,193],"cheek":[309,237,352,286]}}
```

Run `python3 scripts/form_review.py distribution "$D"`. Inspect D/distribution/distribution.png alongside reference-edges.png and model-edges.png. Red suggests excess boundary density, blue a deficit, amber an orientation or hardness discrepancy, green local agreement, grey weak evidence or unmatched coverage and black background. The two edge maps use gold for sharper edges and cyan for softer ones.

The tool detects luminance ridges at matched scale within the shared subject masks. It compares local density, undirected edge orientation, angular spread and the balance of sharp and gradual changes. report.json includes projected enclosed patch size in square pixels, patch counts and hard and soft ridge pixel rates per 10,000 interior pixels. A missing size or orientation estimate means insufficient closed boundaries or directional evidence. These are image proxies. Contrast, seams, occlusion and painted accents can dominate them. They cannot infer physical facet areas or mesh dihedral angles.

Check the suspected regions against normals, wireframe, MatCap, moving highlights and the [mesh facet labels](stages.md#facet-comparison). Preserve designed quiet areas. Record the adjudication in surface.views[view].distribution. Use the same camera and crop for retests. Keep original reports. A changed annotation, image or map requires fresh output in a new revision. The checker regenerates and compares reports and map pixels. No automatic brightness threshold determines acceptance.

Apply the [geometry fitting and head evidence rules](shape-fitting.md) at grey review. Keep composition locked through fitting. Separate skull, hair and assembly findings. Reject regressions even when average landmark error falls.

For facial work apply the [head study protocol](head-study.md) at both reference and grey review. Lock reference evidence before modelling. Require a bare head verdict before fitting hair.

Apply the [portrait protocol](portrait.md) to facial subjects from reference capture through grey review.
