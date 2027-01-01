---
name: high-res-low-poly
description: Direct the high-resolution low-poly aesthetic for Soulbound or other stylised assets. Use for sculpted organic anatomy, deliberate planar shading, visible mesh grids and facet design.
---

# High-resolution low-poly

Use [the finding protocol](../../references/findings.md) to separate physical plane changes from normal boundaries and pigment. Recheck discontinuities on the smooth control before changing a sculpt. Preserve intentional edges supported by the design.

Follow the [production contract](../../references/production.md) first. Set `"style":"high-res-low-poly"` in scope.json. Use the subject's own references and camera rules. A low-poly appearance does not impose a low triangle count.

For [humanoid planes](../../references/blender-humanoid.md), use a planar head to understand light breaks. Design the actual planes from the character. Compare an identical smooth override before revising anatomy to fix a shading grid.

**The viewer should see designed planes, never the underlying tessellation.** At full level build each visible facet from a connected group of supporting polygons. Prefer many small faces per plane there. At standard and light [draw each plane straight into the game mesh](../../references/same-planes.md#standard-and-light). Preserve continuous silhouettes, especially eyelids, lips, jaw, fingers and joints. A triangle-shaped artistic plane may itself contain hundreds of triangles. Reject an exposed regular grid, unrelated shading seams and, at full level, one visible facet per mesh face. Judge deliberate straight edges against the subject, especially armour, blades and architectural elements.

## Facet size

Take plane sizes from the project's references. As a starting point use the smallest planes on faces, hands and bodies, slightly larger ones on fitted clothing and equipment depending on shape, and the largest on broad areas such as skirts. Apply the same rule to every person, creature and monster. Buildings and landscape use a grander, quieter version that is still noticeable. Eyes, eyelids and lips stay smooth. [Choose the strength](../../references/same-planes.md#choose-the-strength) on the real asset, area by area.

After textured approval [carry the same planes](../../references/same-planes.md) into the game model and every distance version. Never let an unguided reduction tool choose them.

## Work within grey

On the guided route, approve the smooth foundation first, then review the generated primary and secondary planes in the same order below.

Begin with the [target maps and ordered evidence](../../references/specialists.md). Plan quiet areas, facet scale, direction and contrast per region while studying the artwork. Capture and review each step. Repair failures and retest adjacent regions.

1. **Foundation.** Retain an editable dense master. Establish support, proportion, silhouette and joint behaviour. Check structural soundness with a smooth override. Preserve purposeful straight segments and plane breaks.
2. **Primary planes.** Establish broad changes of direction with each mass. Follow the reference through the forehead, orbit, cheek and jaw or equivalent construction features.
3. **Secondary planes.** Subdivide visual masses selectively around features, folds and accents. Support each visual plane with many connected faces. Avoid uniform noise or grids.
4. **Shading.** Mix flat, smooth and sharp transitions by region. Compare intended and smooth captures under neutral, grazing and moving lights. Confirm the result survives export.
5. **Styled grey.** Decide 1:1 visual fidelity here. Reject both missing characterful planes and exposed tessellation. Inspect projected facet distribution in every view and confirm with normals and actual mesh group evidence. Reopen the earliest responsible step. Never round a form or scatter vertices to cool a map.

## Blender technique choices

Choose tools for the observed problem. There is no compulsory modifier stack.

- Use Multiresolution or Subdivision Surface for smooth primary and secondary forms. Voxel Remesh can join sculpted masses on a duplicate. Protect thin features, recreate deformation loops and check dimensions afterwards.
- Try coarse Dyntopo for broad masses. Preview actual brush density and refine locally before facial detail. Keep a recoverable source because changing topology affects downstream UVs and weights.
- Flatten and Scrape brushes can establish a visual plane across many faces. Check the contour before and after every major plane change.
- Use bevels for highlight width, sharp edges for selected breaks, smooth shading inside curved groups and custom split normals to unify broad planes. Try Weighted Normal with Keep Sharp on suitable regions. Verify shading after export. Avoid indiscriminate flat shading or weighting across soft anatomy.
- For characters and clothing, annotate the smooth model with [hint lines](../../references/same-planes.md#hint-lines), then cut the planes. Use [drawn panels](../../references/same-planes.md#drawn-panels) on a body and [adaptive planes](../../references/same-planes.md#adaptive-planes) on clothing. Split every large panel into at least two shapes.
- The skill's own script for planes from a finished smooth model is the provisional [guided Decimate](../../references/same-planes.md#guided-decimate). It protects painted features, saves its layout and can be run again after any change to the smooth model.
- Otherwise test Decimate, including Planar mode, only on a disposable copy to explore plane direction. Never replace the approved dense master with the reduced result or count it as a production LOD. Transfer the useful plane design back to the full-resolution mesh.
- Use Triangulate to check actual export diagonals and their effect on normals. Changing triangle orientation alone cannot establish an artistic plane. Compare evaluated results before baking and after reimport.

At textured and LOD reviews preserve the design through motion, lighting changes and actual viewing distances. Reopen grey if material work exposes construction defects.

## Spatial evidence

Follow the [reconstruction protocol](../../references/reconstruction.md). Assess each subject during reference preparation. Compare against supported regions throughout construction and at grey review. Verify that appearance and any later conversion or reduction preserve the approved shape. Resolve conflicts against the original views.

Lay out and review facial plane groups on the first blockout, before detail sculpting. Follow the [portrait protocol](../../references/portrait.md).

Apply the [construction guide](../../references/construction.md) at the relevant scale. Keep native detail studies independent and check modular character joins uncovered before fitting equipment.

Choose support geometry, visible facets and runtime cost independently. Keep a smooth comparison at the same scale. See [construction choices](../../references/hybrid-construction.md).
