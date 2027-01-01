---
name: 3d-optimization
description: Derive LODs, evaluate transition distances and test runtime budgets on an approved textured master. Use for game asset reduction, impostors and performance verification.
---

# 3D optimisation

At every review and retest, request a [fresh blind critic](../../references/review.md#first-visual-verdict) wherever possible. Record the images-only verdict before discussion or diagnostics. Disclose unavailable independent review and keep self-checks provisional.

Follow the [production contract](../../references/production.md) first. Use one project ledger. Read only the modules needed for the active task.

## Stage 4 · LODs

Only after the full textured review passes may any LOD work begin. Preserve the textured master and derive each level from it. Compare each level against the references and textured master at its intended distance. Inspect matched views and motion across each switch in both directions. Check silhouette, defining details, shading, UVs, deformation, seams, popping and budgets. Reject and rebuild failing levels or tune transitions, then retest neighbouring levels. Return source defects to their earliest stage. Verify the complete chain before handoff.

For the faceted style [rebuild from the approved planes](../../references/same-planes.md) and compare their borders. Unguided whole-mesh Decimate is never a finished level.

## Reduction loop

1. Confirm the textured stage and independent reconstruction pass through the ledger. Define target screen coverage, budgets and transition distances from the project. Preserve the master and record a baseline.
2. For each requested level preserve functional interfaces, silhouette breaks, intentional shading boundaries, deformation loops and material seams. Check triangles, vertices, draw calls and actual target performance separately. Avoid treating triangle reduction alone as a performance result. A viewer without a window must [wait for the graphics card](../../references/techniques.md#time-it-honestly), or its times are false.
3. Run both forced-level matched captures and live bidirectional switches. Test movement, neighbouring LODs, lighting, animation, attachments and camera speed. Record switch conditions and any fade or hysteresis. Static comparisons cannot verify live transitions.
4. Repair a failing level at its source. Return master defects to the appropriate earlier stage, rebuild affected levels and retest. Preserve the originals. Use [target checks](../../references/targets.md) before delivery.

## Character and equipment checks

Only after every textured subject passes may reduction, automatic generation, impostors or LOD tuning start. Keep all thirteen sheets intact. For each level capture separate matched evidence against the original references and accepted textured master at the intended screen size. Check face and hair silhouette, fingers and grips, straps, weapons, garment edges, contact, shading and animation where applicable. Test transitions in both directions. Reject distracting pops, vanishing identifiers or clipping even when budgets pass. Revise failing levels and repeat adjacent transitions and the full chain review.

## Spatial evidence

Follow the [reconstruction protocol](../../references/reconstruction.md). Assess each subject during reference preparation. Compare against supported regions throughout construction and at grey review. Verify that appearance and any later conversion or reduction preserve the approved shape. Resolve conflicts against the original views.
