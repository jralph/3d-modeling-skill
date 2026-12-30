# Portrait reconstruction and recognition

Extend the [head study](head-study.md). Keep the original full portraits, bare studies and separate hair studies. Apply this to facial subjects in the reference and grey gates. A partial study may stop with a documented rejection.

## Reference work before geometry

Use the same unmodified originals as eye review. Generate fresh native nose and mouth studies for the front, each 35°, 54° and 72° angle and each profile. Include bridge, tip, wings and base, and both mouth corners, philtrum and chin break where visible. Capture both ears independently. Identify anatomical left and right on the subject. Use the bare source when covered. Include both profile and oblique attachment views, lobe and upper helix. Inspect the back for insertion. Record each occlusion. Never mirror an ear. Generate only missing evidence, bind to the original identity and mark inferred shapes.

Draw named plane polygons over the visible forehead, orbital bowls, nasal bridge, malar turn, muzzle, jaw and chin. Anchor relative depths using matched landmarks in calibrated views or silhouette and section constraints. Inconsistencies require a confidence note and owner view. Colour boundaries and painted highlights alone are weak shape cues. Never transfer inferred normal noise directly to mesh displacement.

Run `python3 scripts/portrait_targets.py study.json targets` for each head angle. Append `--verify` to replay. The JSON object has image (relative to the configuration), anchors (triples of x, y, relative camera depth towards the viewer, in pixel-equivalent units), range (two fixed depth limits), confidence (uncertainty and basis), planes (region name to ordered pixel polygon), and rays for hair. Image coordinates start at top left. Depth is linearly interpolated within the anchor hull. The normal map uses x right, y up and z towards the camera. Black outside support denotes unknown. Do not compare its encoding to renderer normals until conventions match. Review depth order, slope signs and plane turns against actual sections before modelling and after each major edit. Reject distorted camera registration before blaming geometry.

## Projected hair thickness

Register bare and fitted contours on the same pose, origin and scale without rescaling to the hairstyle. Trace distances from a fixed cranial centre along matching angles. Use clockwise degrees from up. Put [degrees, bare radius, haired radius] triples in rays. Cover both temples, parting, crown, sides, rear bulk and nape where visible. Exclude separate wisps, braid and ties from the main envelope and compare those independently. Record occlusion and uncertainty. Compare signed extensions in every view. A projected envelope is not a volumetric measurement. Confirm depth in the other views and test root contact. Never enlarge the skull to fill hair.

## Construction and review

Use 3d-facial-sculpting for the connected surface. Carry the plane design and region-specific facet scale through the first blockout. Save this evidence before detail. Check smooth and intended shading together. Inspect the bare head before constructing hair, and the assembled head again afterwards.

For a mouth that should read as closed, inspect both corners and the centre in section. Use the optional [fold visibility check](fold-visibility.md) to find gaps exposed by separating overlapping surfaces. Verify the same cuts after shaping the lip profile.

Use a fresh reviewer where available. Initially show only the original and current matched images, with no previous iteration, metrics or modeller commentary. Ask whether the same identity is recognisable from each view, and require a specific verdict and differences. Record the result before revealing technical measurements. Give the technical reviewer the sources, sections, camera checks, local errors, surface diagnostics and numerical evidence. Either rejection blocks advancement. If independent review is unavailable, record the limitation and a separate self-review as provisional. Never invent reviewer identities. Fix the cause, recapture the affected and adjacent angles and repeat both reviews. Two ineffective attempts require a change in technique.

## Required ledger

Add portrait with revision, verdict, blockers and views to the reference and grey subject rows. Use face view keys and include head-back for sheets. Every angle contains nose, mouth, left_ear and right_ear. Each holds a [native generation or direct camera record](construction.md#ledger-update) with optional bare set true for the bare anchor, or occluded with an explicit reason. Supply both ears somewhere in the set. On the front both nose and mouth are mandatory.

Reference angles also contain config and bundle paths plus registration notes. The front uses plane names containing forehead, orbit, cheek, muzzle, jaw and chin. Use image paths relative to the configuration and evidence paths relative to the project. Grey angles contain depth, normals and planes findings. For haired subjects set portrait.reference_configs to the original configuration paths by view. Save angles, bare_radii, fitted_radii, delta (fitted minus bare extension minus reference extension, rounded to three decimals) and hair_finding per angle. Radii must use the same units as the source.

Grey portrait also contains blockout, sections and surface evidence paths and separate likeness and technical records with revision, reviewer, report path, finding, verdict and blockers. Mark likeness.images_only true only after the blinded read. PASS requires a distinct reviewer and report for each. The gate checks file integrity and recomputes evidence. It cannot establish artistic accuracy or reviewer independence by itself.

## Incremental feature work

Establish a full bare skull and neck from the complete turn before judging likeness. Check front, both sides at 35°, 54° and 72°, profiles and back. Record unknown depth instead of inventing a hidden contour. Keep the globes in the working assembly while checking the empty sockets separately. A proxy may support a construction study, never an identity approval.

Choose one anatomical change per repair. Name the failing view, intended visual correction, protected adjacent landmarks and a camera withheld from fitting. Preserve an editable checkpoint. If handing off to a fresh modeller, give them those constraints, the current head and approved views. Keep the blind critic separate from the modeller.

Render the local detail and the whole head again. Check far-eye occlusion after changing the bridge, cheek and philtrum after changing the mouth, and the jaw and temple after adjusting the ear. Compare first against the reference, then against the checkpoint. Revert any regression. If the same failure persists after two ineffective corrections, change the construction method. An attractive isolated patch or a single good camera cannot pass the assembly.
