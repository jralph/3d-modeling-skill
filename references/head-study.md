# Bare head, eyes and width review

When the same head reads differently across angles, [compare the vault, rear depth and eye line](cranial-study.md) with the shoulders fixed.

For a receding chin, abrupt throat or uncertain ear position, [isolate the lower face](lower-face.md). Recheck the jaw plane, underside and attachment separately.

Use this sequence for characters with faces. A bald character only needs bare evidence. A separate hair asset uses its own silhouette and fit review. Keep existing approved images immutable.

For humanoids [check the skull against the shoulders](posture.md) before refining the face. Keep the fixed world scale and level profiles alongside the height-matched width and bilateral checks.

## Three reference libraries

Use the original complete portrait as identity authority. For each of front, both sides at 35°, 54° and 72°, both profiles and back, derive one bare and one isolated hairstyle image individually from that angle. Reuse any existing approved equivalents. Maintain framing, projection, pose, expression and style. Keep brows and lashes on the bare face. Include bindings, wisps and plait in the hair library. Use consistent contrasting backgrounds. Preserve side conventions.

Perform the [bilateral outline check](reconciliation.md#paired-heads) on the bare references and grey head. Assess vault and jaw across neighbouring angles. Keep natural asymmetry in the expression and anatomy.

Register on stable visible landmarks. Check brow spacing, lid corners, nose, jaw, mouth and ear height, then trace hair roots, plait side, parting and tie. Log translation, uniform scale and residuals. Reject flipped locks, changed face proportions, invented accessories and inconsistent orientation for the affected use. Redo the failed view or restrict its role to a documented observation. Never fit an invented hidden surface as if measured. Keep inferred anatomy separate in splat, SDF and mesh targets. If an image cannot be obtained, log the missing evidence. Do not label a model render as a reference.

## Bare geometry first

1. Lock camera scale and head pose. Build the vault, sockets, zygoma, jaw, ears and neck without scalp hair. Compare the original and bare art before narrowing a face. Separate ear protrusion from cheek width.
2. Position full eye globes using both profiles and obliques. Record centres, radii, gaze and orbit depth. Form the upper and lower lids over the curved globe. Give the margins thickness, offset the upper peak and lower trough, and join the canthi to the socket. Blend into the brow and cheek. Reject stuck-on patches, continuous tubular rims, floating corners, pinching and exposed globe beyond the aperture. Inspect a section and a grazing light. Check closure if rigged. For a different anatomical design record the equivalent eye structure.
3. Review every angle bare. Check aperture, expression, profile depth and width heatmap independently. Retest adjacent regions after changes. After two failed corrections change the construction method. Reject a visually worse result even when the mean decreases.
4. Record an independent bare verdict before constructing or refitting hair. A failed bare study can display the old hair for diagnosis only. Reopen the bare verdict for skull or eye edits. After passing, build isolated hair and review it against the hair library, then compare fitted captures to the originals. Keep the stage grey until all three reviews pass.

## Width profile

Make two aligned, binary greyscale PNG masks of the isolated craniofacial contour. Exclude ears, scalp hair, shoulders and neck. Use an orthographic head render or projected triangles. Preserve the original trace and camera. Declare a common row interval covering crown to chin and log unmatched endpoints separately. Fix tolerance and heat range before testing. Record visible and inferred boundaries. Never centre each row independently for an asymmetry check.

```sh
python3 scripts/head_width.py ref.png model.png diagnostic --top 66 --bottom 378 --tolerance 8 --scale 25
```

Example pixel settings only. Top is inclusive and bottom exclusive. Width is the inclusive span between extreme foreground pixels. Inspect signed left and right extensions separately. Warm means excess, cool means deficit and brighter means larger displacement up to scale. Equal widths can conceal translation. Check the JSON row values, area of each band and extremes. Confirm against profile depth. Revise the local cause and protect eye spacing. Do not scale the entire head to match one band.

## Evidence required by gate.py

For subjects with face views, add head_library to the reference subject. Supply revision, state (haired or bald), verdict, blockers, report path, front view ID, width_mask path, top, bottom, tolerance, scale and views. Key views by the same IDs as head_review. Use all ten head IDs for sheets. Each entry needs source (original image SHA-256), identity and registration notes, bare image path and hair image path if haired. Bald originals can supply their own bare image. Record decisions on inference in the report.

Add bare_review inside the existing grey head_review with revision, verdict, blockers, reviewer, report path, globes, lid_contact, corners and width_finding notes, capture (SHA-256 of the front bare PNG), mask path, measurements (width.json path), heatmap (width.png path) and exceptions for outlying bands. Document why each accepted exception is harmless. The gate replays the width calculation and checks the heatmap. The reviewer verifies mask provenance, camera registration, temporal order and actual contact. Only PASS with no blockers advances. See tests/test_head_width.py in the repository for a compact fixture.

## Standalone eye library

Before fitting, generate new high-resolution studies registered to the original portraits. Keep a front pair for spacing and separate image-left and image-right orbits. Include the entire brow, tear duct, both corners, lid margins and upper cheek. Repeat for both sides at 35°, 54° and 72° and both profiles, retaining the visible near eye and any usable far-eye context. Mark occlusions. The rear carries no eye target. Never mirror one eye to invent the other. Reject identity drift against the original portrait. Hidden globe surfaces are anatomical hypotheses.

At grey review capture the independent detail series from the bare model. Render globes and lids alone under the same camera, then inspect their contact with a vertical cross-section through each globe. Check gaze, aperture, thickness, placement of the upper peak and corner continuity both alone and in the face. A floating assembly can look correct in isolation. Check the fitted face before acceptance.

Add an eyes map to both head_library and head_review.bare_review keyed by face_views (the nine facial sheet angles plus any extra declared facial views). Each entry has finding, verdict and independent study objects. Front requires pair, image_left and image_right. Other angles require visible, or an occluded reason when no eye can be seen. Use the [native reference and camera records](construction.md#ledger-update). Each visible grey entry also requires isolated (full-frame assembly PNG) and camera (JSON). Set eye_section on bare_review to the section evidence path. The gate checks correspondence. Review framing and geometry visually.

Apply the [portrait protocol](portrait.md) to facial subjects from reference capture through grey review.

## Measured eye integrity

For a face with paired rigid eyes, supply `eye_rigidity` on the grey `head_review.bare_review`. This is independent of how the character was built. Capture all corresponding globe and rigid iris vertices **before fitting** and again on the evaluated fitted head. Preserve part order, vertex order, modifiers and fixed scene units. Use the same topology. Verify the source in the authoring file and retain its identifier in the review. Sample all exercised gaze, blink, jaw and restore states too. A static study only proves the sampled states.

The following runs in Blender with the suite's scripts directory on the Python path. Supply actual objects and execute the edit between calls.

```python
import numpy as np
from eye_rigidity import sample
states, left, right = [], [], []
def snapshot(name):
    states.append(name)
    left.append(sample(left_globe, left_iris))
    right.append(sample(right_globe, right_iris))

snapshot('source')
# Fit the head, then evaluate the fitted neutral pose.
snapshot('fitted')
# Use snapshot('gaze-left') and other distinct labels after each pose change.
np.savez('eyes.npz', states=states, left=np.stack(left), right=np.stack(right))
```

For other tools supply equivalent world millimetre XYZ arrays shaped (states, vertices, 3) with one full assembly per side and non-pickled string labels. Split combined eye objects using fixed indices from the source. Use a stable tessellation and at least twelve spatially distributed vertices per side. Verify units separately. Run from the suite root with paths to your project.

```sh
python3 scripts/eye_rigidity.py project/eyes.npz project/eyes.json --revision g1 --capture project/front.png
```

```json
{"eye_rigidity":{"mode":"rigid","samples":"eyes.npz","report":"eyes.json"}}
```

The check removes only rotation and translation per eye. It rejects RMS above 0.05 mm or any residual above 0.15 mm. These are engineering tolerances for millimetre-scale human eyes. The gate recomputes the numbers and checks the sample digest, revision and front capture. An unchanged or displaced rigid eye can still fail gaze, seating, contact, expression or motion. Inspect those independently. Never omit a failed pose from the record.

For genuinely different anatomy, use mode `alternate` with design, equivalent_test, reviewer, revision, capture, evidence path and verdict. Specify the reference-supported design and its equivalent mechanical or anatomical check. Use the current bare capture digest. An ordinary fitted globe must use rigid mode. Missing data, a failed check or a missing rig do not change the anatomical design.
