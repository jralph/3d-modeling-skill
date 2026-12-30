# What a visual difference means

Start with the [blind review](review.md#first-visual-verdict). Preserve the unprompted verdict, including rejections. Diagnose the observations afterwards. Record every supported finding once with a stable ID. Split mixed causes, such as a narrow opening and a missing iris, into separate findings. An uncertain cause stays BLOCKED until discriminating evidence is available. Never choose a more convenient category to reverse a rejection.

## Three independent decisions

| Decision | Question |
| --- | --- |
| Design fidelity | Do the silhouette, identity, landmarks, proportions and construction match the best-supported interpretation of the approved design across views? |
| Geometric quality | Do the volumes, planes, normals, contacts and deformation hold up to close inspection and changes of view or light? At reference, is the design spatially coherent enough to build? |
| Artistic quality | Do the shape language, hierarchy, expression and finish work at the intended scale? Would a reviewer prefer the result to the artwork, and why? Preference is informative and is never a substitute for either other decision. |

Give each axis a reason. Evaluate only what the stage can show. At grey inspect the intended style, including the distribution of facets. If a finish question is deferred, record the observed artistic merits of the clay and mark the complete artistic judgement PENDING. At textured test the unreduced assembly against the artwork in the destination engine. At LOD compare against that master at the planned distances and transitions.

A 1:1 decision concerns supported design features observable at that stage. It allows documented local variation. An attractive change that alters an identity landmark, mechanism or approved style fails fidelity. A coherent model can improve on inconsistent artwork without matching every contradictory pixel. Keep evidence of the conflict and of the choice.

## Diagnose each observation

| Kind | Evidence and action | Status required for approval |
| --- | --- | --- |
| geometry | Check a calibrated alternate view, silhouette, depth, smooth geometry or section. Repair a real contour, volume, joint or feature error at grey and repeat affected and adjacent views. | fixed |
| shading | Compare geometric and shading normals, smooth and styled surfaces, and grazing or reversed light. Repair incorrect plane boundaries, normals and persistent lighting artefacts. Reopen grey for mesh or normal changes. | fixed |
| texture-dependent | Establish that the shape and surface pass without colour. Record a question that colour, roughness, finish or another material property can actually settle. Test under neutral and intended light. | deferred at grey only, verified elsewhere |
| reference-inconsistency | Record conflicting cues, check camera and pose, name the locked canonical view for that feature and explain the resolution. Compare against unaffected angles. If identity or construction remains ambiguous, reopen reference review. | reconciled |
| artistic-improvement | Demonstrate a specific gain and trade-off on matched evidence. Preserve identity and construction and check neighbouring views. Obtain independent visual agreement. A stylistic rewrite requires a new design decision. | accepted |

Only unresolved geometry and shading defects require a grey repair among these five classes. Missing evidence, unresolved reference conflicts, failed blind reviews, unsupported improvements and technical defects still prevent progression. Keep genuine colour questions visible through the textured gate. Do not sculpt a painted outline into the mesh or paint over a failed eyelid. If the finished comparison exposes a structural error, reopen grey, invalidate dependent evidence and repeat in order.

For example, an eye opening that stays short in a calibrated smooth profile is a geometry question. A missing catchlight on grey can wait for materials. A dark cheek patch that follows a shading-normal jump on a continuous surface needs a normals test. If the illustrated profile is slightly turned, settle that projection before editing the socket. Apply the same reasoning to the gap between armour plates, the overlap of a creature's shell or the seam of a manufactured part.

## Evidence format

Every subject in each of the four [review records](stages.md) needs a visual_review object. Keep the immutable attempt record even when a review fails. Use the actual revision, stage and planned view IDs, including pose IDs where applicable. A clean review has an explicit empty findings list. Here is a grey example with one outstanding appearance test.

```json
{
  "visual_review": {
    "stage": "grey",
    "revision": "head-17",
    "design_fidelity": "PASS",
    "geometric_quality": "PASS",
    "artistic_quality": "PENDING",
    "reasons": {
      "design_fidelity": "Eye spacing, lid overlap and canthi agree in front and both profiles.",
      "geometric_quality": "The lid wraps the globe continuously under reversed lighting.",
      "artistic_quality": "The expression holds in clay. Gaze contrast awaits iris pigment."
    },
    "findings": [{
      "id": "eye-contrast",
      "kind": "texture-dependent",
      "views": ["front", "left54"],
      "observation": "Iris contrast is absent in the neutral pass.",
      "reason": "The opening and sphere agree in smooth and depth views.",
      "report": "head/grey/eyes.md",
      "status": "deferred",
      "form_evidence": "head/grey/lid-depth.png",
      "test": "Check pupil separation from the upper lid in neutral and game light."
    }]
  }
}
```

Use the common fields id, kind, views, observation, reason, report and status in every finding. The report must locate the comparison and outcome of the retest, including corrections for fixed issues. Supply real, nonempty project-relative files. The gate fingerprints the files together with the subject record and normal stage evidence. Use these additional fields when applicable.

- For texture-dependent findings give a test. At grey supply a separate form_evidence file showing why the shape is sound. At textured carry each ID, kind, original test and every affected view, record the observed result and supply a new report from that revision. Neither grey file can serve as the textured retest. The status must be verified and all three decisions must pass. For a new texture question first raised outside grey include the test and result at that stage.
- For reference-inconsistency give conflict and authority. Identify the contradictory sources in conflict and use a canonical view ID from the approved composition configuration as authority. Correct a faulty configuration at reference.
- For artistic-improvement provide benefit, tradeoff and identity_preserved set to true. Include before and after evidence and the independent judgement in the report.

Keep the [stage checks](stages.md) intact. An unresolved defect goes into discrepancies and blockers. A justified appearance test stays in findings, never in an untracked note. Review the list before starting texture work. A PENDING artistic judgement is required exactly when grey has such deferrals. Otherwise all three axes must pass for the current stage. The checker tests records and evidence continuity. It cannot certify a subjective judgement.

## Controlled material experiment

Only run an out-of-order comparison if the user explicitly requests a separate experiment. It is a research copy outside the production ledger. Keep the original verdict, geometry, references and stage seals untouched. Do not run a production job, write a pass, generate LODs or promote trial assets. Record TRIAL in the working history. If a trial suggests a better look, implement and recheck it on the eventual approved geometry at the proper stage.

1. Freeze the original file and compare the reopened duplicate's evaluated positions, topology, normals, transforms, cameras and projection with it.
2. Render the original neutral state, pigment under the same neutral light and intended material response from identical cameras. Include a separate unlit base-colour pass where possible. Pigment under clay lighting still contains normal and occlusion cues. Look for painted-in shadows in the unlit pass. Disclose any exposure changes. Switch back to neutral to prove the comparison can be reproduced.
3. Request a blind comparison against the original references first. Separately compare anonymised variants. Record which differences survive the material change, what improves and where the artwork remains stronger.
4. Report the experiment and the production verdict separately. A better colour score measures colour agreement under those captures. It cannot establish that the shape improved.
