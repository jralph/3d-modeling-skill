# 3D modelling skills

Sixty-one agent skills share one production workflow. Start with [3d-modeling](skills/3d-modeling/SKILL.md) for a complete build or select a specialist for a narrower job. Model a character, an equipment set, a game prop or a manufactured part using the same approval rules.

## What's new in 3.13

[Scale the evidence to the asset](references/levels.md). Main characters, base bodies and bosses keep the complete protocol. Everyday gear, creatures and buildings use a standard sheet. Scenery and clutter use a light one. Every level keeps references first, a work sheet, the same stages, a fresh images-only reviewer and one ledger. The stage checker enforces the level and rejects one that is too low for the kind of asset.

New sheets cover [animation](references/animation.md), [buildings](references/buildings.md), [scenery](references/scenery.md) and [clutter](references/clutter.md). Animation clips are measured for wrist bend, foot slide, grip, contact and joint timing on male and female bodies. [Same planes](references/same-planes.md) explains how a detailed model and its game version keep one faceted design, with an optional check for full subjects. A provisional [guided Decimate](references/same-planes.md#guided-decimate) script turns a finished smooth model into planes and can be rerun with saved settings.

[Finish a face](references/face-finish.md) sets the order from smooth likeness to expressions, planes, brows and makeup. [Choose the techniques an asset needs](references/techniques.md) covers surface maps, skin scattering, instancing, sway and glow, with checks in the target engine and a script that lists the maps in an exported file. Recipes still being tested are marked provisional.

**Migration.** None needed. Existing scope files, ledgers and approvals keep their meaning and fingerprints. New limits are working values to test.

## Added in 3.12

Use an available, suitable and authorised [neutral base mesh](references/humanoid-bases.md) for each humanoid head and body. A fresh build starts a new fit. Preserve earlier fitted characters for visual comparison. Record any exception. Compare the uncovered anatomy before equipment, then recheck the textured export.

**Migration for humanoid builds.** Keep the original artwork and prior approved ledgers. In a new revision add [anatomy decisions and comparison evidence](references/stages.md#record-humanoid-anatomy) and revalidate the affected stages. The same four stages apply. A reviewer must still inspect the source and the renders. Equipment-only projects need no anatomy records.

## Added in 3.11.1

[Measure body and wearable fit](references/wearable-fit.md) relative to the supporting joint and inspect radial gaps through selected garment layers. The optional diagnostic records missing and ambiguous samples. Existing stage requirements are unchanged.

## Added in 3.11

Choose [how to construct each part](references/hybrid-construction.md) before committing to a dense surface. Five specialisms cover subdivision, retopology, engineered surfaces, components and mechanisms. Compare shape, interfaces and motion after each change. Audit actual texture coordinates on the exported triangles. Keep the existing review order and keep optional local tools optional.

## Added in 3.10

Version 3.10.2 adds an optional [fold visibility check](references/fold-visibility.md). Test a closed mouth in section and from above and below, then compare the result with whole-mesh intersections.

Version 3.10.1 adds a [Blender contact comparison](references/reference-comparison.md#static-socket-contacts-in-blender) for joined heads. Trace individual triangle pairs across revisions and separate globe crossings from folded socket walls and other inherited contacts.

[Compare a single view and multiple views](references/reference-comparison.md) with native component masks, recorded camera assumptions and a CPU depth test. Optionally test an existing local Pixal3D installation. SAM, external generators and GPU work are optional. The original acceptance criteria and project records are unchanged.

## Added in 3.9

Version 3.9.3 adds an optional [cheek and jaw lighting study](references/plane-study.md). Compare opposite lights and raw normals on the same surface before reshaping the face.

Version 3.9.2 adds an optional [jaw, chin and ear comparison](references/lower-face.md). Check the underside of the chin separately from the shaded jawline, then measure how much ear placement changes the apparent rear depth.

Version 3.9.1 adds an optional [cranial comparison](references/cranial-study.md). Isolate forehead slope, rear depth and eye height at fixed posture. Check the two profiles, intermediate turns and camera sensitivity before combining corrections.

[Check posture before facial refinement](references/posture.md). Keep the shoulders visible and the camera at fixed scale. Isolate camera movement, neck length, head placement and the height of the eyes within the skull. Capture evaluated landmarks, review both profiles and seal the accepted blockout before refining the face. Recheck the final grey head against that placement.

When upgrading character projects, retain the original references and add posture findings at reference. Review the existing foundation or recover a genuine blockout. Rerun affected facial work after any correction. The four production stages are unchanged. Equipment-only subjects need no posture record.

## Added in 3.8

[Fit an independent head guide](references/calibrated-guides.md) when opposite drawings suggest different skulls. Preserve the stock version, constrain only supported dimensions, and compare both against unused views. The reference check now verifies declared calibrated trials. A better pair of illustrations can still depict the wrong head.

Existing neutral rigs keep their format. Declare a fitted head as calibrated and supply trial evidence before adopting it. Preserve the original drawings and any existing production model.

## Added in 3.7

[Reconcile the reference library](references/reconciliation.md) before modelling. Keep the first artwork, guide a new set with an independent neutral camera rig, then test both without showing critics the candidate. Review the skull silhouette alongside individual facial features. Distinguish changes in framing from changes in anatomy. Retain supported asymmetry.

Existing sets keep their originals. Add the missing 35° and 72° pairs in a fresh revision, or record the gap if generation is excluded. Supply the new reconciliation record and paired head evidence, then recheck dependent stages. No changes to the four-stage order.

## Added in 3.6

[Review a full rotation](references/rotation.md) before comparing a character to its drawings. Define authority per region, test uncertain camera angles with withheld landmarks and inspect 72 frames at 5° intervals in grey and textured review. Give the rotation to a fresh critic first. A second critic checks the original design. Full characters need a head turn and an assembly turn. Keep both exact 54° views and the other sheet requirements.

For existing projects, keep the artwork and revision history. Add the identity record at reference, then the turntable evidence at grey and textured. Validate and seal the affected stages again in order. No artwork is bundled.

## Added in 3.5

[Visual review](references/findings.md) now separates design fidelity, geometric quality and artistic quality. Classify each finding, resolve contradictory drawings against a canonical view and carry genuine material questions into a required textured retest. Geometry and shading defects still block grey. A separate material experiment cannot advance production.

When upgrading, preserve your art and history. Supply a revision-bound visual_review for every subject at each stage. Recheck and seal in order, starting at reference. Earlier approvals lack these decisions.

## Added in 3.4

Use [creature modelling](references/creatures.md) for anatomy, motion and optional Globberator support. Plan [regional sources and real sculpting](references/sculpt-and-measure.md), test landmark stability and review the [assembly index](references/assembly-index.md). Existing multi-part projects must supply the new grey and textured index evidence before advancing. A single static component can use its ordinary views. The four stages and existing camera requirements remain in force.

## Install

Clone the source outside your agent's discovery directory. Use Python 3.9 or later. Run the following from your project root, replacing the destination if your agent uses a different skills directory.

```sh
git clone https://github.com/jralph/3d-modeling-skill.git
python3 -m pip install -r 3d-modeling-skill/requirements.txt
python3 3d-modeling-skill/install.py --dest .agents/skills
```

Alternatively, install only the entry points you want. For example, to review a Soulbound model in a fresh project, run this instead of the last command.

```sh
python3 3d-modeling-skill/install.py --dest .agents/skills 3d-visual-review high-res-low-poly
```

Each installed directory is portable. The installer includes the shared tools, policies and companion guidance as supporting files. Only the selected entry points are registered. An agent can consult other guidance on demand without activating every skill. For a folder-based importer, upload a generated directory. Copying a bare source subdirectory omits its shared dependencies.

The installer refuses to overwrite a directory. For upgrades build into a fresh destination, compare revisions and retain any local customisations. Keep one source revision across a project. Edit the source repository and regenerate the bundles.

## Choose an entry point

| Skill | Responsibility |
| --- | --- |
| [3d-modeling](skills/3d-modeling/SKILL.md) | Coordinate stages, project scope, decisions and delivery |
| [creature-modeling](skills/creature-modeling/SKILL.md) | Plan, sculpt, articulate and verify non-human animals, monsters and bosses, optionally using Globberator. |
| [3d-creature-anatomy](skills/3d-creature-anatomy/SKILL.md) | Derive creature body plans, skeletons, support patterns and limb roots from reference evidence. |
| [3d-exoskeleton](skills/3d-exoskeleton/SKILL.md) | Build overlapping shells, protective scales, chitin and flexible membranes around moving joints. |
| [3d-creature-features](skills/3d-creature-features/SKILL.md) | Construct eyes, sensory structures, teeth, horns, wings and jaws at feature scale. |
| [3d-organic-sculpting](skills/3d-organic-sculpting/SKILL.md) | Construct organic volumes using masked, reversible, surface-local sculpt strokes in grey. |
| [3d-articulation-review](skills/3d-articulation-review/SKILL.md) | Probe joint range, contact, interference and restoration on assembled characters and creatures. |
| [3d-subdivision-modeling](skills/3d-subdivision-modeling/SKILL.md) | Plan, build and test light control cages, Catmull-Clark surfaces and multiresolution sculpts. |
| [3d-retopology](skills/3d-retopology/SKILL.md) | Build new surface flow against an existing shape. |
| [3d-hard-surface-modeling](skills/3d-hard-surface-modeling/SKILL.md) | Build engineered shells, armour, hard props and panelled surfaces. |
| [3d-component-modeling](skills/3d-component-modeling/SKILL.md) | Author individual reusable parts with explicit interfaces, attachment surfaces, geometry ownership and isolated and assembled tests. |
| [3d-mechanical-assembly](skills/3d-mechanical-assembly/SKILL.md) | Construct interacting mechanisms, nested equipment, pivots, stops and linked parts. |
| [3d-assembly-review](skills/3d-assembly-review/SKILL.md) | Index isolated components, their attachments, triangle counts and assembled views, and review interfaces. |
| [character-modeling](skills/character-modeling/SKILL.md) | Identity, anatomy, base garments, poses and equipped states |
| [3d-humanoid-base-mesh](skills/3d-humanoid-base-mesh/SKILL.md) | Select a verified neutral head and body or document why a region needs direct construction |
| [3d-animation](skills/3d-animation/SKILL.md) | Attacks, idles, walks, grips, foot planting and hit timing on every body |
| [environment-modeling](skills/environment-modeling/SKILL.md) | Buildings, modular kits, scenery and clutter |
| [equipment-modeling](skills/equipment-modeling/SKILL.md) | Clothing, armour, weapons, attachments and fit |
| [high-res-low-poly](skills/high-res-low-poly/SKILL.md) | Shape visual planes across many underlying polygons |
| [3d-reference-generation](skills/3d-reference-generation/SKILL.md) | Plan cameras, generate or reuse references and check coverage |
| [3d-form-analysis](skills/3d-form-analysis/SKILL.md) | Annotate planes, curvature, landmarks and uncertain evidence before construction |
| [3d-geometry](skills/3d-geometry/SKILL.md) | Sculpt, construct, inspect and assemble unreduced masters |
| [3d-turntable-review](skills/3d-turntable-review/SKILL.md) | Independent rotation, anatomical continuity and camera checks |
| [3d-visual-review](skills/3d-visual-review/SKILL.md) | Independent critique, heatmaps, surface checks and technical evidence |
| [3d-texturing](skills/3d-texturing/SKILL.md) | UVs, materials, baking, final appearance and reimport |
| [3d-optimization](skills/3d-optimization/SKILL.md) | LODs, transition tests and measured runtime budgets |
| [3d-facial-sculpting](skills/3d-facial-sculpting/SKILL.md) | Continuous head construction, facial planes and identity review |
| [3d-facial-modeling](skills/3d-facial-modeling/SKILL.md) | Skull, orbital structure, wrapped lids, likeness and landmark displacement |
| [3d-body-modeling](skills/3d-body-modeling/SKILL.md) | Proportions, joints, hands, feet and deformation |
| [3d-hair-modeling](skills/3d-hair-modeling/SKILL.md) | Hairline, parting, locks, braids and attachment |
| [3d-clothing-modeling](skills/3d-clothing-modeling/SKILL.md) | Pattern, layers, fit and garment construction |
| [3d-item-modeling](skills/3d-item-modeling/SKILL.md) | Functional props, grips, pivots and sockets |
| [3d-cloth](skills/3d-cloth/SKILL.md) | Drape, weave direction, tension and compression |
| [3d-leather](skills/3d-leather/SKILL.md) | Panel thickness, edge turns, straps and flex |
| [3d-metal](skills/3d-metal/SKILL.md) | Plate construction, highlight breaks and articulating fittings |
| [3d-wood](skills/3d-wood/SKILL.md) | Grain direction, growth, carved forms and joins |
| [3d-reference-reconstruction](skills/3d-reference-reconstruction/SKILL.md) | Assess camera registration and reconstruct 3D targets |
| [3d-reference-segmentation](skills/3d-reference-segmentation/SKILL.md) | Isolate registered components without losing silhouette or depth cues |
| [3d-camera-calibration](skills/3d-camera-calibration/SKILL.md) | Verify scale, pose and lens assumptions across fixed views |
| [3d-generative-reconstruction](skills/3d-generative-reconstruction/SKILL.md) | Compare optional local 3D proxies against independent references |
| [3d-surface-reprojection](skills/3d-surface-reprojection/SKILL.md) | Inspect occlusion, coverage and disagreement on a registered mesh |
| [3d-gaussian-splatting](skills/3d-gaussian-splatting/SKILL.md) | Build and inspect Gaussian appearance proxies |
| [3d-sdf-modeling](skills/3d-sdf-modeling/SKILL.md) | Construct and validate signed distance fields |
| [3d-volumetric-review](skills/3d-volumetric-review/SKILL.md) | Review signed distances, normals and local curvature |
| [3d-representation-conversion](skills/3d-representation-conversion/SKILL.md) | Convert meshes, fields and Gaussian point data |
| [3d-reference-reconciliation](skills/3d-reference-reconciliation/SKILL.md) | Capture independent guides and validate both reference passes |
| [3d-reference-consistency](skills/3d-reference-consistency/SKILL.md) | Compare composition across reference views |
| [3d-reference-decomposition](skills/3d-reference-decomposition/SKILL.md) | Separate likely lighting, colour and form cues |
| [3d-cross-section-analysis](skills/3d-cross-section-analysis/SKILL.md) | Compare section contours with a reference envelope |
| [3d-inverse-rendering](skills/3d-inverse-rendering/SKILL.md) | Fit bounded camera and shape parameters |
| [3d-regression-review](skills/3d-regression-review/SKILL.md) | Protect accepted regions across revisions |
| [3d-modelling-history](skills/3d-modelling-history/SKILL.md) | Record attempts, evidence and lessons across revisions |
| [3d-constrained-optimisation](skills/3d-constrained-optimisation/SKILL.md) | Fit bounded full-resolution geometry and check withheld views |
| [3d-hierarchical-modeling](skills/3d-hierarchical-modeling/SKILL.md) | Plan and test a model at whole-object, assembly and feature scales |
| [3d-detail-refinement](skills/3d-detail-refinement/SKILL.md) | Resolve under-sampled features with native close-ups, local physical density and repeatable magnification tests |
| [3d-blender-modeling](skills/3d-blender-modeling/SKILL.md) | Choose and verify editable Blender construction using sculpt layers, curves, shape keys, modifiers and measured evaluation |
| [3d-sculpt-refinement](skills/3d-sculpt-refinement/SKILL.md) | Select, mask, evaluate and roll back local sculpt filters for curved tissue and designed planar surfaces |
| [3d-posture-review](skills/3d-posture-review/SKILL.md) | Separate camera effects from head placement before facial refinement |
| [3d-anatomical-assembly](skills/3d-anatomical-assembly/SKILL.md) | Build and verify interchangeable heads and bodies, anatomical proportions, neck joins, collar fit and deformation |
| [3d-procedural-construction](skills/3d-procedural-construction/SKILL.md) | Build reusable parametric anatomy, hair and clothing components with editable guides, surfaces and attachment rules |
| [3d-geometry-verification](skills/3d-geometry-verification/SKILL.md) | Audit local source and evaluated mesh quality, shape changes, diagnostic passes, export integrity and neck compatibility |

## Changes in 3.3

Use the [Blender humanoid workflow](references/blender-humanoid.md) to separate body fit, identity sculpt, intentional planes and rig tests. Plan protected regions before transfer. Check the uncovered neck and both eyes before fitting equipment.

**Migration for faces.** Keep approved references. Reinstall into a clean directory. Add [measured eye integrity](references/head-study.md#measured-eye-integrity) to the grey bare review and revalidate grey and dependent stages. The gate replays the test against the fitted capture. Preserve a pre-fit sample, even on direct builds. Other subjects keep their existing evidence format.

## Changes in 3.2

Use the [starting mesh guide](references/humanoid-bases.md) to compare project assets, licensed sources and in-house foundations against the same reference. The suite contains no meshes and downloads nothing.

Verify [evaluated poses](references/construction.md#verify-the-captured-pose) after reopening a keyed Blender assembly. Include independent attachments in the check.

## Changes in 3.1

Add full-body A and T views for the modesty base and each clothed state. Use the [paired sheet planner](references/sheets.md) and declare pose_pairs. At every review, including small changes, request a [fresh blind critique](references/review.md) first. Keep the original and current views together. Record the verdict before sharing diagnostics or earlier work.

## Migration to 3.0

Install into a clean directory. Keep approved artwork and previous ledgers as history. Earlier crop-only ledgers need new independent panel records and camera evidence. Full characters require a shared head and body interface. See the [construction guide](references/construction.md) for formats, Blender commands and the preflight checks.

## Example requests

> Use $3d-modeling to build a Soulbound druid using $high-res-low-poly. Preserve the approved reference images. Start with the base and stop at grey review if any required evidence is missing.

> Use $equipment-modeling to develop a cloak for both body types. Check the worn fit and produce separate empty equipment sheets.

> Use $3d-visual-review to inspect the forehead on the current model. Compare smooth and faceted views, identify repeating normal changes and report the next correction without editing the model.

## Production rules

The [coordinator's contract](references/production.md) controls one ledger across all subjects. Each stage requires visual comparison and correction before progression.

1. Freeze the **full reference library**. Reuse approved material where available. Report missing views. Generate and inspect [reference targets](references/specialists.md#reference-targets) before modelling.
2. Review the **untextured master**. Verify anatomy, structural integrity, component fit, intentional facets, diagnostics and assembly. For the high-resolution low-poly style run the [facet check](references/stages.md#facet-comparison). Preserve the dense master during any disposable styling experiment.
3. Review the **textured master**. Reimport it, compare against the original and obtain a fresh independent reconstruction verdict before reduction.
4. Generate **LODs** only after approval. Inspect each level and both directions of each live transition.

For full subjects the [sheet requirements](references/sheets.md) cover 55 views per character state and 53 per standalone equipment fit. With eleven geometry passes, reference and engine sheets, this gives 715 and 689 selected images respectively, excluding extra trials and guides. Both include the 35°, 54° and 72° pairs. The [surface protocol](references/stages.md#mandatory-surface-checks) also requires 26 absolute maps and two reference-relative maps per view. Use the normal pass to distinguish visible mesh grids from lighting artefacts. Every reviewer must assess the effect on the actual design.

## Migration and maintenance

The previous root entry point design-3d-models is now 3d-modeling. The former model-characters workflow is divided between character-modeling, equipment-modeling and the shared production modules. Replace old invocation names when migrating. Keep approved source assets intact. Verify earlier evidence against the current [review ledger](references/stages.md) before reusing it. A missing or stale record blocks advancement.

The source of truth lives in skills/, references/ and scripts/. Run commands in the ledger from this repository root or a generated skill folder. [Blender inspection](references/targets.md#blender-inspection) requires Blender. The [review runner](references/review.md) can use native subagents or configured Claude Code and agy sessions. External calls require --send, may incur costs and may transmit selected evidence. Use only authorised providers and data.

Run the offline tests from the repository root.

```sh
python3 -B -m unittest discover -s tests -v
```

The suite checks standalone and full installs, camera coverage, review adapters, surface evidence and facet rejection. The Blender integration test runs when Blender is available. No model provider credentials are required.

## Upgrading to 2.7

Reinstall the suite and extend facial records using the [portrait protocol](references/portrait.md). Keep approved art. Add feature crops, inferred depth and normal targets, plane regions and registered hair measurements. Separate recognition from technical acceptance.

## Upgrading to 2.6.1

Reinstall the suite. Facial subjects now require [head libraries, a bare review, width heatmaps and standalone eye evidence](references/head-study.md). Retain original portraits. Add missing bare and hair-only angles and revalidate the head before fitting hair. The new evidence changes reference and grey records.

## Upgrading to 2.5

Reinstall the suite. Revisit grey head reviews with matched bare, isolated hair and fitted captures. Bald designs need only the bare state. Declare fitted subjects in scope and preserve solver inputs for replay. See [geometry fitting and head evidence](references/shape-fitting.md).

## Upgrading to 2.4

Review [composition and revision evidence](references/composition.md) before migrating a project. Preserve existing artwork. Add canonical views, tolerated variations, a composition study, stage history and regional retests. Revalidate in order. A 1:1 design verdict permits incidental variation that preserves the intended composition, identity and construction. It never requires identical pixels or folds across views.

## Upgrading to 2.3

Add a [reconstruction assessment](references/reconstruction.md) for each reference subject. Revalidate old references and downstream reviews. The CPU tools produce an approximate signed distance field, a triangle mesh, projected Gaussian PLY and confidence diagnostics. They support independent conversions. Trained reconstruction needs a separate backend. Reference proxies carry no authority outside validated regions.

## Upgrading to 2.2

Keep the original artwork. Rebuild the reference ledger with per-camera targets and mark face components in scope. Revalidate in stage order. Replace smooth_form with structure after structural review. Record the [ordered specialist reviews](references/specialists.md) and retain the editable foundation. Judge the fully styled grey model for likeness. The new facial displacement and projected facet comparisons complement the existing mesh checks. Old approvals cannot be carried forward unchanged.

## Upgrading from versions before 2.1

Existing references can be retained. Annotate the original features with [3d-form-analysis](skills/3d-form-analysis/SKILL.md), add form_study to each reference subject, and revalidate the reference stage. Regenerate the surface reports with the bundled scripts and review both [relative maps](references/stages.md#reference-relative-review) before approving grey. The line and relief comparisons flag possible differences for review. Neither matching colours nor lower heatmap brightness establish likeness.
