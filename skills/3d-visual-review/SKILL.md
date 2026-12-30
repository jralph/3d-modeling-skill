---
name: 3d-visual-review
description: Independently evaluate references, models, materials and LODs. Use for geometry defects, surface normals, straight-line heatmaps, topology analysis, matched cameras and fidelity reviews.
---

# 3D visual review

For [rotation review](../../references/rotation.md), give a fresh critic the anonymous 72-frame sequence alone before another fresh critic sees reference pairs. Preserve both verdicts.

After the blind verdict, [classify each finding](../../references/findings.md) and assess design fidelity, geometric quality and artistic quality independently. Record controls, uncertainty and the smallest test that could change the verdict.

At every review and retest, request a [fresh blind critic](../../references/review.md#first-visual-verdict) wherever possible. Record the images-only verdict before discussion or diagnostics. Disclose unavailable independent review and keep self-checks provisional.

Use the [specialist protocol](../../references/specialists.md). Generate and review target maps as soon as each reference is available, including reused art. Lock regions and facial landmarks before geometry. Compare blockout and each revision to these targets. Inspect facial displacement and facet distribution where applicable. Resolve disputed edges using other angles.

Follow the [production contract](../../references/production.md) first. Use one project ledger. Read only the modules needed for the active task.

### Evidence and blind review

Follow [the comparison protocol](../../references/stages.md) for matched pairs, 50% overlays, silhouette differences, landmark offsets and thermal maps. Inspect bright regions and subtle local defects. Never use a score as approval. Never weaken checks, substitute missing views, pass a proxy fit or label a custom rasteriser as native engine output. Capture native engine frames and logs where required. Treat unsupported evidence as BLOCKED.

Use fresh-context visual subagents from the current harness where possible. Alternatives include authorised vision-capable Gemini via agy or Claude via Claude Code. Use a clean session per reviewer. Supply neutrally labelled current evidence and approved targets. Withhold time, attempt counts, builder opinions, previous verdicts and other reviewers’ findings until independent decisions are recorded. Compare revisions separately afterwards.

Before reduction, a fresh independent reviewer must see the original references and complete textured master without metrics or annotations first. Ask “Is this a faithful 3D recreation or a recognisably similar interpretation?” Require specific evidence and PASS for faithful recreation only. Self-review may guide repairs but cannot certify this final check. If unavailable, preserve the master and report the outstanding review.

## Review techniques

When a cheek, shell or other plane shows a staircase, inspect the same region on the smooth surface, geometric normals and shading normals. Compare adjacent face normals with split loop normals along the same edge. A large shading jump on a continuous surface can be a misplaced shading boundary. Correct its support or normal interpolation and retest at full size, including a grazing view. A defect that remains in the smooth mesh needs a geometry or camera check.

Apply the mandatory review loop in the production contract to each stage. Use small, rerunnable changes and save recoverable revisions.

1. Measure bounds and relevant counts or solid properties on evaluated geometry. Capture matched front, side, three-quarter and any revealing top, rear, underside, section, wireframe or posed views. Use [the Blender helper](../../references/targets.md#blender-inspection) when useful. Keep a consistent field of view and scale. Use orthographic views for proportion and match perspective for photographic comparisons.
2. Open and inspect the actual outputs. Rank up to five meaningful discrepancies per view. Include their location and consequence. Never fill a quota with invented faults. Code execution alone cannot establish visual quality.
3. For substantial builds, dispatch independent reviewers with complementary roles following [the review protocol](../../references/review.md). Keep one modeller in charge of edits. Use different models when available and authorised. Reviewers stay within their assigned scope, return findings and stop.
4. Reproduce findings. Fix the highest-impact cause first. Render or measure again using identical settings and check adjacent views for regressions. Keep a short internal record of the revision, evidence, correction and retest. Never count rerunning an unchanged command as a new critique.
5. Continue while a material defect has a viable correction. If progress stalls, switch technique, diagnose the constraint or identify the missing evidence. Preserve the best result and describe any genuine limitation.

### Four colour passes and seven diagnostic passes within grey

Recapture every planned view four times on the same unreduced, textureless mesh. Use temporary opaque matte overrides with soft fill and a camera-relative key. Grey uses neutral studio light for the silhouette, red uses a grazing key from the left, blue from the right and green from above for recesses and overlaps. Keep shadow detail and avoid clipped channels. Lock pose, camera, exposure and mesh across passes. Change only the specified override, key and inspection background. Never recolour a screenshot. These are inspection renders. Remove overrides before texturing.

Inspect each quartet together. Trace suspected dents, gaps, floating layers or pinching through opposing light and adjacent views. Verify against grey and the source. Repair geometry, recapture all eleven sets and repeat review before material work.

For every planned camera also capture **smooth** (neutral smooth shading), **MatCap** (curvature), **view-space normals** (orientation and smoothing), **AO** (contacts), **wireframe** (topology), **linear depth** (volume) and **component IDs** (layer boundaries). Use procedural inspection modes on the identical mesh before texturing. Keep depth ranges stable per camera group, normals in one convention and ID colours stable across views. No production maps, UV baking or authored materials. Inspect hidden contacts with sections or isolation as needed. A missing diagnostic blocks grey completion.

**Every grey review requires the [surface checks](../../references/stages.md#mandatory-surface-checks) before texturing.** Capture smooth shading on the final unreduced mesh alongside its intended grey finish with identical framing and neutral lighting. Use this diagnostic for structural inspection. Judge appearance on styled grey. Run scripts/surface.py on the evaluated mesh and every planned view, including separate equipment fits. Inspect the normal-derived straight-line map first, then vertical, horizontal, oblique, grid, repetition and curvature evidence against the original, smooth, grey and MatCap views. Inspect silhouette curvature separately along the reference overlay, particularly the jaw, calves, fingers and garment edges.

Trace unexpected patterns across adjoining camera angles, topology and the mesh maps. A bright feature calls for inspection. Reject conspicuous grids, abrupt curvature changes or uniform segmentation absent from the reference. Record why intentional features pass. Correct underlying anatomy or topology before shading, regenerate affected evidence and repeat the review. No missing view, unresolved defect or failed surface decision can advance to textures or LODs.

### Background contrast for every capture

Inspect the entire outline at native size and intended viewing size in colour and greyscale, including fine strands, open gaps, straps, fingers and contact edges. Verify **local luminance separation** on both lit and shadowed sides. A complementary hue alone can disappear in greyscale. Treat any lost contour as a capture failure. Check references and LOD transitions too. Preserve approved originals untouched.

Use a flat unlit backdrop independent of illumination, reflections and exposure. Try charcoal behind bright clay, pale neutral behind dark passes and a reserved contrasting colour for IDs. Keep the same background within a pass and across revisions wherever it works. Choose by the actual edge values. If one backdrop loses part of the outline, supply paired dark and light captures with identical camera, pose, lighting and exposure. Check that every contour is clear in at least one. If the same area disappears in both, fix and repeat. Never add artificial outlines or alter the asset to gain contrast.

Preserve raw depth, normals, AO and IDs unchanged. Apply a contrasting background only outside the true coverage mask in a separate inspection view for data passes. Exclude backgrounds and cast shadows from object masks and heatmaps. For native beauty captures keep the intended scene and supply additional contrast evidence where needed. The studio gradient is optional whenever it obscures an edge.

## Evidence

Use [the ledger](../../references/stages.md) and [reviewer instructions](../../references/review.md). For character or equipment subjects include all [sheet views](../../references/sheets.md). Use [target checks](../../references/targets.md) for the relevant technical requirements. Require high-res-low-poly facet evidence when that style is selected. The smooth, grey, MatCap, normal and reference images must all be reviewed. Review-only requests can inspect partial evidence but cannot confer a production pass.

### Compare features to the reference

Require both [relative maps](../../references/stages.md#reference-relative-review) alongside all absolute views. Review added and missing lines, orientation, strength, span, edge density, silhouette, proportion, apparent curvature, planar breaks and transition hardness. Check for over-smoothing. For each alert document whether anatomy, construction, paint, lighting, registration or uncertainty explains it. Confirm geometry against adjacent views. No automatic quality score or smoothing pass.

## Spatial evidence

Follow the [reconstruction protocol](../../references/reconstruction.md). Assess each subject during reference preparation. Compare against supported regions throughout construction and at grey review. Verify that appearance and any later conversion or reduction preserve the approved shape. Resolve conflicts against the original views.

## Composition and revision checks

Read [composition and revision review](../../references/composition.md) and the project history first. Establish canonical views and intended relationships, document harmless variation and flag changes to protected features. Test dependent regions before accepting a revision. Keep failed trials in the journal.

For local grey corrections use 3d-constrained-optimisation and the [fitting and head review protocol](../../references/shape-fitting.md). Route hair to 3d-hair-modeling. Compare bare, isolated hair and fitted captures before attributing a facial mismatch. Preserve deliberately bald designs.

## Head studies

Review the bare head, eye contact and per-row width errors separately before fitted appearance. Follow the [head study protocol](../../references/head-study.md).

Include source-matched standalone eye studies, the front pair and individual eyes, all six oblique views and profiles. At grey review require isolated globe and lid renders and bilateral section evidence as described in the head study protocol.

Obtain a separate images-only likeness verdict before revealing technical scores. Follow the [portrait protocol](../../references/portrait.md).

Apply the [construction guide](../../references/construction.md) at the relevant scale. Keep native detail studies independent and check modular character joins uncovered before fitting equipment.

For organic work use 3d-organic-sculpting and the [sculpt and measurement protocol](../../references/sculpt-and-measure.md). Validate reference landmarks under uncertainty before fitting. Inspect the actual mesh across lighting changes. Use [component and motion evidence](../../references/assembly-index.md) for assembled work.
