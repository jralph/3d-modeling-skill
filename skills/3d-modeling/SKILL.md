---
name: 3d-modeling
description: Orchestrate 3D modelling projects from a brief, reference or existing model through gated reviews, handoff and revision. Use for complete builds and cross-stage changes.
---

# 3D modelling process

[Choose a level for each subject](../../references/levels.md) before planning its evidence. Main characters, human heads, base bodies and bosses are always full, and the requirements below apply to them in complete form. Standard, light and clip subjects follow their own sheet in the same ledger.

For humanoid builds and rebuilds, select [neutral anatomical bases](../../references/humanoid-bases.md) before construction. Use each suitable authorised source for its region. Record any exceptions. Route the first skull and shoulder blockout to 3d-posture-review. Require the placement record before facial refinement and confirm it on the grey master. Follow the [posture protocol](../../references/posture.md).

Plan [regional identity and rotation](../../references/rotation.md) for characters, heads, bodies and creatures. Require a complete independent turn before the paired design review in grey and textured work.

Use the [three review decisions](../../references/findings.md) for every subject at every stage. Resolve disputed cues against the canonical design. Track material questions until the textured retest. Separate experiments cannot advance production.

At every review and retest, request a [fresh blind critic](../../references/review.md#first-visual-verdict) wherever possible. Record the images-only verdict before discussion or diagnostics. Disclose unavailable independent review and keep self-checks provisional.

Follow the [production contract](../../references/production.md) first. Use one project ledger. Read only the modules needed for the active task.

Start by identifying the requested deliverable, active stage and existing evidence. Preserve narrower tasks. Read [involvement guidance](../../references/involvement.md) if the user's design decisions or constraints are unclear. Continue autonomously when project context resolves them.

When considering spatial references, [compare calibrated views](../../references/reference-comparison.md). Suggest Pixal3D or SAM if already available locally. Skip any unavailable local step and continue with the standard workflow. Never wait for an install, a device handoff or a local result to approve an otherwise complete stage.

## Dispatch

| Work | Load when relevant |
| --- | --- |
| Animation, motion capture, attacks, idles and grips | 3d-animation |
| Buildings, scenery and clutter | environment-modeling |
| Creatures, animals, bosses | creature-modeling, 3d-creature-anatomy, 3d-exoskeleton, 3d-creature-features |
| Organic forms, local volumes | 3d-organic-sculpting, 3d-sculpt-refinement |
| Moving interfaces and component sheets | 3d-articulation-review, 3d-assembly-review |
| Sparse controls, smoothing or new edge flow | 3d-subdivision-modeling, 3d-retopology |
| Panels, manufactured objects and mating interfaces | 3d-hard-surface-modeling, 3d-component-modeling |
| Mechanisms, motion dependencies and interlocks | 3d-mechanical-assembly |
| Whole, assembly and feature scale | 3d-hierarchical-modeling, 3d-detail-refinement |
| Blender geometry | 3d-blender-modeling, 3d-sculpt-refinement, 3d-procedural-construction |
| Humanoid base selection, source verification and comparison | 3d-humanoid-base-mesh |
| Head and body interchange | 3d-anatomical-assembly |
| Geometry audit and export | 3d-geometry-verification |
| Bounded local grey edits after camera lock | 3d-constrained-optimisation |
| All reference sets, including reused views | 3d-form-analysis |
| Camera and target assessment | 3d-reference-reconstruction |
| Optional masking and projection checks | 3d-reference-segmentation, 3d-camera-calibration |
| Optional local generation and held-out comparisons | 3d-generative-reconstruction, 3d-surface-reprojection |
| Signed fields and Gaussian appearance | 3d-sdf-modeling, 3d-gaussian-splatting |
| Spatial comparison and exchange | 3d-volumetric-review, 3d-representation-conversion |
| Reference hierarchy and interpretation | 3d-reference-consistency, 3d-reference-decomposition |
| Shape constraints and registration | 3d-cross-section-analysis, 3d-inverse-rendering |
| Every revision | 3d-regression-review, 3d-modelling-history |
| People and identity | character-modeling, 3d-facial-modeling, 3d-body-modeling, 3d-hair-modeling |
| Garments and props | 3d-clothing-modeling, 3d-item-modeling |
| Physical construction | 3d-cloth, 3d-leather, 3d-metal, 3d-wood |
| Outfits, tools, weapons and fitting | equipment-modeling |
| Deliberate planar styling | high-res-low-poly |
| Reference library and sheet plans | 3d-reference-generation |
| Sheet and rotation targets before any grey work | 3d-reference-reconciliation |
| Full-resolution construction | 3d-geometry |
| Independent review, comparisons and surface maps | 3d-visual-review |
| Materials and finished master | 3d-texturing |
| Reduced levels and runtime validation | 3d-optimization |

Keep one writer responsible for the asset. Give independent reviewers clean evidence and isolated roles. Use [the ledger](../../references/stages.md) for entry and exit checks. Never pass a stage on a specialist's summary alone. Check the files and review the visual findings. Repeat failed work at the earliest affected stage and invalidate later approvals.

## Define what success looks like

- Read the brief and inspect the actual references or source model. Record the use, viewing distance or physical process, output formats, required style, measurable limits and explicit exclusions. Distinguish binding requirements from targets and estimates. Preserve existing work in an editable revision.
- Choose a suitable tool and representation. Prefer editable solids and constraints for fitted parts, meshes for sculpted or real-time assets, and reusable instances for repeated features. Before settling a method that is new to the project, [research current practice and prove the choice with a small test](../../references/techniques.md#research-then-prove-it). Follow any tool or sourcing restrictions in the brief.
- Establish units, axes, origin, datums, real or relative scale and acceptable tolerances. Rank explicit dimensions and functional interfaces above apparent photographic proportions. Flag mutually incompatible hard requirements. State consequential assumptions and proceed on reversible decisions.
- Read the relevant sections of [target checks](../../references/targets.md) to choose tests before building. Use [independent review](../../references/review.md) for reviewer assignments, prompts, external tools and resolving disagreements.

## Verify the handoff

Check the exact delivered revision against the brief and target tests. Reopen or re-import requested exports in a clean context where possible. Check dimensions, orientation, components and relevant materials, motion, fit or budgets again. Distinguish editor counts from exported counts. Keep camera rigs, guides and review data out of asset exports unless required.

Deliver the requested editable source, exports and useful views. Summarise verified dimensions or budgets, material assumptions, consequential changes and unresolved checks. State which review routes actually ran when relevant. Call out unfinished forms, failed hard constraints, missing files and unverified claims explicitly. Label a draft or partial result accurately.

For local grey corrections use 3d-constrained-optimisation and the [fitting and head review protocol](../../references/shape-fitting.md). Route hair to 3d-hair-modeling. Compare bare, isolated hair and fitted captures before attributing a facial mismatch. Preserve deliberately bald designs.

## Head studies

Require separate reference libraries and a passed bare head before hair construction. Follow the [head study protocol](../../references/head-study.md).

Route facial construction to 3d-facial-sculpting after the reference gate. Follow the [portrait protocol](../../references/portrait.md).
