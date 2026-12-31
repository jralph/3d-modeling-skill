---
name: 3d-clothing-modeling
description: Construct garment patterns, layered outfits and wearable panels. Use for fit, seam placement, clothing folds, hems and material-specific construction.
---

# Clothing modelling

Separate the wearer’s joint shape from garment ease. Check each nested layer in section and inspect both the empty garment and the complete outfit after evaluating the modifier stack. Use the [body and wearable checks](../../references/wearable-fit.md).

Follow the [production contract](../../references/production.md) and [specialist routing](../../references/specialists.md). Work within the active stage and return evidence to the same ledger. Apply the selected style from the first blockout.

1. Mark seam paths, necklines, armholes, closure direction and hem heights on each actual target body. Define inner to outer layers and where each carries weight. Preserve body geometry as a separate revision.
2. Construct panels on a neutral fitting pose. Give layers ease, thickness, lining, edge returns and clearance appropriate to scale. Check reverse faces, cuffs and interior openings on the empty garment.
3. Route every component by behaviour. Use 3d-cloth for drape, 3d-leather for shaped panels and straps, 3d-metal for rigid plates and fittings. Check the boundary where soft material pulls against a rigid anchor. Build this geometry before any texturing.
4. Fit both male and female variants independently. Inspect overhead, underside, shoulder, seat and limb details in neutral and movement extremes. Check seam continuity, fastening reach and collisions through the full layer stack.
5. Remove the wearer and render both empty fits. Preserve the silhouette with hidden simulation guides only. Reject visible proxy bodies, floating trims, unsupported folds or hidden clipping. Correct the responsible pattern or attachment first.

Return layer order, panel construction, attachment references and body-specific fit results to equipment-modeling. Repeat the assembled check after any change to thickness or attachment position.

For each failed check record the expected and observed form, view, likely cause and correction. Rebuild at source and recapture the same and adjacent views. After two ineffective attempts change technique. A specialist verdict cannot advance production on its own.

Apply the [construction guide](../../references/construction.md) at the relevant scale. Keep native detail studies independent and check modular character joins uncovered before fitting equipment.
