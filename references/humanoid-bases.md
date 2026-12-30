# Optional humanoid foundations

The character base is the individual in opaque modesty garments. A base mesh is a reusable anatomical starting point. The first is required for a full character project. The second is optional. Base selection adds no mandatory fields. Follow the [Blender fitting guide](blender-humanoid.md) and [eye checks](head-study.md#measured-eye-integrity) for facial work. Keep the [same four stages](production.md) and one ledger.

## Decide whether it helps

| Situation | Sensible route |
| --- | --- |
| Direct build requested, unusual anatomy, strong existing result or quick study | Continue direct construction. Preserve the best existing revision. |
| High likeness target, repeated anatomical failures or difficult joints | Suggest testing a suitable existing mesh against the direct build. State the actual issue and how to judge improvement. |
| Several characters sharing a skeleton, heads or clothing | Look for an approved project family first. Consider investing in a house mesh when reuse offsets the work. |
| No usable candidate | Continue directly or author a reusable neutral master if appropriate. Test the result on its merits. |

Respect named sources, opt-outs and restrictions. Look in the authorised project asset library, manifest and supplied files. Ask about a missing source when it changes the decision. Never interrupt a direct build to demand a template. For a requested specific comparison report an inaccessible arm separately. Do not pass off an alternative as the missing asset.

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

Verify a candidate's exact object and contents in the authoring tool. A missing source, digest mismatch or undeclared use excludes that candidate. Retain the other results. A changed source needs fresh verification. The direct path never calls this helper.

## Fit and test

- During planning lock one canonical set, reserve unseen views and record proposed changes. Construct only after the relevant reference gate. Check scale, handedness, rest pose, actual eye line, joint placement, body proportions and clearances before detailed work. Compare source and evaluated topology, winding, open boundaries, pole placement, normals and available local density. Inspect disconnected eyes, teeth and mouth interiors intentionally.
- Fit an integrated bald head through the clavicles. Retain the native feature studies. Compare the cropped framing by rendering the complete geometry again with the detail camera. Resolve adjacent anatomy and occlusion, especially far eyelid against bridge, mouth corners in profile, ear root, jaw angle, forehead and apparent neck length. Keep isolated visibility tests alongside these views.
- Use editable shape keys or bounded cages for broad proportions, then local anatomy and intentional style planes. Test expression keys and eye contact after fitting. Protect unaffected regions. Follow [geometry fitting](shape-fitting.md), [assembly and detail verification](construction.md) and [surface review](stages.md). Preserve deliberate lines. Compare identical neutral and styled overrides. Judge identity separately from anatomical plausibility.
- Follow the [movement check](construction.md#movement-after-an-edit). Check uncovered joins before hair or clothing. Only a complete grey pass permits texturing. Complete textured assembly review before any LOD.

## Compare without bias

Keep the current direct version as a control where available. For each candidate keep the registered source, comparable first fit and latest revision separately. Use the same references, subject scale, cameras, lighting, presentation, poses, fitting goals and opportunity to correct. Record any unequal work or historical differences. Never compare a first attempt to a refined one as if effort were equal.

Give each candidate a separate [blind review](review.md#first-visual-verdict) against the canonical references. Log the independent findings before unblinding, checking maps or considering cost. Include a withheld profile or oblique. Distinguish silhouette, likeness, anatomical integrity, style, deformation, rig and equipment compatibility. Report missing evidence explicitly. Prefer the direct build if no alternative demonstrates a useful gain. A better candidate can still fail production.
