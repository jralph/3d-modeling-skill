---
name: 3d-texturing
description: Create UVs, bake maps, author materials and validate full-resolution textured 3D assets after geometry approval.
---

# 3D texturing

Read [deferred appearance tests](../../references/findings.md) from the sealed grey record. Keep the original IDs, questions and views. Capture fresh evidence on the textured master for every test. Reopen grey for form or normal defects.

At every review and retest, request a [fresh blind critic](../../references/review.md#first-visual-verdict) wherever possible. Record the images-only verdict before discussion or diagnostics. Disclose unavailable independent review and keep self-checks provisional.

Follow the [production contract](../../references/production.md) first. Use one project ledger. Read only the modules needed for the active task.

## Stage 3 · Textured model

Start material creation only after grey passes for the entire set. Use the accepted full-resolution mesh. Complete UV work, surface detail, textures, baking and shading as required. Keep LOD generation, reduction, tuning and previews disabled throughout. Compare neutral and intended lighting against the reference library and accepted grey model. Check colour relationships, material response, pattern scale, seams, wear, finish and style. Reject material drift or detail that masks a form error. Return geometry defects to grey. Correct surface defects here and repeat the textured review on the full-resolution export.

## Material loop

[Choose the techniques the asset needs](../../references/techniques.md) first: surface maps, noise, skin scattering, instancing, sway, glow. Leave out the rest. For a face follow [the finishing order](../../references/face-finish.md).

1. Record the accepted geometry fingerprint, intended surface families and material references. Verify UV seams, texel density, overlap intent, padding, tangent convention, map channels, colour space and export settings.
2. Author materials on the unreduced master. Inspect neutral illumination, grazing light and target lighting. Compare relief with the approved geometry and verify the artistically intended planes. Reject baked-in lighting that breaks in motion.
3. Inspect seams, transitions and wear at native resolution and at intended distance. Check texture paths in a clean import, confirm the maps with `scripts/glb_maps.py`, judge the result in the target engine and compare the final assembly with the reference library. Run the independent reconstruction check through 3d-visual-review. Resolve source errors at grey.
4. Preserve the approved textures, full-resolution model and capture evidence. No reduction jobs start within this module.

After grey approval, give hero regions an explicit texel budget based on the closest intended camera. Use [surface evidence](../../references/reference-comparison.md#surface-and-material-decisions) to check seams, painted shadows and repeated details before packing. Recheck density, mip padding and the shared neck strip after packing.

## Character and equipment sheets

Follow [the sheet guide](../../references/sheets.md).

Only after all grey reviews pass, create and apply materials and textures. Keep all LOD work disabled. Capture all 55 engine views per character state, including the paired A and T panels, and all 53 views per standalone item at full resolution using the grey cameras. Compare every panel to its corresponding approved reference and grey render. Check facial identity and expression, hair definition, skin tones, palette, edge treatment, surface response, seams, ornament, fabric folds and readability at gameplay scale. Reject a colour match that loses the reference's craftsmanship or likeness. Correct and repeat. Return shape defects to grey and rebuild dependent sheets. Reimport and review the textured master before recording a pass.

## Spatial evidence

Follow the [reconstruction protocol](../../references/reconstruction.md). Assess each subject during reference preparation. Compare against supported regions throughout construction and at grey review. Verify that appearance and any later conversion or reduction preserve the approved shape. Resolve conflicts against the original views.

Check UV area, unintended overlaps, padding and map conventions against reimported triangles. Palette samples can reproduce a colour while offering no usable paint space. See [construction choices](../../references/hybrid-construction.md).

On a scoped repair of an existing UV set, preserve the source and report changes to the exported triangles, seam splits, material assignments and map channels. Use the [per-corner atlas tests](../../references/hybrid-construction.md#uv-test) on a fresh import and inspect the checker in motion. Reopen geometry defects separately. This repair cannot approve the source or advance an unfinished build.
