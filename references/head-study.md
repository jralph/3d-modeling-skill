# Bare head, eyes and width review

Use this sequence for characters with faces. A bald character only needs bare evidence. A separate hair asset uses its own silhouette and fit review. Keep existing approved images immutable.

## Three reference libraries

Use the original complete portrait as identity authority. For each of front, both 54° views, both profiles and back, derive one bare and one isolated hairstyle image individually from that angle. Reuse any existing approved equivalents. Maintain framing, projection, pose, expression and style. Keep brows and lashes on the bare face. Include bindings, wisps and plait in the hair library. Use consistent contrasting backgrounds. Preserve side conventions.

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

For subjects with face views, add head_library to the reference subject. Supply revision, state (haired or bald), verdict, blockers, report path, front view ID, width_mask path, top, bottom, tolerance, scale and views. Key views by the same IDs as head_review. Use all six head IDs for sheets. Each entry needs source (original image SHA-256), identity and registration notes, bare image path and hair image path if haired. Bald originals can supply their own bare image. Record decisions on inference in the report.

Add bare_review inside the existing grey head_review with revision, verdict, blockers, reviewer, report path, globes, lid_contact, corners and width_finding notes, capture (SHA-256 of the front bare PNG), mask path, measurements (width.json path), heatmap (width.png path) and exceptions for outlying bands. Document why each accepted exception is harmless. The gate replays the width calculation and checks the heatmap. The reviewer verifies mask provenance, camera registration, temporal order and actual contact. Only PASS with no blockers advances. See tests/test_head_width.py in the repository for a compact fixture.

## Standalone eye library

Before fitting, extract lossless pixel crops directly from the complete original portraits. Keep a front pair for spacing and separate image-left and image-right orbits. Include the entire brow, tear duct, both corners, lid margins and upper cheek. Repeat for both 54° views and both profiles, retaining the visible near eye and any usable far-eye context. Mark occlusions. The rear carries no eye target. Never mirror one eye to invent the other. Higher-resolution generated eye designs are optional secondary studies. Register and reject identity drift against the original crops. Hidden globe surfaces are anatomical hypotheses.

At grey review repeat the crops on the bare render. Render globes and lids alone under the same camera, then inspect their contact with a vertical cross-section through each globe. Check gaze, aperture, thickness, placement of the upper peak and corner continuity both alone and in the face. A floating assembly can look correct in isolation. Check the fitted face before acceptance.

Add an eyes map to both head_library and head_review.bare_review keyed by face_views (the five facial sheet angles plus any extra declared facial views). Each entry has finding, verdict and crop objects. Front requires pair, image_left and image_right. Other angles require visible, or an occluded reason when no eye can be seen. Each crop stores image and box [x,y,width,height] in original pixels from top left. Export lossless RGB PNGs without resampling. Each visible grey entry also requires isolated (full-frame assembly PNG) and camera (JSON). Set eye_section on bare_review to the section evidence path. The gate checks correspondence. Review framing and geometry visually.

Apply the [portrait protocol](portrait.md) to facial subjects from reference capture through grey review.
