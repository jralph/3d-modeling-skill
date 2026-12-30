# Head placement before facial detail

Use this check for every base and equipped character in `pose_pairs`. Include a standalone humanoid study with shoulder support by adding its subject ID to `posture_subjects` in `scope.json` and declaring facial views. Equipment alone stays outside this check. A floating head can support a shape comparison, but provides no evidence of posture.

## 1. Set the target during reference review

Keep the original art and identify which front, oblique, side and rear views govern the stance. Mark the bald crown, eye line, ear attachment, chin, neck base and both shoulder landmarks. Record hidden points and confidence. A tall collar hides neck length. Hair adds height above the skull. A turned torso or head tilt can move the jaw relative to one shoulder. Use the [spatial guide](calibrated-guides.md) to test these interpretations. Keep the art and guide separate.

Record `subjects[ID].posture` in `reference.json` with the same `revision` as the subject, `verdict`, `blockers`, a project-relative `report` file and substantive notes for `authority`, `camera`, `shoulders`, `neck`, `crown`, `forward` and `uncertainty`. Identify which differences permit a range and which invalidate a target. Only a reviewed PASS with no blockers can advance. A guide-only experiment remains a study.

## 2. Isolate placement at the rough skull

After the full reference library passes, build the rough head with neck and shoulder support. Keep the eye centres and jaw readable. Include the upper torso. Keep the neutral pose, lights, framing, world scale, background, frame and orbit pivot fixed. Use all ten level angles, including both exact profiles and the 35°, 54° and 72° pairs. Check both sides separately. A height-matched crop can conceal a longer neck or skull.

| Question | Change one variable | Look for |
| --- | --- | --- |
| Is projection responsible? | Vary camera pitch on a duplicate, then restore the level camera | Changes in visible jaw, eye level and apparent neck length |
| Is the head too far forward? | Move the whole head along world Y | Ear and chin relative to the shoulder midpoint in each profile |
| Does the neck look too long? | Move the head vertically with a smooth neck transition | Jaw clearance, nape, clavicle line and loss of throat volume |
| Is the vault too tall? | Compare crown to mean eye height and eye height to chin | A true internal proportion difference across views |
| Does the costume change the reading? | Toggle the same collar and hair on the same pose | Occlusion versus actual contact or silhouette errors |

Preserve the head, ears, jaw and both eyes as one rigid region during placement trials. Keep both shoulder anchors fixed. Inspect the transition for stretched or inverted faces. Try combined offsets only after each individual trial. A higher or lower crown with unchanged crown-to-eye distance is evidence of movement. Check actual shape separately before reshaping the vault. Never copy example dimensions into a character brief.

## 3. Capture and measure

Use a front camera at negative Y looking towards the pivot. Use +Z up and +X towards the character's left. Use an upright, centred orthographic camera, automatic sensor fit, square pixels and an uncropped render. Save each state as a separate Blender file. No post-render fitting, cropping, warping or compositor transforms. Use a contrasting background.

Map each label to a visible mesh object's name and a zero-based **evaluated** vertex index. Choose comparable anatomical sites, including left and right acromion landmarks or documented substitutes. Check the actual coordinates in Blender, including any occluded points. The following example assumes metres. Replace the object names, IDs and unit conversion for the actual scene.

```json
{
  "mm_per_unit": 1000,
  "vertices": {
    "crown": ["Head", 0], "chin": ["Head", 1], "nose": ["Head", 2],
    "eye_l": ["Head", 3], "eye_r": ["Head", 4],
    "ear_l": ["Head", 5], "ear_r": ["Head", 6],
    "shoulder_l": ["Body", 7], "shoulder_r": ["Body", 8]
  }
}
```

From the repository root, with the example map and Blender files under `project/placement/`, capture two fresh folders.

```sh
for state in start chosen
do
  blender -b -Y "project/placement/$state.blend" --python-exit-code 1 \
    -P scripts/blender_reference_guides.py -- "project/placement/$state" \
    --source "Grey skull study $state" --pivot 0 0 0 --posture project/placement/map.json
done
python scripts/posture.py project/placement/trial.json project/placement/result.json
```

Use the actual pivot in scene units. Paths inside `trial.json` are relative to its directory and must stay within it. The following is an example of a planned backward and downward translation. Use a zero vector and the same capture on both sides when preserving the initial position.

