# Finish a face

This adds to the [portrait protocol](portrait.md) and [head study](head-study.md). It covers what makes a correct head look alive, and the order that keeps each part easy to change. The order is agreed. Parts marked **provisional** are still being tested on a finished head.

| Stage | Work |
| --- | --- |
| Grey | Smooth likeness, then expressions, then planes |
| Textured | Skin, brows, lashes and makeup, then the target engine |

## 1. Get the likeness on a smooth master

Use at least a front, an angled and a **true side** drawing of the same bald head. Without the side view the nose profile is a guess. Check the smooth head beside all three, whole and close up on the eyes, nose and mouth. Show it to the owner before cutting any planes.

- **Measure against the drawing, not against averages.** A fit to average proportions came out too wide. Put both at one scale, using the distance between the pupils, and overlay the outlines. Tabulate widths and heights at the same levels for drawing and model.
- **Check the jaw width on every face.** Read the half width at regular steps below the eyes, once on any guide model and again after the fit. A chin that looked small turned out to be a jaw that was too narrow.
- **If the front and back drawings disagree, choose one** as the authority, and record which and why. Do not average them.
- **Match the light first.** Light direction, softness, exposure and lens change how a face reads. Set them to match the reference before you compare, and before you reshape anything.
- **Keep drawn facets out of the smooth shape.** If the reference is already faceted, its planes can leak into the sculpt as ridges. Trace outlines and feature lines, not plane edges. Keep the skull one continuous curve, then shine a low light across it to find ridges.

## 2. Test expressions

- **Smile.** Raise the cheeks, tighten the lower lids and move the brows as well as the mouth corners. Corners alone read as a smirk.
- **Blink.** Roll the lid over the eyeball. A lid moved straight down lets the eye show through.
- Reset every expression to zero before painting, baking or comparing likeness. Some Blender versions switch a new shape key on.

## 3. Cut the planes

Faceting is a step after the sculpt. The planes are always rebuilt from the smooth master. [Annotate hint lines](same-planes.md#hint-lines) on the base head first, once for every face that shares it. Then follow [adaptive planes](same-planes.md#adaptive-planes) and [choose how strong they are](same-planes.md#choose-the-strength), area by area. Split large panels such as the cheeks into at least two shapes. Drawn panels on a face are [still provisional](same-planes.md#drawn-panels).

## 4. Add brows and lashes as separate pieces

Model them apart from the head, so the planes never cut them and they can be swapped or recoloured. Fix each hair to the skin under its root, so it follows every expression. Cutting planes moves the surface slightly, so check afterwards that no brow sinks in or floats.

## 5. Add makeup in layers

**Provisional.** Makeup can improve a face without changing its shape. Keep contour, highlight, blush, liner and lips as separate masks, each with its own strength and colour.

- Fix the shape first. Makeup must not hide a likeness fault.
- Place it by the form of the smooth master. It must run softly across the planes and **never follow their edges**.
- Paint on the smooth master's texture layout, so the planes can be rebuilt without painting again.
- Keep painted shading faint. Strong painted shadows look wrong when the light moves.
- Review with all layers off, then each one alone, then together. Repeat in the target engine by day and by night.

Decide on skin scattering with [the technique list](techniques.md). It is also provisional.

## 6. Judge the finished face

Look from the front, an angle and the true side, at portrait and play distance, at rest and in the strongest smile and blink. [Use the target engine](techniques.md#judge-it-in-the-target-engine) under its own light as well as Blender. The usual fresh, images-only review still applies.
