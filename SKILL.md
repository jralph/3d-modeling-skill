---
name: design-3d-models
description: Design, build, refine or critique 3D models from a brief, reference images, drawings or existing geometry. Use for Blender, CAD, procedural meshes, game assets, characters, props, environments, product renders, mechanical assemblies, 3D printing and CNC design. Includes adaptive design questions, staged modelling, matched multi-view comparison, independent subagent or optional Claude Code and Antigravity CLI reviews, and validation of geometry and exports.
---

# 3D modelling and design

Own the modelling, inspection, correction and verification. Preserve the requested scope, including review-only, concept and blockout requests. Keep routine checks internal.

## Character and equipment work

For character bases, turnarounds, fitted gear or equipped characters, load [model-characters](https://github.com/jralph/character-modeling-skill) by installed name or sibling folder when available. Let it direct the base-first sequence, separate ImageGen references, fit variants and matched in-engine sheets of the full-resolution grey mesh followed by the textured asset. Review the raw geometry with textures and LOD switching disabled before material work. Apply the modelling and review stages below within that sequence. If it is already active, continue the current stage without calling it again. Preserve narrower requests and continue with this workflow if the companion is unavailable.

## Mandatory production order

**Full reference library → full-resolution geometry and mandatory surface review → full-resolution textured model → LODs.** Complete one stage across the entire requested asset set before entering the next. Apply this to every agent, automated importer and background job. Disable automatic LOD generation and switching from first import. Keep existing downstream assets inactive. A quick preview, draft label, time pressure or technical success cannot authorise early work.

For a full build, follow [the review ledger](references/stages.md) and run `python3 scripts/gate.py PROJECT STAGE` **before** starting each stage. Use one ledger for both skills. Validate the stage with `--pass-review` after visual review. For a scoped request, stop at the requested depth. Review-only work may inspect existing assets without rebuilding them. Reuse an existing stage only after verifying its evidence against the current brief and revision. Omit genuinely irrelevant deliverables such as LODs for a printed part. Never skip a required predecessor.

### Review loop at every stage

1. Freeze the brief, approved sources, target views, landmarks, style cues, permitted departures and intended viewing distances. Preserve user-approved references unchanged. Repair the model when it diverges. Never weaken the target, replace an approved image with a render, or adjust perspective to hide a mismatch.
2. Open every required image at useful resolution. Pair it with the corresponding original reference and the last accepted stage, where available. Align pose, scale, projection and lighting. Use overlays for silhouettes and landmarks, side-by-side crops for form and finish, and a normal viewing-distance check. Resolve camera differences first. For grey, judge shape independently of colour.
3. Use independent visual and technical reviews for substantial work at **each** stage. Give reviewers the original anchors, current evidence and intended use. Require a verdict with specific observations by subject, view and feature. When unavailable, perform separate visual and technical self-reviews and disclose this. Reproduce disagreements against the source before deciding.
4. **REJECT** if the result reads as a different design, loses a defining feature, materially changes proportions, construction, likeness or style, or fails a required technical check. One failed critical view fails the stage. Never average it away. **BLOCKED** if evidence is missing, unreadable or unresolved. Counts, file checks and a recognisable silhouette alone cannot establish a pass.
5. Record expected versus observed, evidence, severity, cause and intended fix. Correct at source. Recapture identical views, inspect neighbouring views for regressions and repeat the full affected review. After two consecutive attempts without meaningful improvement on the same defect, stop tuning that method. Log the failed hypothesis, switch construction or measurement technique and retest against the same baseline. For example, replace a parametric face with a sculpt followed by deliberate planar simplification. No attempt limit turns a failure into a pass. Continue autonomously while a fix is possible. If blocked, report the failed stage and preserve the last passing revision.
6. **PASS** only with complete evidence, a 1:1 visual match for the features under review and no unresolved blockers. Record imaging differences separately. Never waive visible design drift as stylisation. Any upstream change reopens that stage and invalidates dependent passes. Stop later work, repair and repeat reviews in order. Never silently carry forward stale sheets or LODs.

## 1:1 recreation before reduction

Use the approved original as the target. Check derived studies against it before relying on them. For original designs, freeze the approved design sheet first. Match the visible design at full resolution. Pixel equality across lighting or media is unnecessary. Document unseen details as inferred. Conflicting references or missing evidence needed to judge a feature mean BLOCKED. Never silently narrow the scope or edit the checker to obtain a pass.

At grey, register the neutral view against the reference with a single camera, scale and position adjustment. Inspect overlays and paired crops without local warping. For each required view record the reference ID, observed contours, landmark positions, spacing and construction. At textured repeat against the original at native size including colour, surface finish and style. Aim for 1:1 design fidelity. Allow small, explained variations that preserve identity, proportions, construction and style. Reject large errors and subtle but conspicuous ones, even if hidden at gameplay distance. Preserve the comparisons. A failed form check returns the whole affected revision to grey. Only the accepted 1:1 textured master with a fresh final reconstruction review unlocks LODs.

### Four colour passes and seven diagnostic passes within grey

Recapture every planned view four times on the same unreduced, textureless mesh. Use temporary opaque matte overrides with soft fill and a camera-relative key. Grey uses neutral studio light for the silhouette, red uses a grazing key from the left, blue from the right and green from above for recesses and overlaps. Keep shadow detail and avoid clipped channels. Lock pose, camera, exposure and mesh across passes. Change only the specified override, key and inspection background. Never recolour a screenshot. These are inspection renders. Remove overrides before texturing.

Inspect each quartet together. Trace suspected dents, gaps, floating layers or pinching through opposing light and adjacent views. Verify against grey and the source. Repair geometry, recapture all eleven sets and repeat review before material work.

For every planned camera also capture **smooth** (neutral smooth shading), **MatCap** (curvature), **view-space normals** (orientation and smoothing), **AO** (contacts), **wireframe** (topology), **linear depth** (volume) and **component IDs** (layer boundaries). Use procedural inspection modes on the identical mesh before texturing. Keep depth ranges stable per camera group, normals in one convention and ID colours stable across views. No production maps, UV baking or authored materials. Inspect hidden contacts with sections or isolation as needed. A missing diagnostic blocks grey completion.

### Required organic form and surface review

For organic work, sculpt continuous volumes first. Inspect smooth silhouettes and curvature against the approved design before introducing facets. Record this early decision and its renders. Resolve bone landmarks, muscle transitions, folds, compression and weight. Shape facial loops around the orbits, lips and jaw. Vary density where anatomical complexity changes. Follow the cheek planes through the temples and the neck into the shoulders. Group plait strands and locks according to flow, tension and taper. Reject visible construction rings, rigid cylinders and mechanical repetition unless the reference calls for them.

Only after the underlying form passes, design facet size and direction around that form. Preserve its silhouette. A clean quad layout is valid. Neither random vertex jitter, subdivision alone nor smooth shading excuses a visible grid. For hard surfaces preserve engineered straightness, planar regions and intentional repeats.

**Every grey review requires the [surface checks](references/stages.md#mandatory-surface-checks) before texturing.** Capture smooth shading on the final unreduced mesh alongside its intended grey finish with identical framing and neutral lighting. This diagnostic cannot replace the earlier smooth sculpt review. Run scripts/surface.py on the evaluated mesh and every planned view, including separate equipment fits. Inspect the normal-derived straight-line map first, then vertical, horizontal, oblique, grid, repetition and curvature evidence against the original, smooth, grey and MatCap views. Inspect silhouette curvature separately along the reference overlay, particularly the jaw, calves, fingers and garment edges.

Trace unexpected patterns across adjoining camera angles, topology and the mesh maps. A bright feature calls for inspection. Reject conspicuous grids, abrupt curvature changes or uniform segmentation absent from the reference. Record why intentional features pass. Correct underlying anatomy or topology before shading, regenerate affected evidence and repeat the review. No missing view, unresolved defect or failed surface decision can advance to textures or LODs.

### Background contrast for every capture

Inspect the entire outline at native size and intended viewing size in colour and greyscale, including fine strands, open gaps, straps, fingers and contact edges. Verify **local luminance separation** on both lit and shadowed sides. A complementary hue alone can disappear in greyscale. Treat any lost contour as a capture failure. Check references and LOD transitions too. Preserve approved originals untouched.

Use a flat unlit backdrop independent of illumination, reflections and exposure. Try charcoal behind bright clay, pale neutral behind dark passes and a reserved contrasting colour for IDs. Keep the same background within a pass and across revisions wherever it works. Choose by the actual edge values. If one backdrop loses part of the outline, supply paired dark and light captures with identical camera, pose, lighting and exposure. Check that every contour is clear in at least one. If the same area disappears in both, fix and repeat. Never add artificial outlines or alter the asset to gain contrast.

Preserve raw depth, normals, AO and IDs unchanged. Apply a contrasting background only outside the true coverage mask in a separate inspection view for data passes. Exclude backgrounds and cast shadows from object masks and heatmaps. For native beauty captures keep the intended scene and supply additional contrast evidence where needed. The studio gradient is optional whenever it obscures an edge.

### Component and assembly reviews

Prioritise the master’s shape and finish. Soulbound uses **high-resolution low-poly** art direction. Preserve deliberate planes and faceted light breaks using as much geometry as needed. Never impose an inferred triangle budget or simplify the master to meet a future LOD target. Honour explicit master constraints and flag genuine conflicts.

Freeze components and dependencies in the ledger. After a whole-object blockout, build each component in isolation and in place. Compare, reject, repair and retest before dependent detail. For characters use separate decisions for facial anatomy, hair, body proportions, hands, feet, each garment, armour piece, weapon and accessory. For other assets use functional parts. Inspect gear both empty and fitted to each actual intended body. Record attachment, grip, clearance and movement evidence where applicable. Proxy fits remain provisional.

After all parts pass, review the complete full-resolution assembly at the end of grey and again after texturing, before LOD work. Check proportions, occlusion, layering, connections, shadows, pose, contact and silhouette in the actual use case. Reopen the responsible part and all affected assemblies on failure. A successful part cannot compensate for another failed part. Preserve partial progress honestly.

### Evidence and blind review

Follow [the comparison protocol](references/stages.md) for matched pairs, 50% overlays, silhouette differences, landmark offsets and thermal maps. Inspect bright regions and subtle local defects. Never use a score as approval. Never weaken checks, substitute missing views, pass a proxy fit or label a custom rasteriser as native engine output. Capture native engine frames and logs where required. Treat unsupported evidence as BLOCKED.

Use fresh-context visual subagents from the current harness where possible. Alternatives include authorised vision-capable Gemini via agy or Claude via Claude Code. Use a clean session per reviewer. Supply neutrally labelled current evidence and approved targets. Withhold time, attempt counts, builder opinions, previous verdicts and other reviewers’ findings until independent decisions are recorded. Compare revisions separately afterwards.

Before reduction, a fresh independent reviewer must see the original references and complete textured master without metrics or annotations first. Ask “Is this a faithful 3D recreation or a recognisably similar interpretation?” Require specific evidence and PASS for faithful recreation only. Self-review may guide repairs but cannot certify this final check. If unavailable, preserve the master and report the outstanding review.

## Decide when to involve the user

Read the current request, prior answers, drawings, existing model and project conventions first. **When the project already establishes the style, intent and constraints well enough, proceed without questions.** Infer missing choices from the closest relevant assets, style guide, companion parts, use case and target platform. For example, continue the edge radii, colour palette and proportions of a matching furniture set without asking the user to pick them again. Follow the user's latest direction over inferred conventions. A consistent style cannot establish an unknown mating dimension.

Infer involvement per decision. Someone may want to choose a silhouette while delegating construction, materials and export. Reassess when feedback changes direction. Avoid a compulsory intake questionnaire or repeated requests to continue.

- **Delegated work.** “You decide”, a clear production brief or a narrowly defined fix usually means proceed through completion. Make coherent, reversible choices. State only consequential assumptions. A request for progress updates alone does not imply waiting.
- **Exploration.** “Help me choose”, uncertainty about a design direction, requests for alternatives or specific feedback on variants signal collaboration in that area. Offer two or three meaningfully different options, ideally comparable silhouettes, sections or small renders. Explain the trade-off, recommend one and invite the user's choice while it is cheap to change. Honour any explicit instruction to wait.
- **Mixed or unclear signals.** Default to autonomous execution for low-cost choices. If the next decision would change the object's purpose, style, fit, cost or downstream use substantially, ask a concrete design question. Include “choose for me” when it is a matter of taste. Use the answer to guide similar decisions. Do not make the user manage the modelling process.

Ask at the point where an answer changes the work. Check whether the evidence already answers it, whether two plausible answers lead to materially different results and whether one can safely be reversed. Use the smallest useful question, in everyday language and the project's units. Group related unknowns into at most a few questions. Explain the consequence and offer a recommended default where justified. Keep reviewer disagreements internal unless they reveal a real preference or missing requirement.

- **Taste.** “The tall back makes the chair look formal. I’d use the lower curve for a relaxed reading chair. Which direction do you prefer, or shall I choose?” Show the alternatives if that helps. If the choice is optional and the user has delegated it, proceed.
- **Required fact.** “Is 42 mm the measured shaft diameter or the finished bore? That changes where the clearance goes.” If the value is missing, parameterise the interface and continue unrelated work. Never treat silence as confirmation of a physical fit, or present an assumed dimension as measured.
- **Conflicting constraints.** Show the actual conflict and ask which requirement may move only when its priority is unresolved. For example, a 50 mm outside width and two 3 mm walls leave 44 mm inside. Ask whether to widen the part or reduce the requested 46 mm cavity.

Keep independent work moving while awaiting a necessary answer. For optional input allow a reasonable opportunity to respond, then use the stated reversible default unless the user asked to decide. Store answers with the working brief and update affected measurements, views and tests. Avoid asking again unless new evidence changes the trade-off.

## Define what success looks like

- Read the brief and inspect the actual references or source model. Record the use, viewing distance or physical process, output formats, required style, measurable limits and explicit exclusions. Distinguish binding requirements from targets and estimates. Preserve existing work in an editable revision.
- Choose a suitable tool and representation. Prefer editable solids and constraints for fitted parts, meshes for sculpted or real-time assets, and reusable instances for repeated features. Follow any tool or sourcing restrictions in the brief.
- Establish units, axes, origin, datums, real or relative scale and acceptable tolerances. Rank explicit dimensions and functional interfaces above apparent photographic proportions. Flag mutually incompatible hard requirements. State consequential assumptions and proceed on reversible decisions.
- Read the relevant sections of [target checks](references/targets.md) to choose tests before building. Use [independent review](references/review.md) for reviewer assignments, prompts, external tools and resolving disagreements.

## Stage 1 · Full reference library

Study every view. Map the silhouette, major volumes, cross-sections, negative spaces, contact points, materials and repeated shapes. Identify at least a few comparable landmarks such as the widest point, shoulder height or hinge axis. Separate perspective, occlusion and intentional departures from true differences.

With no references, derive a short design brief from purpose and style. Choose a recognisable silhouette, a consistent family of curves or angles, a functional layout and a hierarchy of detail. For genuinely open design problems, compare a few inexpensive silhouettes against the same criteria and develop the strongest. Keep invented dimensions and hidden surfaces identifiable as assumptions.

Before creating geometry, assemble every required source, view, detail, dimension and material target for all subjects. For original designs, establish a coherent set of drawings, generated images or dimensioned design views first. Use the character skill's full shot list where applicable. Compare the library against the brief and original anchors, then cross-check views for scale, orientation, occlusion, contradictions and missing surfaces. Fill gaps, correct conflicting unapproved views and repeat the reference review. Freeze the passing library.

## Stage 2 · Grey model

Use all four matte overrides and seven diagnostic modes above in turn. No texture generation, painting, baking, material development or level reduction during this stage. Inspect each construction step before adding detail.

1. **Blockout.** Set scale using a known object, mating part or anatomical guide where relevant. Place the primary masses. Establish consistent cameras and framing. Check the envelope, proportions, silhouette, fit and negative space before investing in detail. Exclude guides and scenery from measurements and deliverables.
2. **Primary forms.** Resolve curvature, transitions, cross-sections, weight, proportion and support. Shape the geometry deliberately. Keep simple primitives where the finished design genuinely calls for them.
3. **Components.** Establish believable construction or anatomy. Define thickness, attachment, clearance, seams, articulation, pivots and deformation where needed. Test movement through its range. Use symmetry with deliberate exceptions.
4. **Detail.** Spend geometry where it changes the outline, contact, function, shadow or close-up appearance. Use surface detail at the intended viewing distance. Keep physical features that affect manufacture in real geometry. Check edge treatment, shading and continuity under neutral light.
5. **Review grey geometry.** Compare full-resolution neutral renders against all reference views. Inspect curvature, contour breaks, joint positions, negative spaces, thickness, overlaps, transitions and small identifying details. Reject approximations that depend on future paint or normal maps to disguise incorrect construction. Rework the form and repeat the grey review until it passes.

## Stage 3 · Textured model

Start material creation only after grey passes for the entire set. Use the accepted full-resolution mesh. Complete UV work, surface detail, textures, baking and shading as required. Keep LOD generation, reduction, tuning and previews disabled throughout. Compare neutral and intended lighting against the reference library and accepted grey model. Check colour relationships, material response, pattern scale, seams, wear, finish and style. Reject material drift or detail that masks a form error. Return geometry defects to grey. Correct surface defects here and repeat the textured review on the full-resolution export.

## Stage 4 · LODs

Only after the full textured review passes may any LOD work begin. Preserve the textured master and derive each level from it. Compare each level against the references and textured master at its intended distance. Inspect matched views and motion across each switch in both directions. Check silhouette, defining details, shading, UVs, deformation, seams, popping and budgets. Reject and rebuild failing levels or tune transitions, then retest neighbouring levels. Return source defects to their earliest stage. Verify the complete chain before handoff.

## Review techniques

Apply the mandatory review loop above to each stage. Use small, rerunnable changes and save recoverable revisions.

1. Measure bounds and relevant counts or solid properties on evaluated geometry. Capture matched front, side, three-quarter and any revealing top, rear, underside, section, wireframe or posed views. Use [the Blender helper](references/targets.md#blender-inspection) when useful. Keep a consistent field of view and scale. Use orthographic views for proportion and match perspective for photographic comparisons.
2. Open and inspect the actual outputs. Rank up to five meaningful discrepancies per view. Include their location and consequence. Never fill a quota with invented faults. Code execution alone cannot establish visual quality.
3. For substantial builds, dispatch independent reviewers with complementary roles following [the review protocol](references/review.md). Keep one modeller in charge of edits. Use different models when available and authorised. Reviewers stay within their assigned scope, return findings and stop.
4. Reproduce findings. Fix the highest-impact cause first. Render or measure again using identical settings and check adjacent views for regressions. Keep a short internal record of the revision, evidence, correction and retest. Never count rerunning an unchanged command as a new critique.
5. Continue while a material defect has a viable correction. If progress stalls, switch technique, diagnose the constraint or identify the missing evidence. Preserve the best result and describe any genuine limitation.

## Verify the handoff

Check the exact delivered revision against the brief and target tests. Reopen or re-import requested exports in a clean context where possible. Check dimensions, orientation, components and relevant materials, motion, fit or budgets again. Distinguish editor counts from exported counts. Keep camera rigs, guides and review data out of asset exports unless required.

Deliver the requested editable source, exports and useful views. Summarise verified dimensions or budgets, material assumptions, consequential changes and unresolved checks. State which review routes actually ran when relevant. Call out unfinished forms, failed hard constraints, missing files and unverified claims explicitly. Label a draft or partial result accurately.
