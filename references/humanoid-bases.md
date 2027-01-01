# Humanoid foundations

Use a suitable authorised neutral base mesh wherever possible when building or rebuilding a humanoid. Decide separately for the head and the body. The unequipped character in opaque modesty garments is a delivery state. Its filename cannot establish how the anatomy was made. Preserve the [same four stages](production.md) and [record each decision](stages.md#record-humanoid-anatomy).

## Choose each region

1. Start with the original artwork. Locate the strongest relevant earlier fit, even if a later version exists. Trace the head and body back to their original anatomical sources. Check project records, supplied files, hidden source collections and authorised libraries. Verify neutrality in the authoring tool. Inspect the basis, keys, modifiers and transforms against the original. A hidden mesh can contain prior edits.
2. For a fresh build, including “from scratch”, fit new working copies of clean sources after reference approval. Keep previous character geometry, fitted deltas and surface maps out of the new build. Preserve those earlier results as read-only comparison evidence. A repair may retain the specified geometry within the requested scope.
3. Only build a region directly if the user explicitly excludes anatomical bases or no suitable permitted source is accessible after checking. Record the instruction or the specific compatibility, availability or rights issue. A missing body never disqualifies a suitable head. Where a particular source is required and inaccessible, report that gap and continue independent work.
4. Verify the lineage of the working objects in the saved scene before accepting the result. Follow the [Blender fitting guide](blender-humanoid.md) and [measured eye checks](head-study.md#measured-eye-integrity). A plausible neutral source is no guarantee of likeness.

## Source and scope

1. Read provenance and compatibility information before import. Check project and user assets first. Then consider a suitable independently licensed source such as the **Human Base Meshes** bundle in [Blender's asset libraries](https://www.blender.org/download/demo-files/). Verify the exact download, licence and permitted uses. A price of zero alone conveys no rights. Check evaluation, modification, collaborators, commercial distribution, runtime customisation, automation and sharing separately. Record unknowns and omit unverified uses.
2. Keep source files, licence text, original URL or project ID, revision, digest and any attribution with the project. Keep third-party content, adapted assets and credentials out of skill packages. Do not execute embedded scripts. Use a working copy. Preserve the original skeleton, UVs, shape keys, index order and bind pose where needed. Disable automatic LODs. Remove imported surface materials from grey reviews. Do not texture, bake or reduce.
3. If authoring a reusable mesh, begin with a neutral continuous skull, neck, torso and limbs. Design loops for lid closure, oral cavity, ear attachment, joint flexion and digits. Establish scale and bind conventions. Keep identity, body variants and style in separate editable layers. Test a second distinct fit before claiming compatibility across characters. Version changes to interfaces and invalidate affected fits.

## Optional local inventory

Run these from the suite root. The read-only helper lists candidate files under one authorised asset folder. It cannot judge visual quality, infer a licence or approve production. It follows no nested symbolic links. It performs no downloads.

```sh
python3 scripts/humanoid_base.py path/to/project/assets
python3 scripts/humanoid_base.py path/to/project/assets --manifest path/to/sources.json --use study
```

For a pinned comparison supply one record per source file and object. Paths are relative to the asset folder. Copy the file digest from discovery. Record only uses you have checked. The example is a template.

```json
[
  {
    "id": "anatomy-a",
    "path": "people/master.blend",
    "object": "Body",
    "source": "Project art library",
    "version": "2",
    "licence": "Project-owned",
    "uses": ["study"],
    "sha256": "REPLACE_WITH_DISCOVERY_DIGEST"
  }
]
```

Verify a candidate's exact object and contents in the authoring tool. A missing source, digest mismatch or undeclared use excludes that candidate. Retain the other results. A changed source needs fresh verification. The inventory tool is optional. The source decision is required.

## Fit and test

- During planning lock one canonical set, reserve unseen views and record proposed changes. Construct only after the relevant reference gate. Check scale, handedness, rest pose, actual eye line, joint placement, body proportions and clearances before detailed work. Compare source and evaluated topology, winding, open boundaries, pole placement, normals and available local density. Inspect disconnected eyes, teeth and mouth interiors intentionally.
- Fit an integrated bald head through the clavicles. Retain the native feature studies. Compare the cropped framing by rendering the complete geometry again with the detail camera. Resolve adjacent anatomy and occlusion, especially far eyelid against bridge, mouth corners in profile, ear root, jaw angle, forehead and apparent neck length. Keep isolated visibility tests alongside these views.
- Use editable shape keys or bounded cages for broad proportions, then local anatomy and intentional style planes. Test expression keys and eye contact after fitting. Protect unaffected regions. Follow [geometry fitting](shape-fitting.md), [assembly and detail verification](construction.md) and [surface review](stages.md). Preserve deliberate lines. Compare identical neutral and styled overrides. Judge identity separately from anatomical plausibility.
- In the faceted style, [annotate hint lines](same-planes.md#hint-lines) on the approved smooth base before cutting planes, then draw its [panels](same-planes.md#drawn-panels). Store both with the base so every body on its layout inherits them.
- Follow the [movement check](construction.md#movement-after-an-edit). Check uncovered joins before hair or clothing. Only a complete grey pass permits texturing. Complete textured assembly review before any LOD.

## Compare without bias

Retain the strongest relevant earlier likeness as a control. Compare the current bald head through the shoulders and the minimally clothed body separately with the art and the control. Use front, both 54° views and profiles at matched scale and eye line. Check lid coverage, eye depth, cheek and jaw width, lips, chin, ear roots and the skull-to-neck transition. Review body proportions, joints and posture. Repair regressions before fitting gear and repeat on the textured export. Keep the original art authoritative if a control is flawed.

For each candidate keep the registered source, comparable first fit and latest revision separately. Use the same references, subject scale, cameras, lighting, presentation, poses, fitting goals and opportunity to correct. Record any unequal work or historical differences. Never compare a first attempt to a refined one as if effort were equal.

Give each candidate a separate [blind review](review.md#first-visual-verdict) against the canonical references. Log the independent findings before unblinding, checking maps or considering cost. Include a withheld profile or oblique. Distinguish silhouette, likeness, anatomical integrity, style, deformation, rig and equipment compatibility. Report missing evidence explicitly. Document demonstrated incompatibility and test other permitted sources before falling back to direct construction. A better candidate can still fail production.
