# Keep the same planes at every distance

The faceted style is a design, not a side effect of a low triangle count. Decide where each visible plane goes, then keep those planes in the detailed model, the game model and every distance version.

## Full

1. **Design the planes on the dense master.** Name each visible plane as a patch in the region labels used by [the facet check](stages.md#facet-comparison). Every plane still has many supporting polygons here. Approve the look at grey and textured.
2. **Build the game model on those patches** after textured approval. Keep every patch's corners and borders. Inside a border use as few triangles as the shape allows and give the patch one shading direction. Keep eyes, lids, lips and joints smoother, with enough loops to bend.
3. **Make distance versions by merging neighbouring patches**, starting with those that turn the least. Protect the outline.
4. [Check the result](#check-the-game-model) against the approved master.

## Standard and light

There is no separate sculpt. Draw the patches straight into the game mesh. A plane can be a single triangle or quad. The rule of many polygons per plane applies to full only.

Label every triangle with its plane, using `smooth` for areas meant to be smooth, and run `python3 scripts/facets.py mesh.obj regions.json facets.json --direct`. Record `labels`, `measurements` and `plane_finding`, which describes the planes you designed. If most planes are single triangles, the mesh is probably a raw reduction. Design the planes, or give `single_reason` for a genuinely simple shape. The triangle count must be within the asset's budget.

## Never use automatic reduction as the finished model

Decimate and similar tools choose their own planes. Use them on a throwaway copy to explore, then draw the planes you want.

## Check the game model

Render plane IDs of the master and the game model from one camera at the real play size. Use one flat colour per patch on black, with no lighting or anti-aliasing. Hide other subjects.

```sh
python3 scripts/plane_match.py master-ids.png game-ids.png planes.json
```

It passes when every master plane covering at least 8 × 8 pixels is present, and no border or outline has moved more than 2 pixels. Smaller planes may merge into a neighbour. The game model may not add borders the master lacks. The colours need not match. These are **working values** from the Soulbound style study at 4K. Change them with --min-px and --shift-px and record a `limits_reason`.

List the views to compare under `plane_views` in scope.json, chosen from that subject's lod_views. Standard and light subjects in this style need at least one. Full subjects can opt in and new game characters should. In the lod row add:

```json
"plane_match": {"far":{"report":"planes.json","master":"master-ids.png","game":"game-ids.png"}}
```

The checker repeats the comparison. Also watch the switch between versions in motion and check that planes hold their shape in the strongest pose. A blind reviewer should describe designed planes, not a rough mesh.
