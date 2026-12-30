# Grey geometry fitting and head evidence

Use 3d-constrained-optimisation after camera and composition review, before texturing or LOD work. Preserve the accepted reference set. Identify the feature, responsible surfaces and protected surroundings. For eyes include lid contact with the globe, aperture and canthus tilt. For the forehead separate cranial slope from the visible hairline. Couple lip corners to cheek support and check neutral expression. Separate large structural rebuilds from small fitted displacements in the record.

## Inputs and replay

Add the subject ID to the scope ledger's `shape_fit` array before fitting. Save a triangulated, evaluated mesh in a fixed coordinate frame. Create a NumPy NPZ containing floating positions (N × 3), zero-based integer triangles (F × 3), modes (K × N × 3 displacement per control unit, in JSON bounds insertion order) and caps (N maximum distances in mesh units). Zero caps lock vertices. All modes must vanish there. Do not reorder keys or vertices.

Use calibrated affine projections with rows for image x and y in pixels per mesh unit, including image-axis sign. Translation cancels in a signed difference of anchor means A minus B. For perspective, use calibrated orthographic evidence or a different projection model. Avoid guessed depth. Mark uncertain labels with measured tolerance bands before solving. Exclude occluded labels. Withhold at least one distinct camera direction from fitting. Report reuse during iteration and reserve fresh views for independent assessment where available.

Minimal executable example using Python with NumPy and SciPy, run in an empty directory.

```python
import json
import numpy as np
p = np.array([[0.,0,0],[10,0,0],[0,10,0]])
m = np.zeros((1,3,3))
m[0,1,0] = 1
np.savez("mesh.npz", positions=p, triangles=[[0,1,2]], modes=m, caps=[0,3,0])
cfg = dict(mesh="mesh.npz", units="mm", bounds={"width":[-3,3]},
    regularisation=0.1, holdout_slack_px=0.1,
    limits=dict(min_edge_ratio=0.6,max_edge_ratio=1.4,min_area_ratio=0.6),
    anchors=dict(A=[1],B=[0]), views={}, observations=[])
for view,role,x,z in [("front","fit",1,0),("angled","test",0.8,0.6)]:
    cfg["views"][view] = dict(role=role,projection=[[x,0,z],[0,1,0]])
    cfg["observations"].append(dict(name=view,view=view,a="A",b="B",
        axis="x",target_px=12*x,tolerance_px=0.1,weight=1))
with open("fit.json","w") as f:
    json.dump(cfg,f)
```

Run `python3 scripts/shape_fit.py fit.json attempt-01` from the suite root with paths adjusted to the files. Use a fresh output directory. The robust objective penalises excess outside the tolerance band and movement relative to control bounds. The solver halves unsafe steps against edge, area, normal direction and displacement limits. REJECT blocks use. REVIEW opens visual inspection. Read report.json for per-label signed distances, mean absolute excess in pixels, bound hits and quality. Inspect individual misses even when the mean improves.

Apply proposal.npz positions only to a matching duplicate. Compare evaluated positions by stable vertex ID in the same frame and document any conversion. Check seams, intersections, shadow breaks, silhouette, straight-line and facet maps, sections and prior accepted regions. Request a fresh reviewer where possible. Preserve inputs, software versions and thread settings for exact numerical replay. Replay validates the proposal. The reviewer must independently confirm its application to the exported asset.

## Grey ledger

All paths are relative to the project. On a successful review store `shape_fit` on the subject row with revision, reviewer, verdict PASS, empty blockers, retest description, report path, evaluated_obj (SHA-256 of surface.obj), config path and bundle directory containing proposal.npz and report.json. A failed attempt belongs in history with evidence and the next correction. Keep the stage rejected while blockers remain.

For a head, face or hair subject declare components explicitly. Use `face_views` in scope for custom portrait IDs. Character sheets require all ten head angles including the back. Capture bare, hair-only and fitted PNGs at identical dimensions, projection, transform, pose, lighting and contrasting background. Disable automatic framing. For an intentionally bald subject omit hair components and use bare alone. Never invent an unoccluded target. Document hidden anatomy as inference. Add an inspection view if a crop hides a required difference.

Store `head_review` on the grey subject with revision, state (`haired` or `bald`), report path, verdict, blockers and views keyed by camera ID. Each view needs a finding, verdict and entries `bare`, `hair`, `fitted` as applicable, each containing image and camera JSON paths. Use the actual grey PNG for the final state. Record defects by state and angle. Only PASS with empty blockers advances. Matching metadata and distinct pixels cannot prove isolation, so inspect all three images.

For facial work apply the [head study protocol](head-study.md) at both reference and grey review. Lock reference evidence before modelling. Require a bare head verdict before fitting hair.
