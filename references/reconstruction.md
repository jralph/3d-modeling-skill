# Spatial reconstruction and exchange

Apply [composition and revision review](composition.md) inside each stage. Read project history first. Preserve the intended composition, identity and construction. Allow explained local variations. Maintain separate decisions for the artwork and the estimated volume.

## Where it belongs

Use the [production contract](production.md) throughout. Every subject requires an assessment inside reference review, after the [per-camera studies](specialists.md#reference-targets). Reuse approved images without regeneration. The original artwork and confirmed measurements govern. A reconstruction is an estimate. The same discipline applies to standalone equipment and each body fit.

1. **Reference.** Record cameras, pose, scale and uncertainty. Separate fitting views from test views. Build only supported representations. Inspect colour and silhouette independently at withheld and intermediate angles. Mark usable regions and exclusions. Freeze the inputs, output report and decision. No production UVs, surface painting or reduction here.
2. **Grey.** Consult approved target regions at blockout, primary forms and styled grey. Check cross-sections and contacts. Compare the actual exported master using the frozen transform. Keep all eleven native passes, relative maps, facet and face evidence. Revisit registration for systematic shifts. Reopen reference review to change an approved target.
3. **Textured.** Compare the finished assembly against the original images. Check recovered appearance under moving light. Retain direct visual checks for paint, shadows and missing surfaces. Derive requested full-resolution exports from the approved source and verify them in the destination application.
4. **LOD.** Only after the textured assembly passes, evaluate reduction, grid coarsening or splat pruning. Test adjacent transitions, contacts and motion. Record output size and runtime separately for each representation.

A standalone analysis or conversion can stop at its requested scope. It confers no stage approval. When a user requests a specific deliverable, an unsupported method or failed export remains outstanding even if another representation passes.

## Optional comparisons

[Use masks, calibrated views and surface reprojection](reference-comparison.md) to compare a fixed guide, a single-view prediction or a multi-view prediction. If Pixal3D or SAM is already available, mention it as an option. These studies are supplemental. No extra record, software installation or local handoff is needed by the stage checker. Keep the standard assessment below.

## Reference ledger

Add reconstruction_assessment to each reference.json subject. All paths below are relative to the project unless stated otherwise. Keep the textured reconstruction field for the separate independent likeness review. This is an example of a rejected proxy that may still inform investigation.

```json
{
  "mode":"diagnostic",
  "registration":"Nominal level cameras, crown to floor scale, front centre verified",
  "coverage":"Five fitted views and a separate profile. Elevated views used only in 2D.",
  "decision":"Use the approved illustrations for construction",
  "config":"base/cameras.json",
  "bundle":"base/target",
  "report":"base/assessment.md",
  "holdout_review":"Outline is plausible. The arm merges with the torso.",
  "uncertainty":"Hidden skin, braid and eyelids lack independent support",
  "verdict":"REJECT",
  "blockers":["Duplicated arm contour"]
}
```

- **2d-only** requires registration, coverage, decision, report and reason. Use when evidence or resources cannot support a meaningful volume. Explicitly record excluded cameras and unresolved depth. Do not use to bypass an explicitly requested reconstruction.
- **diagnostic** requires the illustrated fields and a failed proxy with identified blockers. The original views must independently suffice before proceeding. Never treat excluded surfaces as approved.
- **target** requires the same fields with PASS and empty blockers, a verified bundle and an explicit list of supported regions in the written review. Require a grey volume_review. Reject holes, fused layers, implausible anatomy or disputed cameras in the proposed region. No global metric grants approval.

The bundled checker understands the CPU bundle below. Keep neural or external experiments in evidence with software, settings and reimport results. They need an adapter to become a checked target. Do not mislabel them as bundled outputs. The checker verifies recorded files, not the honesty of a split, numeric quality or the order of creation.

## Camera manifest

Use at least two nonparallel fit directions and one separate holdout. Use each image and outline from its frozen 2D target. Paths inside cameras.json resolve relative to that file. Example for three registered 540 × 720 PNGs in metres, including arbitrary example values to replace.

```json
{
  "units":"m","spacing":0.009,
  "bounds":[[-0.55,-0.10,-0.45],[0.55,1.90,0.45]],
  "views":{
    "full-front":{"image":"front.png","mask":"front-mask.png","centre_px":[270,680],"pixels_per_unit":360,"yaw":0,"role":"fit"},
    "full-left":{"image":"left.png","mask":"left-mask.png","centre_px":[270,680],"pixels_per_unit":360,"yaw":-90,"role":"fit"},
    "full-right54":{"image":"test.png","mask":"test-mask.png","centre_px":[270,680],"pixels_per_unit":360,"yaw":54,"role":"holdout"}
  }
}
```

The CPU tool supports level orthographic views. X increases to image right in front view, Y upwards and Z towards the front camera. Negative yaw looks from positive X. centre_px locates the world origin in image coordinates, measured from the top left. Use white foreground masks. Cross-check crown, floor, hip, neck and shoulders or object landmarks against the same pivot. Record calibration assumptions. A different crop needs its own scale and offset. Perspective, foreshortening and pose changes can invalidate an intersection. Never insert unregistered close-ups or tilted views as level cameras. Include all required views in the normal 2D review.

## Build and inspect

From the tool root with requirements installed, choose new output directories for every run.

```sh
python3 scripts/reconstruct.py build PROJECT/base/cameras.json PROJECT/base/target
python3 scripts/reconstruct.py review PROJECT/base/target PROJECT/base/master.obj PROJECT/base/volume
```

The build uses only fit views for geometry and colour. It intersects mask projections and applies a sampled Euclidean distance transform with a half-cell correction. Keep padding on all sides. The safety limit is 16 million samples. Dense grids, many triangles and large footprints can still require substantial memory. Use a coarser diagnostic first. Validate convergence and critical gaps separately.

| Output | Interpretation |
| --- | --- |
| field.npz | NumPy distance[x,y,z], origin, scalar spacing and units. Sample i lies at origin + i × spacing. Negative inside, positive outside. |
| surface.obj | Zero contour via marching tetrahedra. Triangulated, Y up, no rig or materials. Check disconnected pieces even when every edge has two faces. |
| gaussians.ply | Binary little-endian degree-zero isotropic 3D Gaussian splats. RGB is encoded as SH DC. Scale is logarithmic, opacity is a logit, quaternion is WXYZ. No neural training. |
| VIEW-splat.png | Reimported PLY rendered front to back with opacity 0.8 and a three-sigma cutoff. Unobserved samples default to neutral grey. |
| VIEW-overlap.png | Green shared silhouette, red excess projection, blue missing coverage, black background. |
| support.ply and support.npz | Surface vertices coloured grey for unsupported or contradicted by a held-out silhouette, amber for one visible fitting view, teal for two or more. A support count is a heuristic. |
| report.json | Input and output hashes, fit roles, silhouette IoU at half opacity, RGB mean absolute error on shared foreground in 0–255 values, unsupported fraction, mesh and conversion checks. |

Inspect disconnected components, axis swaps and foreground clipping. The visual hull cannot determine concealed hollows. Painted detail, shadows, shared mask errors and opposite cameras may give false confidence. A held-out silhouette can invalidate support. It never changes fitted geometry or colour. If tuning uses a validation result, reserve another untouched camera for a final independent test or label the result exploratory.

## Grey ledger

Supply a positively indexed, triangulated OBJ in the recorded world frame. For target mode add volume_review to the grey subject. Diagnostic mode may include the same record documenting the limits of the comparison. Its verdict concerns the current model review. Never promote a rejected proxy implicitly.

```json
{"bundle":"base/volume","revision":"r7","report":"base/spatial-review.md","observation":"Confirmed shoulder profile against both 54° views. Excluded masked recesses.","verdict":"PASS","blockers":[]}
```

Open distance.ply, normal_deg.ply and curvature_proxy.ply with vertex colours. Use samples.npz for exact arrays and masks in OBJ vertex order. Grey means excluded. The nearest target sample must have multiple visible fit views and no holdout conflict. Distance is signed in scene units. Green indicates near zero, warm colours positive and blue to purple negative. Colour saturates at five cells. A negative value may be an intended concavity. Points outside the grid are invalid.

Normal and curvature comparisons additionally require a valid normal within three cells of the boundary. Normal error measures the angle to a smoothed field gradient and saturates at 90 degrees. The signed curvature proxy subtracts field normal divergence from a mesh one-ring normal-change estimate, in inverse scene units. Sampling scales differ, so inspect these flags against actual sections and the [facet evidence](specialists.md#facet-distribution). The 95th percentiles are vertex-weighted. Hidden shells and uneven topology can dominate. Repeat the reverse silhouette check for missing parts. Neither proximity nor colour alone establishes accuracy.

## Conversion and delivery

```sh
python3 scripts/convert_volume.py mesh-to-sdf closed.obj derived --spacing 0.005 --units m
python3 scripts/convert_volume.py sdf-to-mesh derived/field.npz extracted
python3 scripts/convert_volume.py splat-to-points PROJECT/base/target/gaussians.ply preview
```

The mesh converter requires a closed, consistently wound triangulation and uses ray parity along X. Check self-intersections, coincident faces and nested shells manually. It rejects ambiguous odd counts and reports sampled residuals. SDF extraction expects the above NPZ convention, padded boundaries and no samples exactly at zero. Re-sample a source field onto an offset grid if necessary. Splat conversion accepts only the writer's exact schema. The point preview loses extent, opacity and blending. A surface cannot be recovered from centres alone.

Requested deliverables may include OBJ, a sampled SDF, a Gaussian PLY or a combination. Include the units, revision, bounds, uncertainty, software, intended loader, verification results and known losses. Keep reference-derived and final master exports in separate folders. An untrained projected splat may be useful as a standalone visual study. Only call a deliverable production-ready after testing it against the intended renderer, distance queries or actual game pipeline.
