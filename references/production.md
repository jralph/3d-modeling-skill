# Production contract

[Set the level of evidence per subject](levels.md) first. This contract, its order and its review loop apply to every level. References below to full sheets, target maps, reconstruction, heatmaps, posture and portrait studies apply to full subjects. Standard, light and clip subjects use their own sheets. Never lower a level to avoid a failed check.

For heads, bodies, characters and creatures, [set regional authority and review a full turn](rotation.md). A strong hero view cannot compensate for inconsistent anatomy elsewhere. Keep the original art throughout production.

For animals and monsters use [creature modelling](creatures.md). For living forms apply [regional fitting, sculpting and evidence checks](sculpt-and-measure.md). All multi-part or moving builds require a revision-bound [component index](assembly-index.md) at grey and textured review. Declare moving subjects and creatures at planning. Apply these checks alongside the existing stage evidence.

Apply the [reconstruction protocol](reconstruction.md) inside the four existing stages. Assess every reference subject after the 2D studies. Verify approved spatial targets against the grey master. Keep diagnostic proxies separate from requested final exports.

Apply [composition and revision review](composition.md) inside each stage. Read project history first. Preserve the intended composition, identity and construction. Allow explained local variations. Maintain separate decisions for the artwork and the estimated volume.

Use [finding classification and independent quality decisions](findings.md) at every stage. Record the blind verdict first. Preserve the difference between a verified design choice, an unsupported assumption and a defect.

## Mandatory production order

