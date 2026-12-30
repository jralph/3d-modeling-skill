---
name: high-res-low-poly
description: Direct the high-resolution low-poly aesthetic for Soulbound or other stylised assets. Use for sculpted organic anatomy, deliberate planar shading, visible mesh grids and facet design.
---

# High-resolution low-poly

Follow the [production contract](../../references/production.md) first. Set `"style":"high-res-low-poly"` in scope.json. Use the subject's own references and camera rules. A low-poly appearance does not impose a low triangle count.

**The viewer should see designed planes, never the underlying tessellation.** Build each visible facet from a connected group of supporting polygons. Prefer many small faces per plane. Preserve continuous silhouettes, especially eyelids, lips, jaw, fingers and joints. A triangle-shaped artistic plane may itself contain hundreds of triangles. Reject an exposed regular grid, unrelated shading seams or one visible facet per mesh face. Judge deliberate straight edges against the subject, especially armour, blades and architectural elements.

## Work within grey

1. Freeze the original design and choose landmarks, plane boundaries and deliberately soft areas. Label what must read from the intended distance and what must survive a close-up.
2. Construct the reference planes first, preserving flat areas and deliberate edges even under smooth shading. Never round a form to reduce heatmap brightness. For characters establish the skull, brow, eye sockets, cheek masses and lip transitions before stylisation. Resolve muscle flow, cloth tension and hair masses. Check the silhouette from both sides and obliques. Reject anatomy faults here. Store the passing smooth source and matched renders.
3. On an editable revision, group supporting faces into deliberate planes. Follow anatomy, grain or construction. Change plane size according to function. Broad quiet forehead planes contrast with smaller planes around the eyelid and nose. Avoid identical widths, parallel bands and random noise.
4. Blend smooth transitions with local planar shading and selectively sharp creases. Keep highlights coherent within a plane. Test neutral light, grazing keys and moving highlights. Recheck the smooth override on the styled revision against the original smooth source.
5. Run the [required surface checks](../../references/stages.md#mandatory-surface-checks) and [facet comparison](../../references/stages.md#facet-comparison). Inspect the visible boundaries against wireframe, normals, MatCap and the actual mesh groups. Record unintended internal breaks, shading discontinuities and retests. Reimport the export to confirm intended normals and sharp boundaries survive.
6. Reject an unintended grid visible under any revealing key, a collapsed silhouette or a plane matching individual triangles by accident. Repair form first, then edge flow, then normals. After two ineffective attempts switch technique. Textures cannot disguise unacceptable geometry. No production LOD work before the textured master passes.

## Blender technique choices

Choose tools for the observed problem. There is no compulsory modifier stack.

- Use Multiresolution or Subdivision Surface for smooth primary and secondary forms. Voxel Remesh can join sculpted masses on a duplicate. Protect thin features, recreate deformation loops and check dimensions afterwards.
- Try coarse Dyntopo for broad masses. Preview actual brush density and refine locally before facial detail. Keep a recoverable source because changing topology affects downstream UVs and weights.
- Flatten and Scrape brushes can establish a visual plane across many faces. Check the contour before and after every major plane change.
- Use bevels for highlight width, sharp edges for selected breaks, smooth shading inside curved groups and custom split normals to unify broad planes. Try Weighted Normal with Keep Sharp on suitable regions. Verify shading after export. Avoid indiscriminate flat shading or weighting across soft anatomy.
- Test Decimate, including Planar mode, only on a disposable copy to explore plane direction. Never replace the approved dense master with the reduced result or count it as a production LOD. Transfer the useful plane design back to the full-resolution mesh.
- Use Triangulate to check actual export diagonals and their effect on normals. Changing triangle orientation alone cannot establish an artistic plane. Compare evaluated results before baking and after reimport.

At textured and LOD reviews preserve the design through motion, lighting changes and actual viewing distances. Reopen grey if material work exposes construction defects.