```json
{
  "revision": "grey-01",
  "before": {"mapping": "map.json", "source": "start.blend", "folder": "start"},
  "after": {"mapping": "map.json", "source": "chosen.blend", "folder": "chosen"},
  "translation_mm": [0, 6, -2],
  "limits_mm": {"shoulders": 0.01, "shape": 0.01, "placement": 0.01}
}
```

Declare limits before looking at results. The example tolerances test numerical precision for an intentional rigid move. Set the later recheck limits separately from the expected modelling changes and landmark uncertainty. If topology changes, remap the same sites and document correspondence. Keep the original map with its capture.

The checker compares the median head motion with the declared translation (`placement`), the largest residual among seven head points (`shape`) and the largest displacement of either shoulder (`shoulders`). Inspect `projected_px` in native image coordinates, including the far side when hidden. Ear and chin offsets use the bilateral shoulder midpoint. Vertical distances are height differences. They do not measure the length of the cervical spine.

A failed limit returns REJECT. A technically valid comparison returns REVIEW. Neither outcome establishes likeness. The checker verifies the submitted files and measurements. It cannot choose anatomical landmarks, establish the true camera in a painting or certify the order in which someone worked.

## 4. Review and seal before refining the face

Show anonymous, order-shuffled images to an independent critic before giving feedback or scores. Ask a second fresh critic to judge against the governing artwork. Record views, confidence, identity, posture and any blockers in separate files. If they disagree, identify the cause and test it with one variable changed. If two trials stall, try a different diagnostic, source or method. Keep the least disruptive supported choice when a small difference remains ambiguous. Reopen the reference decision if an important proportion is unresolved. Missing independent evidence leaves a study open.

Keep `grey.json` under the project root with `parent` equal to the current reference fingerprint and the subject's `revision`. Populate `subjects[ID].posture.blockout` as below. Paths in the review are project-relative. Replace all example text, identities and digests with actual findings. Use the result's `after.rig_sha256` for each critic.

```json
{
  "revision": "grey-01", "verdict": "PASS", "blockers": [],
  "config": "placement/trial.json", "result": "placement/result.json",
  "camera": "Both level profiles share pivot and scale.",
  "shoulders": "Both anchors stayed fixed.",
  "neck": "The jaw clears the same raised collar.",
  "crown": "The gap above the eyes is preserved.",
  "forward": "Both profiles support the retraction.",
  "retest": "The rear view confirmed the nape after the adjustment.",
  "recheck_limits_mm": {"shoulders": 0.1, "shape": 1.0, "placement": 0.2},
  "unaided": {
    "reviewer": "first independent reviewer", "report": "placement/first.md",
    "independent": true, "fresh_context": true, "images_only": true,
    "before_feedback": true, "references_visible": false, "rig_sha256": "replace",
    "verdict": "PASS", "blockers": []
  },
  "matched": {
    "reviewer": "second independent reviewer", "report": "placement/second.md",
    "independent": true, "fresh_context": true, "images_only": true,
    "before_feedback": true, "references_visible": true, "rig_sha256": "replace",
    "verdict": "PASS", "blockers": []
  }
}
```

Run `python scripts/gate.py project grey --posture SUBJECT` for the relevant subject ID. A partial grey report is sufficient here. The command validates the sealed reference and writes a subject-specific approval. Copy the printed digest to `posture_seal` on the `forehead_sockets` entry of `face_steps`, immediately after `skull`. Only then continue [facial refinement](specialists.md). This command cannot approve grey.

## 5. Recheck before grey approval

Capture the current grey master from `turntables.head.source` with the same setup. Create a new comparison using the accepted capture as `before`, the master as `after`, zero translation and the exact stored `recheck_limits_mm` as `limits_mm`. Use the same grey revision. Repeat the two critiques on the current views. Store the same review fields under `posture.recheck`, with fresh result and critic files. Omit `recheck_limits_mm` on this second record.

Review the actual fitted costume, seam, pose tests and neck motion separately. A proxy collar at rest only checks that one fit. If placement drifts, restore it or repeat the blockout decision and affected work under a new revision. Changes to the parent, source, captures, mapping or initial findings invalidate dependent evidence. Finish all [grey requirements](production.md) before texturing. LOD work follows the accepted textured master.