**Full reference library → full-resolution geometry and mandatory surface review → full-resolution textured model → LODs.** Complete one stage across the entire requested asset set before entering the next. Apply this to every agent, automated importer and background job. Disable automatic LOD generation and switching from first import. Keep existing downstream assets inactive. A quick preview, draft label, time pressure or technical success cannot authorise early work. An explicitly requested [material experiment](findings.md#controlled-material-experiment) stays on an isolated research copy outside production and cannot authorise any stage.

For a full build, follow [the review ledger](stages.md) and run `python3 scripts/gate.py PROJECT STAGE` **before** starting each stage. Use one ledger for all modules. Validate the stage with `--pass-review` after visual review. For a scoped request, stop at the requested depth. Review-only work may inspect existing assets without rebuilding them. Reuse an existing stage only after verifying its evidence against the current brief and revision. Omit genuinely irrelevant deliverables such as LODs for a printed part. Never skip a required predecessor.

The 3d-modeling module owns sequencing. Specialists operate inside the current stage. Never re-enter the coordinator recursively or start a second ledger. In this repository the tool root is the directory containing scripts and references. In an installed bundle it is the installed skill directory. Resolve a module by name in the suite, or read its bundled references/modules/NAME.md if no matching entry point is installed. For a partial task do only the requested work. Report missing evidence without treating a provisional analysis as approval.

For non-humanoid creatures and their removable gear follow [creature hosts](creatures.md#armour-and-hosts). For humanoid characters and hero equipment mark character true in scope.json and use sheet for every full subject. Everyday gear can use [standard](levels.md#gear). Never replace required sheets with a single concept. A request to skip generation authorises reuse of approved inputs. Missing views still prevent a complete production pass. For high-resolution low-poly work set style to high-res-low-poly before recording the reference stage. A production LOD or budget experiment cannot be relabelled as styling.

For humanoids [review posture](posture.md) during reference assessment and again at grey blockout. Seal the accepted placement before refining the face, then recheck it against the grey master. This is a dependency within grey.

## Reference fidelity

Run [spatial reference review](reconciliation.md) on sheet and rotation subjects. Separate camera framing from identity. Reconcile views before fitting a head. Compare major left and right forms while preserving supported asymmetry.

Every subject requires 3d-form-analysis before geometry, including reused references. Preserve supported straight lines, flat planes, curves and sharp changes. Remove unsupported features only when adjacent views corroborate a geometric error. Reject lost definition as well as invented detail. Never introduce curvature, irregularity, asymmetry or surface noise to reduce a diagnostic response. Smooth shading and surface shape are independent. Prepare and inspect [fixed targets](specialists.md#reference-targets) as each view arrives. Use them for blockout and every correction. The editable foundation and smooth override diagnose structure. Judge visual fidelity on the intended styled grey master.

For a new or rebuilt humanoid use [suitable authorised neutral sources](humanoid-bases.md) wherever possible. Decide for the head and body independently. Record the [source or exception and strongest prior comparison](stages.md#record-humanoid-anatomy). A fresh fit excludes earlier character edits. Perform anatomical changes in grey. A regression against the art fails the relevant base, even when export and UV checks pass. Resolve it before dependent fits and textures.

## Construction choice

Use [hybrid construction](hybrid-construction.md) per part during planning and review. Keep the distinction between authoring controls, the high-resolution model and runtime meshes. Re-run the affected contact, motion and visual tests after any change to a modifier or representation.

## Routing

1. Determine relevant subjects and art direction. For humanoids use character-modeling. Route other body plans to creature-modeling. For gear use equipment-modeling. For faceted work also read high-res-low-poly. Keep these constraints active throughout.
2. Run 3d-reference-generation, 3d-geometry, 3d-texturing and 3d-optimization in order for applicable production work. Load 3d-visual-review at every stage. Use its [evidence protocol](stages.md) before an approval. Follow [specialist routing](specialists.md) within each stage. Plan styling from the reference, build the primary and secondary planes during construction, then control shading and review styled grey. Review the whole assembly after all parts pass at both grey and textured stages.
3. The subject, style and stage specialists return the revision, changed inputs, evidence, verdict, defects, next correction and affected dependencies. Only the coordinator advances the shared state. If a specialist is used alone, apply the same ledger and stop at its requested boundary.

### Review loop at every stage

Request a [fresh blind critic](review.md#first-visual-verdict) whenever possible at every review, including individual parts, trials and retries. Record their images-only judgement first. Then reveal the diagnostics and previous attempts to the technical reviewer. Preserve provisional findings if independent review is unavailable. The next steps describe the coordinator’s tasks.

1. Freeze the brief, approved sources, target views, landmarks, style cues, permitted departures and intended viewing distances. Preserve user-approved references unchanged. Repair the model when it diverges. Never weaken the target, replace an approved image with a render, or adjust perspective to hide a mismatch.
2. Open every required image at useful resolution. Pair it with the corresponding original reference and the last accepted stage, where available. Align pose, scale, projection and lighting. Use overlays for silhouettes and landmarks, side-by-side crops for form and finish, and a normal viewing-distance check. Resolve camera differences first. For grey, judge shape independently of colour.
3. Use independent visual and technical reviews for substantial work at **each** stage. Give reviewers the original anchors, current evidence and intended use. Require a verdict with specific observations by subject, view and feature. When unavailable, perform separate visual and technical self-reviews and disclose this. Reproduce disagreements against the source before deciding.
4. **REJECT** if the result reads as a different design, loses a defining feature, materially changes proportions, construction, likeness or style, or fails a required technical check. One failed critical view fails the stage. Never average it away. **BLOCKED** if evidence is missing, unreadable or unresolved. Counts, file checks and a recognisable silhouette alone cannot establish a pass.
5. Record expected versus observed, evidence, severity, cause and intended fix. Correct at source. Recapture identical views, inspect neighbouring views for regressions and repeat the full affected review. After two consecutive attempts without meaningful improvement on the same defect, stop tuning that method. Log the failed hypothesis, switch construction or measurement technique and retest against the same baseline. For example, replace a parametric face with a sculpt followed by deliberate planar simplification. No attempt limit turns a failure into a pass. Continue autonomously while a fix is possible. If blocked, report the failed stage and preserve the last passing revision.
6. **PASS** only with complete evidence, a 1:1 visual match for the features under review and no unresolved blockers. Record imaging differences separately. Never waive visible design drift as stylisation. Any upstream change reopens that stage and invalidates dependent passes. Stop later work, repair and repeat reviews in order. Never silently carry forward stale sheets or LODs.

## 1:1 recreation before reduction

Use the approved original as the target. Check derived studies against it before relying on them. For original designs, freeze the approved design sheet first. Match the visible design at full resolution. Pixel equality across lighting or media is unnecessary. Document unseen details as inferred. Unresolved conflicting references or missing evidence needed to judge a feature mean BLOCKED. Document supported resolutions against canonical views and preserve the original art. Never silently narrow the scope or edit the checker to obtain a pass.

At grey, register the neutral view against the reference with a single camera, scale and position adjustment. Inspect overlays and paired crops without local warping. For each required view record the reference ID, observed contours, landmark positions, spacing and construction. At textured repeat against the original at native size including colour, surface finish and style. Aim for 1:1 design fidelity. Allow small, explained variations that preserve identity, proportions, construction and style. Reject large errors and subtle but conspicuous ones, even if hidden at gameplay distance. Preserve the comparisons. A failed form check returns the whole affected revision to grey. Only the accepted 1:1 textured master with a fresh final reconstruction review unlocks LODs.

Apply the [geometry fitting and head evidence rules](shape-fitting.md) at grey review. Keep composition locked through fitting. Separate skull, hair and assembly findings. Reject regressions even when average landmark error falls.

For facial work apply the [head study protocol](head-study.md) at both reference and grey review. Lock reference evidence before modelling. Require a bare head verdict before fitting hair.

Apply the [portrait protocol](portrait.md) to facial subjects from reference capture through grey review.

## Construction within each stage

Apply [construction and evidence](construction.md) to reference generation, hierarchical construction, Blender editing, detail inspection and assembly. For full characters split the head and body from a common master neck. Do not advance a stage from an isolated trial. Reject incomplete native studies and uncovered seam failures. Check revision-specific evidence through reimport and every permitted LOD pairing.
