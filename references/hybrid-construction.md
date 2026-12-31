# Choosing construction per component

Use the existing [stage order](production.md). Keep the original sources and separate the shape you edit, the shape you inspect and the one the consumer loads. Make the choice by region. One continuous character mesh can contain several regions.

| Job | First experiment | Failure to watch for |
| --- | --- | --- |
| Organic silhouette or expression | Sparse rings following motion, then a Multires sculpt | Lips part, eyelids cross the globe, webbing loses thickness |
| Plate or shell | Continuous parent section, cut panels, controlled bevels | Broken reflections or non-functional gaps |
| Rigid flat form | Explicit planar faces and local edge support | A smoother erases a designed corner |
| Repeated component | One mounted prototype, instance on its host | Floating details or wrong mirrored normals |
| Moving assembly | Real pivots and limits on a scale blockout | Mid-travel collision despite clear endpoints |
| Fine colour or relief | Once grey passes, test a bake at the intended distance | Lost silhouette or seams in motion |

## Record the decision

Record subject, revision, component ID, source digest, real size, camera, projection, consumer, neighbours, construction, retained controls and fallback. Give a reason for adding resolution. Keep fixed measurements at rest and in each stress pose. Define tolerances in context. A visibility regression in an intended closed fold needs review even when the gap is subpixel.

1. During planning choose a neutral baseline and a target-size display. Keep character likeness, creature anatomy, rigid fit and the artwork's intended planes as separate decisions. A low-poly appearance says nothing about required face count.
2. During grey compare editable cage, sculpt level, each smoothing level and final evaluated shape under one camera. Use raw edges and smooth shading. Compare the hero view, a reverse view, silhouette, local sections and interactions with neighbours. Record open boundaries intentionally. Compare reflected highlights across split parts.
3. Test motion on the actual assembled geometry. Include the half-closed eyelid and jaw, compressed cloth fold or overlapping scale as appropriate. Re-run the [fold test](fold-visibility.md), collision checks and [attachment review](assembly-index.md) after changing the stack.
4. Keep one reversible edit that demonstrates propagation. A stored cage plus a disconnected sculpt needs a transfer step. Test both directions, especially thin surfaces. Protect feature groups and handle misses explicitly. No early runtime reduction.
5. After grey passes, map the high-resolution surface, inspect the checker and material boundaries, then reimport the delivered asset. Compare texture density at a common scale and distinguish stacked parts, tiled UVs and accidental collisions. Apply the intended tangent convention, colour space and mip padding. Confirm the target can load the maps offline. Assess actual runtime performance only after full textured review.

## Directed patch test

1. Pick a representative opening or hinge and keep the original sculpt as an immutable target. Specify the intended wall, landmark frame, physical units and active deformation. Trace nested quad loops along both sides of the rim, allowing turn space near each corner. Use a different sample spacing for skin and membranes if needed. An automatic remesh is useful for volume experiments. Accept edge flow only after testing the relevant motion.
2. Project in a declared direction from the intended side. Retain source triangle IDs, barycentric weights and the source hash. Mark misses and grazing or back-facing hits. On a double wall the nearest triangle may belong to the wrong side. Rebind after any topology or projection change.
3. Reserve independent sample rays between the controls. Compare cage, subdivided levels and local sculpt correction separately. Measure both source-to-patch and patch-to-source distance, uncovered rays, silhouette and contact. Report median, 95th percentile and worst region with consistent units. Depth residuals from one camera cannot certify a whole head. A higher level can faithfully converge on the wrong shape.
4. Preserve shape controls at rest. A fixed chin landmark belongs to the stationary test. The jaw needs to carry it during opening. Move a lid along the actual globe and sample intermediate poses. A linear blend between clear endpoints can travel through the eye. Test both sides, closed coverage, self-intersections, local area change, fold visibility, tangents, transfer slip and drift after reset. Assess the shadow in a second light. A dark line alone proves neither contact nor enclosure.
5. Test the exported shape after evaluation, with UVs and materials at the proper stage. Prefer the simplest control layout that survives the tests. Preserve the high-resolution source. Retain a separately verified deformation mesh. Plan lower detail levels for their actual viewing distances only after the textured review.

### Learn from a failed pass

Preserve the baseline and reject the specific failed assumption. When a shape fails twice, change the method, such as switching from a free spatial warp to surface-connected weights. Recheck previous successes. Convert reproducible technical failures into small fixtures with an expected outcome, including a good control. Keep project measurements private and generalise the method. Repeated visual problems need a matched comparison and independent critique.

## UV test

Run the checker on one texture set at a time. Supply UV coordinates per triangle corner, shape (N,3,2), plus three-dimensional positions per triangle corner in xyz, shape (N,3,3). Use the evaluated triangles and active mapping, including object transforms. Export and repeat on the consumer copy. Record the texture resolution. A palette texture can appear correctly coloured even when every UV triangle has zero area.

```sh
blender -b -Y inspected.blend --python-exit-code 1 -P scripts/blender_uv_mesh.py -- atlas.npz --object Shell --object Clasp --uv UV0 --frame 1
python scripts/uv_audit.py atlas.npz audit.json --size 2048 2048
python scripts/uv_gutter.py atlas.npz padding.json --size 2048 2048 --pad 5
```

The script checks the unit square, collapsed areas, unintended positive-area intersections, mirrored winding and geometric density. Touching edges are allowed. Intentional mirrored or stacked charts need a documented exception and an independent check of the intended use. Split UDIMs by tile and localise each tile before running. Inspect a rendered checker for stretch and coverage. Area density alone cannot establish angle quality. These results are diagnostic and grant no approval.

The example assumes Shell and Clasp share a single atlas. List each contributing mesh once. The Blender reader uses the evaluated mesh and triangle loop indices. It does not realise instances or select individual material slots. For mixed atlases, separate the contributing faces on an inspection copy. Use the real width and height. The stretch ratio is the largest principal pixel scale divided by the smallest. A ratio of one means locally isotropic sampling. A triangle can preserve area and still stretch 9 to 1.

Run the gutter test after resolving intersections. It infers connectivity from complete shared edges in world and UV space and checks different islands and the tile boundary. The example asks for five pixels per side, ten pixels between islands. Select a per-side distance for the target filter and intended mip range. A point contact creates no overlap area but leaves zero space. Recompute connectivity after cutting any face. Exact comparisons can split a rounded seam. Verify the reported examples on the export. This test cannot detect close folds in the same island, infer seam intent or prove texture dilation. It can be expensive on large overlapping chart bounds.

Check the actual baked texels, including subpixel trim, unlit colour, colour in the clay lighting and intended roughness and metal response. Verify embedded channels and sampling after import. Keep UV triangles with zero texel centres visible in the report even if a centroid colour check succeeds. Repeat at distance with filtering and at the worst pose. Compare checker size across a join and record justified density differences.

## Local tools

If a reviewed registered set and an existing local Pixal3D checkout are available, run scripts/pixal_plan.py on a fresh output location. Review the printed arguments first. Use equal seeds and resolutions for the single and multiple view trials. Keep test angles out of both inputs. Use the same camera, foreground masks and metric alignment for each alternative model. Never replace an illustration with its inferred rear surface. Local providers, outside reviewers and hardware are optional.

## Regression exercises

From the repository root, run `python -m unittest discover -s tests -p "test_blender_hybrid.py" -v` with Blender on PATH. The optional fixture checks a split paint seam under object scale, a mechanism whose endpoints clear an obstacle, an unsupported box under smoothing and a thin two-sided projection. Run the complete suite for the independent UV tests. Fixture dimensions demonstrate failure modes. Choose project tolerances from the intended use.
