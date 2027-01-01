# Keep the same planes at every distance

The faceted style is a design, not a side effect of a low triangle count. Decide where each visible plane goes, then keep those planes in the detailed model, the game model and every distance version.

## Choose how to make the planes

| Route | Use it when |
| --- | --- |
| [Drawn panels](#drawn-panels) | **The standard for a character's body.** Planes must follow the anatomy |
| [Adaptive planes](#adaptive-planes) | **The standard for clothing**, boots and anything where the exact line does not matter. Much quicker to set up |
| [Guided Decimate](#guided-decimate), provisional | You have a finished smooth model and want planes rebuilt by script |
| [Drawn by hand, full](#full) | The routes above fail review, or the design needs exact placement |
| [Drawn straight into the game mesh](#standard-and-light) | Simple gear, buildings, scenery and clutter |

## Adaptive planes

**The agreed standard for characters and clothing.** On a body, [drawn panels](#drawn-panels) guide the cut. This replaces guided Decimate as the way to cut planes. The smooth master, the painted groups and the saved layout stay. The skill does not include the cutter yet. `blender_facets.py` still cuts by guided Decimate, and its `--apply` step can put on an adaptive layout saved in the same form. The stage checker has not been tried on such a layout. Props, hard gear and buildings are still being compared.

- **Follow the form.** Planes are large where the surface is flat and small where it bends, at features, joints and folds. They may run longer along a limb or fold.
- **Keep the flow irregular**, as if cut by hand. It should break up straight lines. A face matches left to right, but its planes do not line up in a straight row down the middle.
- **Fail any visible square grid, neat ring or row** on skin, cloth or leather, including cuffs, belts and hems. These often start as plain rings, so round them and make them slightly uneven before cutting. Hard metal such as a buckle may keep clean flat faces.
- **Annotate first.** Draw [hint lines](#hint-lines) on the base model before cutting, so planes follow its forms.
- **Split every large panel into at least two shapes.** One big piece, such as a whole cheek, looks unfinished. Give the two shapes slightly different directions, or the split will not show. This is a working rule from the owner's review of a face.
- **Cut once, use many times.** Cut one layout on the shared smooth head and store it as places on that surface. Every face on that mesh reuses it. Cut again if the mesh's points or their order change.
- **Start from the smooth master**, never from a mesh that already has planes. Limit how far a plane may sit from the smooth shape. Protect [openings and thin rims](#guided-decimate).
- **Make strength a dial for each kind of asset**, separate from the cut. Faces sit halfway between the subtle and strong settings. Use the same value on the body so the neck matches.
- **Let planes give the shape and real material give the surface.** Keep weave, grain and stitching on clothing, inside the planes. Flat planes with a believable cloth texture give the style its modern feel. Never paint planes into the texture.

### Hint lines

Annotate the base model before cutting any planes. On a body, go on to draw the [panels](#drawn-panels) themselves.

1. **Finish the smooth master** and approve its form. Hints steer the planes. They do not repair a weak shape.
2. **Annotate it with two kinds of line.**
   - **Edge lines** go where two forms meet, such as a crease or the border of a muscle. Planes stop at the line and never cross it.
   - **Flip lines** run along a form, such as the length of a muscle. Planes on one side are mirrored across the line on the other.
3. **Cut the planes** with the lines as a guide.
4. **Check in motion.** Bend the nearby joints through their full range. Look for planes that fold, stretch or cross an edge line, as well as how it looks at rest.

Draw only the lines that explain the form. If a result looks wrong, change the lines or the master and cut again. Do not repair the planes by hand.

**Store the hints with the base model**, as places on its surface and not as fixed positions in space. Anything that shares its layout, meaning the same points in the same order, then inherits them, whatever its shape. Clothes, creatures and props with their own mesh need their own lines. If the base mesh's points or their order change, place the hints again.

### Drawn panels

**Proven on one body at rest.** The owner approved a finished woman's body made this way. Only still poses have been checked. [What is still untested](#not-proven-yet) is listed below. The look is a few large flat panels, mirrored shapes such as diamonds and trapezoids, and an outline that stays round from every angle.

The skill does not include these scripts yet. They are still written for that one body. The steps and settings are here so the method can be repeated.

1. **Draw** the panel corners and the panels between them on one side of the smooth master, and mirror them.
   - **Torso:** mostly four-sided panels, with corners where the form turns.
   - **Arms and legs:** long unbroken lines down the limb, crossed by leaning breaks at uneven heights. Rows of equal diamonds look like a harlequin costume.
   - **Fingers and toes:** do not draw them. They are sliced in step 4.
2. **Check the drawing** before cutting. Every inner side must belong to exactly two panels, with no gaps, unknown corners or unused corners.
3. **Cut, then round.** Cut the planes on the drawn lines. Then split the small triangles inside each panel and move their points onto the smooth body. The outline becomes round while each panel is still lit as one plane.
4. **Finish the small parts.** Slice fingers, toes and feet into one plane for each side of each segment. Join leftover strips and straighten ragged borders. After rounding, a panel is only a label on its triangles, so borders can change without changing the shape.
5. **Break up panels that fold**, tested at rest and with the arms out.
6. **Measure** how far the outline sits from the smooth body.
7. **Look** in the target engine, whole and close up, in the real clothes.

**Settings that worked.** They come from one adult body, so treat them as a starting point.

| Setting | Value | What it does |
| --- | --- | --- |
| Size | 4 | How much further apart the largest and smallest planes may be |
| Stretch | 4 | How many times longer than wide a plane may run |
| Merge | 20° | Neighbours this close become one plane, but never across a drawn line |
| Step | 14° | How clearly the surface turns at a drawn line |
| Shift | 4 mm | The furthest a corner may move to make that step |
| Round | 1 | 0 keeps an angular outline, 1 follows the smooth body |
| Round tolerance | 1 mm | How closely the rounded outline follows |
| Bend | 0.25 | Where joint weights change by more than this, a panel gets extra points |
| Fold limit | 0.86 | A panel less flat than this in either test pose is broken up. 1 is perfectly flat |

That body came to 21,868 triangles in 2,262 panels. Its outline was 0.8 mm off on average and 1.8 mm at the 95th percentile.

**Light each panel in one direction.** Add up the area vectors of its small triangles and store the result in the normals of all of them. Working out flatness for each small triangle in a shader shows thin lines like scratches.

**Ray traced shadows.** A large rounded panel can shadow itself and show dark blotches. Starting the sun's rays 10 mm off the surface cured it, where 4 mm did not. Lamps are untested.

**What failed.** Wrapping panels round a torso or leg automatically looked too regular, and it left spikes on the legs. Blender showed crumples in a raised armpit that the target engine did not, so judge poses in the engine.

**Faces. Provisional.** Slice the smooth head along the panel sides instead of cutting and rounding it. No point moves, so the likeness, eyes and lips stay exact, and anything undrawn stays smooth. Merging more did not give a face fewer panels. They need drawing. The first trial took 27,180 triangles against 10,100, so it still needs thinning inside each panel. Its look was liked, apart from the cheeks, which need the split described above.

#### Not proven yet

- Movement in a clip, sitting and deep bends. [Check in motion](#hint-lines) before approving a body for animation.
- Frame cost, distance versions, and a man's body.
- Texture coordinates and shape keys through the cut.
- The stage checker on a body made this way, and an independent review.

### Before review

Check every face that uses the layout for planes that have turned over, and look for slivers. Check points across each plane, not only its corners, for a lower layer poking through. Then look in the target engine from the front, an angle, the side and the back, and in motion.

## Guided Decimate

**Provisional.** One finished likeness has been through this route and kept its likeness, in a bold and a soft version. It has not yet been proved in the target engine, on hair or hands, on a full body in motion or in the middle and far versions. Keep the other routes available.

Treat faceting as a repeatable post-processing step. The smooth model is the master. The planes are rebuilt from it with saved settings, so plane size can change late without another sculpt. Put every fix you can in the smooth model or the painted groups, because a new run replaces hand edits on the result.

1. **Finish the smooth model on the shared base mesh.** Follow [the face order](face-finish.md) for a head. Approve its likeness from the front, an angle and the true side with a blind review first. Planes cannot rescue a weak likeness. Keep the report as `smooth_review`.
2. **Paint the vertex groups, once per base mesh.** Two are needed, and a third, `Whole`, protects thin rims, as described below. `Smooth` is 1 on eyes, lids, lips, ears, nostrils and the inside of the mouth. `Detail` sets plane size: 1 is about 9 mm, 0.5 is 17 mm and 0.25 is 34 mm. Around the nose paint Smooth for about 10 mm round each nostril and ask for no plane smaller than that.
3. **Run the script.** Blender 5.3, no add-ons. Every output must be new.

```sh
blender -b head.blend --python-exit-code 1 -P scripts/blender_facets.py -- --object Head --save head-layout.npz --out head.glb --evidence head-r1
```

4. **Review front, three-quarter, side and from below**, at rest and in the strongest expression. If a plane crosses a form, repaint the groups and run again.
5. **Reuse the layout** on every other face that shares the base mesh, with `--apply head-layout.npz` instead of `--save`. Shape keys, bone weights and the skeleton follow. Start each face from a copy of the base file. A different base mesh, or one with its faces reordered, is refused. Repeat the likeness review for each face.
6. **Clothing and props** use `--cloth` and a plane size in metres, with no painting. Start with 0.03 for a bodice and 0.045 for a skirt. Leave out buckles, cords and other tiny parts and add them back afterwards. One small part moved about 35 mm in testing.

The defaults ask for 1,050 planes and thin the smooth areas to about 4,500 triangles. Change them with `--planes` and `--smooth-tris`. `--flat` is the angle, 5° by default, within which neighbours join into one plane.

**Protect openings and thin rims before thinning.** Areas painted `Smooth` get no planes, but they are still thinned, which left the nostril rims and lid folds ragged on the first finished head. Paint a third group, `Whole`, at 1 on the edges where skin meets the lining of a nostril, eyelid or mouth, with one ring on each side, on the whole nostril passage and on the tight fold above the eye. The script keeps those points exactly and stops if one is lost. Keep the group to thin areas. If it needs more triangles than `--smooth-tris` allows, the script says so. On that head 6,000 kept clean rims at 7,248 triangles in all. Compare the rims close up with the smooth head before accepting a result.

### Choose the strength

Strength can differ between areas of one model. Show the owner at least a bold and a softer version of the real asset, because a choice made on a test head may not hold. Two separate things set it:

- **Plane size** comes from the `Detail` group. Smaller planes read as softer. Use smaller ones where a face expresses itself, such as the chin, mouth, nose and between the brows, and larger ones on the skull and other areas that hair or clothing will cover. A change needs another run.
- **Flat lighting** is how far each plane is lit as flat instead of round. It can be changed without cutting new planes. The script writes a mask in the alpha of the `Facet` colour attribute, 0 for smooth and 1 for faceted. A small shader blends the round and flat normals by that mask and a strength. Add a painted mask for each area that needs its own strength, such as slightly stronger cheeks. **Provisional:** this has not been joined to a finished skin material in a game.

Save the chosen settings with the asset.

**Check by hand.** Look for dents under the eyes, zigzags under the jaw, slivers and folded planes beside a wide open mouth. Touch up the output only when repainting cannot fix it, and list each touch-up so it can be repeated.

**Texture coordinates.** A head or body result has none, because its mesh is new. Take them from the smooth master: for each corner, find the nearest point on the smooth surface and copy its coordinates. Choose the patch of the layout from the middle of each triangle and keep all three corners in it, or the picture smears across a seam. This worked by script on one finished head. The skill's script does not do it yet. Paint on the smooth master's layout, so a new run needs no new painting. Check with [the UV test](hybrid-construction.md#uv-test). Clothing keeps its coordinates, which need checking for stretch.

What did not work on the test heads: unguided Decimate broke eyes, lips and ears. Planar mode left ragged borders. Un-Subdivide followed the old polygon grid. Voxel Remesh lost the eyes and lips. QuadriFlow refused open head meshes.

### Record it

Set `"facet_routes":{"hero":"guided-decimate"}` in scope.json before the reference stage. At grey the planed mesh is the styled master and the smooth model is its foundation. It is not an LOD. Use mesh.obj and regions.json from the evidence folder, and run `facets.py` on them with `--direct`. Then add this to `facets` for a full subject or `mesh` for a standard or light one:

```json
"guided": {
  "report":"head-r1/facets-run.json", "source":"head.blend", "start":"head-r1/mesh.obj",
  "layout":"head-layout.npz", "smooth_review":"reviews/head-smooth.md",
  "touch_ups":"Flattened one sliver under the left jaw"
}
```

Omit layout for clothing. Omit touch_ups if the mesh is untouched. The checker ties the planes to the exact smooth model, layout and settings. If the smooth model changes, run the step again and repeat the reviews. Single-triangle planes are allowed on this route only. Every other full check still applies.

For the middle and far versions keep the approved planes as the master and [compare the borders](#check-the-game-model).

## Full

This is the original route, with planes placed by hand.

1. **Design the planes on the dense master.** Name each visible plane as a patch in the region labels used by [the facet check](stages.md#facet-comparison). Every plane still has many supporting polygons here. Approve the look at grey and textured.
2. **Build the game model on those patches** after textured approval. Keep every patch's corners and borders. Inside a border use as few triangles as the shape allows and give the patch one shading direction. Keep eyes, lids, lips and joints smoother, with enough loops to bend.
3. **Make distance versions by merging neighbouring patches**, starting with those that turn the least. Protect the outline.
4. [Check the result](#check-the-game-model) against the approved master.

## Standard and light

There is no separate sculpt. Draw the patches straight into the game mesh. A plane can be a single triangle or quad. The rule of many polygons per plane applies to full only.

Label every triangle with its plane, using `smooth` for areas meant to be smooth, and run `python3 scripts/facets.py mesh.obj regions.json facets.json --direct`. Record `labels`, `measurements` and `plane_finding`, which describes the planes you designed. If most planes are single triangles, the mesh is probably a raw reduction. Design the planes, or give `single_reason` for a genuinely simple shape. The triangle count must be within the asset's budget.

## Never use unguided reduction as the finished model

Left alone, Decimate and similar tools choose their own planes and damage small features. Use [the guided route](#guided-decimate), or use them on a throwaway copy to explore and then draw the planes you want.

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
