---
name: 3d-hair-modeling
description: Construct hairlines, brows, grouped locks, braids and facial hair. Use for scalp coverage, strand flow, temple occlusion and hair collisions.
---

# Hair modelling

Follow the [production contract](../../references/production.md) and [specialist routing](../../references/specialists.md). Work within the active stage and return evidence to the same ledger. Apply the selected style from the first blockout.

1. On the approved skull trace the parting, temples, sideburns, occiput, jaw and nape. Set the scalp envelope and camera-visible gaps. Compare forehead width with hair hidden and shown.
2. Block the dominant silhouette as overlapping asymmetric masses anchored at roots. Follow the reference's flow and flatten or sharpen selected planes. Separate a swept lock from a loose strand. Reject accidental tubes, wedges and uniform grooves.
3. For braids, establish a centreline and decreasing cross-section. Alternate each bundle over and under with contact, compression and taper. Check the start at the nape, the path around the shoulder, tie tension and tail. Confirm gravity and profile clearance.
4. Add secondary ridges, tapered ends and sparse flyaways only where supported. Group facial hair by growth direction. Align eyebrows with 3d-facial-modeling. Preserve the eye opening and cheek outline.
5. Inspect the crown and underside as well as the rear, temples and all six oblique views, under a moving key. Test neck rotation, cloak contact and helmet clearance. If a deformation opens a hole, reconstruct the offending root and lock rather than stretching the entire mass.

Compare the bare skull and fitted result using the same camera. Return root boundaries, movement clearances and any obscured facial anchors.

For each failed check record the expected and observed form, view, likely cause and correction. Rebuild at source and recapture the same and adjacent views. After two ineffective attempts change technique. A specialist verdict cannot advance production on its own.

## Independent head review

Keep scalp hair, plait, loose strands and head independently switchable on one rig. Preserve the original reference library. Follow the [capture and evidence protocol](../../references/shape-fitting.md) in every grey revision.

* **Bare.** Hide scalp hair and its shadows, keeping agreed brows and facial features. Inspect the cranial vault from brow to occiput, ear roots, forehead slope and temple width in section. Record inferred regions as uncertain. Never shrink the skull to fix a lock. A deliberately bald design ends here.
* **Hair only.** Hide skin, clothes, proxies and shadow casters. Keep the assembled transform. Check parting direction, root coverage, thickness, negative spaces, overlaps and changes in lock width. Trace the three bundles through the plait. Reject evenly spaced beads, identical tubes or a cap of parallel channels. Use compressed contact faces, broad planes supported by multiple polygons and selective sharp transitions where the art shows them.
* **Fitted.** Restore the exact grey assembly. Check eyebrow clearance, exposed forehead, temple contact, ear occlusion, silhouette, shoulder compression and collision under motion. Compare shape changes in the bare and fitted states before assigning the issue to face or hair. Verify both profiles, both sides at 35°, 54° and 72°, front and back. Supplement with crown, nape and parting sections.

Route local fitting to 3d-constrained-optimisation only when the correct underlying structure exists. Freeze the reviewed skull while fitting hair. Reopen both reviews after skull changes.

## Head studies

Require a current bare head pass and a registered isolated hair library before building locks. Follow the [head study protocol](../../references/head-study.md).

Measure multiview hair thickness against registered bare and complete head silhouettes before and after fitting. Follow the [portrait protocol](../../references/portrait.md).

## Build a style from a settings file

Keep each style as a settings file in parts, such as front, crown, back and loose hair, so it can be rebuilt, adjusted and fitted to another head.

1. **Big locks first.** Get the mass, flow and outline right with broad locks that have a few long planes each. Many small planes read as noise.
2. **Then loose strands** that leave a lock and rejoin it. Strands rooted at one end only can look like floating strips.
3. **Vary the breaks between locks.** Breaks at one height draw bands round the head.
4. **Judge from behind and the side as well as the front**, on the finished head in the target engine. One plait looked right from the front and fell apart from behind.

Parts from different styles only mix if they agree on where the hair flows.
