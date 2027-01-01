---
name: character-modeling
description: Use for character identity, anatomy, proportion, base garments, hair, posing, turnarounds, rigging and character assemblies.
---

# Character modelling

Main characters, base bodies and every new human head use the full protocol. A background person can combine an approved base with [standard gear](../../references/levels.md#gear). Route movement to 3d-animation.

Keep independent findings for the portrait, minimal opaque body, empty clothing, mounted items and dressed character. Carry the same opening, silhouette and transfer checks from the face to anatomical joints and clothing. Use the [body and wearable checks](../../references/wearable-fit.md).

Use 3d-posture-review before facial refinement. Include shoulders at a fixed scale. Resolve camera uncertainty, head placement and neck height first. Retest the bare foundation and the fitted character separately. Follow the [posture protocol](../../references/posture.md).

For sheets and rotation subjects use 3d-reference-reconciliation for the [spatial review](../../references/reconciliation.md) inside the reference stage. Preserve originals, check the selected set independently and keep the model under evaluation out of reference generation.

Review a [full turn of the head and assembled figure](../../references/rotation.md) at grey and textured stages. Preserve the original artwork as identity authority when accepting a more coherent geometric baseline.

Use [separate quality decisions](../../references/findings.md) for the base, hair, clothing, equipment and assembly. Judge the lid opening independently of iris contrast, facial planes independently of blush and cloth volume independently of printed decoration.

At every review and retest, request a [fresh blind critic](../../references/review.md#first-visual-verdict) wherever possible. Record the images-only verdict before discussion or diagnostics. Disclose unavailable independent review and keep self-checks provisional.

Follow the [production contract](../../references/production.md) first. Use one project ledger. Read only the modules needed for the active task.

Coordinate reference and capture planning through [the sheet guide](../../references/sheets.md). Work with equipment-modeling for each connected fit. A connected project needs all planned references before modelling. Within grey, approve the base before fitting equipment. Keep the base free of removable gear.

Separate the body, head, style and movement decisions in a [short fitting plan](../../references/blender-humanoid.md). Compare a rigged generator independently when useful. Prove the chosen controls on the actual assembly. Record [pre-fit eye geometry](../../references/head-study.md#measured-eye-integrity) before any likeness edits.

## Plan one subject at a time

Infer style, scale, engine, skeleton, proportions and budgets from project material. Use the workflow's guidance for user involvement. Keep separate directories for each character, outfit, equipment asset, fit and revision. Record stable asset IDs, dependencies, body measurements, handedness, distinctive features, palette, materials and attachment points. Preserve existing approved work.

Use 3d-humanoid-base-mesh to [select neutral anatomical sources](../../references/humanoid-bases.md) before construction. For each region, use a suitable authorised base mesh whenever available. A fresh build or “from scratch” means a new fit on clean anatomy. Keep earlier fitted characters as read-only controls. Trace the strongest prior head and body to their original sources. Build directly only for a region with no usable permitted base after checking or where the user explicitly excludes bases.

[Record each choice](../../references/stages.md#record-humanoid-anatomy), including exceptions. Inspect the working file to verify the actual source. Compare the bald head and minimally clothed body against the artwork and prior controls separately. Before fitting gear, run `python3 scripts/anatomy_start.py PROJECT base` for each base subject. Resolve regressions in grey and repeat the comparison on the textured export.

Start each new character with the unequipped base. Use a relaxed neutral turnaround stance, separated fingers, feet planted, hair clear of landmarks and neutral expression. Keep minimal opaque modesty underwear throughout, including rear and low views. Use fitted briefs and appropriate chest coverage. A druid might wear an opaque wrap with overlapping leaves. Check coverage through movement. Keep the layer separate from removable gear. Build and validate this base before fitting items. Retain its own sheets when adding equipped variants.

Generate two additional full-body poses for the base and each clothed state. Check A and T poses from the front at reference, throughout grey and in the final engine captures. Use the [paired pose protocol](../../references/sheets.md#paired-poses). Check clothing and exposed anatomy together.

## Stage 2 · Grey model

1. Use matched references as camera guides. Block out height, skeletal landmarks and silhouette in front, side and back. Resolve depth against oblique, overhead and underside views. Prioritise the head likeness, hands, weight distribution and joint placement before secondary detail.
2. During blockout and detailed modelling, render only the full-resolution work in progress using the four colour passes and seven diagnostics. Disable automatic LOD generation from first import. Repeat the camera checks at the rig and material stages. Compare side by side and overlay silhouettes at common scale. Inspect the close-ups and the actual gameplay distance. Apply the workflow's independent review process where available. Record the defect, view, correction and retest. Fix geometry or weights at source, rerender affected and adjacent views and repeat while defects remain fixable.
3. Check topology, normals, rig, sockets and budgets as applicable. Exercise shoulders, elbows, crouch, stride and weapon grips for stretching, gaps and clipping. Reimport the export and repeat checks in the target engine.

Judge face, hair, body, clothing, armour and accessories separately wherever applicable. Compare eye spacing and tilt, cheek planes, braid path and taper, limb widths, garment cut, hem angles, fold placement, armour thickness and fastener positions. Each must match independently. Reject a recognisable costume on the wrong face or body. Compare jaw taper, eyelids, gaze, nose and lip profile, hairline, hair volume, strand grouping, hands, joints, posture and garment layering at portrait and full scale. Inspect grip, attachment and clearance on both fits. A crude tube braid, protruding eyes or a generic head fails even when the outfit colours will match. Repeat construction and grey capture until all subjects pass.

## Component order

Establish whole-body scale and weight first. Review the skull and facial anatomy before hair, then revisit the body, hands, feet and modesty layer individually. Test a neutral expression, both profiles, oblique views and the intended camera distance. Check the silhouette under the hair and between limbs. Use 3d-body-modeling, 3d-facial-modeling, 3d-hair-modeling and 3d-clothing-modeling for their respective parts. Apply the [specialist protocol](../../references/specialists.md) from reference targets through styled assembly. Require 3d-visual-review for the surface diagnostics and final assembly checks.

At the textured stage check expression, gaze, skin, eye contrast, hair definition and colour boundaries on the reimported master. At LOD review track fingers, hair, facial silhouettes, skin weights and socket contacts. Deliver the linked base and equipped sheets separately.

### Facial planes

Use 3d-form-analysis on frontal, all six oblique views and profiles. Compare the cheekbone, infraorbital plane, cheek hollow, muzzle and jaw as connected surfaces. Preserve the reference's angular changes. Check for inflated cheeks, flattened lips, invented hollows and erased brow definition under grazing lights. Do not assume every face needs a hollow or every cheek a smooth arc.

## Spatial evidence

Follow the [reconstruction protocol](../../references/reconstruction.md). Assess each subject during reference preparation. Compare against supported regions throughout construction and at grey review. Verify that appearance and any later conversion or reduction preserve the approved shape. Resolve conflicts against the original views.

## Composition and revision checks

Read [composition and revision review](../../references/composition.md) and the project history first. Establish canonical views and intended relationships, document harmless variation and flag changes to protected features. Test dependent regions before accepting a revision. Keep failed trials in the journal.

For local grey corrections use 3d-constrained-optimisation and the [fitting and head review protocol](../../references/shape-fitting.md). Route hair to 3d-hair-modeling. Compare bare, isolated hair and fitted captures before attributing a facial mismatch. Preserve deliberately bald designs.

## Head studies

Preserve the original portraits. Review a bare head independently before any hair fitting. Follow the [head study protocol](../../references/head-study.md).

Include source-matched standalone eye studies, the front pair and individual eyes, all six oblique views and profiles. At grey review require isolated globe and lid renders and bilateral section evidence as described in the head study protocol.

Require independent nose, mouth and anatomical ear studies. Route the bare head to 3d-facial-sculpting. Use [one repair at a time](../../references/portrait.md#incremental-feature-work) on the integrated head. Follow the [portrait protocol](../../references/portrait.md).

Apply the [construction guide](../../references/construction.md) at the relevant scale. Keep native detail studies independent and check modular character joins uncovered before fitting equipment.

For organic work use 3d-organic-sculpting and the [sculpt and measurement protocol](../../references/sculpt-and-measure.md). Validate reference landmarks under uncertainty before fitting. Inspect the actual mesh across lighting changes. Use [component and motion evidence](../../references/assembly-index.md) for assembled work.

Use the control cage and the sculpt separately to isolate identity, expression and gaze. Test half blinks, speech openings, eye rotations and the uncovered neck before committing to dependent detail. See [construction choices](../../references/hybrid-construction.md).
