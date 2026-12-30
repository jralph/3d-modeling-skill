---
name: design-3d-models
description: Design, build, refine or critique 3D models from a brief, reference images, drawings or existing geometry. Use for Blender, CAD, procedural meshes, game assets, characters, props, environments, product renders, mechanical assemblies, 3D printing and CNC design. Includes adaptive design questions, staged modelling, matched multi-view comparison, independent subagent or optional Claude Code and Antigravity CLI reviews, and validation of geometry and exports.
---

# 3D modelling and design

Own the modelling, inspection, correction and verification. Preserve the requested scope, including review-only, concept and blockout requests. Keep routine checks internal.

## Character and equipment work

For character bases, turnarounds, fitted gear or equipped characters, load [model-characters](https://github.com/jralph/character-modeling-skill) by installed name or sibling folder when available. Let it direct the base-first sequence, separate ImageGen references, fit variants and matched in-engine sheets of the full-resolution grey mesh followed by the textured asset. Review the raw geometry with textures and LOD switching disabled before material work. Apply the modelling and review stages below within that sequence. If it is already active, continue the current stage without calling it again. Preserve narrower requests and continue with this workflow if the companion is unavailable.

## Decide when to involve the user

Read the current request, prior answers, drawings, existing model and project conventions first. **When the project already establishes the style, intent and constraints well enough, proceed without questions.** Infer missing choices from the closest relevant assets, style guide, companion parts, use case and target platform. For example, continue the edge radii, colour palette and proportions of a matching furniture set without asking the user to pick them again. Follow the user's latest direction over inferred conventions. A consistent style cannot establish an unknown mating dimension.

Infer involvement per decision. Someone may want to choose a silhouette while delegating construction, materials and export. Reassess when feedback changes direction. Avoid a compulsory intake questionnaire or repeated requests to continue.

- **Delegated work.** “You decide”, a clear production brief or a narrowly defined fix usually means proceed through completion. Make coherent, reversible choices. State only consequential assumptions. A request for progress updates alone does not imply waiting.
- **Exploration.** “Help me choose”, uncertainty about a design direction, requests for alternatives or specific feedback on variants signal collaboration in that area. Offer two or three meaningfully different options, ideally comparable silhouettes, sections or small renders. Explain the trade-off, recommend one and invite the user's choice while it is cheap to change. Honour any explicit instruction to wait.
- **Mixed or unclear signals.** Default to autonomous execution for low-cost choices. If the next decision would change the object's purpose, style, fit, cost or downstream use substantially, ask a concrete design question. Include “choose for me” when it is a matter of taste. Use the answer to guide similar decisions. Do not make the user manage the modelling process.

Ask at the point where an answer changes the work. Check whether the evidence already answers it, whether two plausible answers lead to materially different results and whether one can safely be reversed. Use the smallest useful question, in everyday language and the project's units. Group related unknowns into at most a few questions. Explain the consequence and offer a recommended default where justified. Keep reviewer disagreements internal unless they reveal a real preference or missing requirement.

- **Taste.** “The tall back makes the chair look formal. I’d use the lower curve for a relaxed reading chair. Which direction do you prefer, or shall I choose?” Show the alternatives if that helps. If the choice is optional and the user has delegated it, proceed.
- **Required fact.** “Is 42 mm the measured shaft diameter or the finished bore? That changes where the clearance goes.” If the value is missing, parameterise the interface and continue unrelated work. Never treat silence as confirmation of a physical fit, or present an assumed dimension as measured.
- **Conflicting constraints.** Show the actual conflict and ask which requirement may move only when its priority is unresolved. For example, a 50 mm outside width and two 3 mm walls leave 44 mm inside. Ask whether to widen the part or reduce the requested 46 mm cavity.

Keep independent work moving while awaiting a necessary answer. For optional input allow a reasonable opportunity to respond, then use the stated reversible default unless the user asked to decide. Store answers with the working brief and update affected measurements, views and tests. Avoid asking again unless new evidence changes the trade-off.

## 1. Define what success looks like

- Read the brief and inspect the actual references or source model. Record the use, viewing distance or physical process, output formats, required style, measurable limits and explicit exclusions. Distinguish binding requirements from targets and estimates. Preserve existing work in an editable revision.
- Choose a suitable tool and representation. Prefer editable solids and constraints for fitted parts, meshes for sculpted or real-time assets, and reusable instances for repeated features. Follow any tool or sourcing restrictions in the brief.
- Establish units, axes, origin, datums, real or relative scale and acceptable tolerances. Rank explicit dimensions and functional interfaces above apparent photographic proportions. Flag mutually incompatible hard requirements. State consequential assumptions and proceed on reversible decisions.
- Read the relevant sections of [target checks](references/targets.md) to choose tests before building. Use [independent review](references/review.md) for reviewer assignments, prompts, external tools and resolving disagreements.

## 2. Understand or invent the form

Study every view. Map the silhouette, major volumes, cross-sections, negative spaces, contact points, materials and repeated shapes. Identify at least a few comparable landmarks such as the widest point, shoulder height or hinge axis. Separate perspective, occlusion and intentional departures from true differences.

With no references, derive a short design brief from purpose and style. Choose a recognisable silhouette, a consistent family of curves or angles, a functional layout and a hierarchy of detail. For genuinely open design problems, compare a few inexpensive silhouettes against the same criteria and develop the strongest. Keep invented dimensions and hidden surfaces identifiable as assumptions.

## 3. Build in inspectable stages

1. **Blockout.** Set scale using a known object, mating part or anatomical guide where relevant. Place the primary masses. Establish consistent cameras and framing. Check the envelope, proportions, silhouette, fit and negative space before investing in detail. Exclude guides and scenery from measurements and deliverables.
2. **Primary forms.** Resolve curvature, transitions, cross-sections, weight, proportion and support. Shape the geometry deliberately. Keep simple primitives where the finished design genuinely calls for them.
3. **Components.** Establish believable construction or anatomy. Define thickness, attachment, clearance, seams, articulation, pivots and deformation where needed. Test movement through its range. Use symmetry with deliberate exceptions.
4. **Detail.** Spend geometry where it changes the outline, contact, function, shadow or close-up appearance. Use surface detail at the intended viewing distance. Keep physical features that affect manufacture in real geometry. Check edge treatment, shading and continuity under neutral light.
5. **Complete grey modelling and review.** For assets requiring LODs or textures, keep the full-resolution source mesh in uniform matte grey throughout construction. Disable automatic LOD generation and switching from the first import. Keep existing LODs and textures separate and inactive. Inspect the finished geometry under neutral lighting using the review loop in section 4. Complete any required grey sheets, correct defects, retest and record the passing source revision.
6. **Begin LOD and texture work only after the grey review passes.** Never start either before or during grey modelling, even in parallel or as a preview. This includes manual or automatic LOD creation, reduction and tuning, texture generation, painting, baking, procedural surfacing and texture application. Derive required LODs from the saved source and check transitions. If source geometry changes, pause both workflows, repeat grey review and rebuild or revalidate affected outputs.
7. **Materials and presentation.** Match the requested visual style. Set physically plausible surface response for realism, and deliberate simplification for stylisation. Scale texture, wear and variation to the object and its use. Light to reveal form. Compare neutral and finished views before making presentation renders.

Use small, rerunnable changes and save recoverable revisions. On edits, enter at the earliest affected stage and check for side effects elsewhere.

## 4. Inspect, challenge and refine

Run this loop at each meaningful stage. For detailed builds make at least three real passes across the project, typically form, construction and final finish or delivery. Adapt the depth for quick drafts or narrow edits.

1. Measure bounds and relevant counts or solid properties on evaluated geometry. Capture matched front, side, three-quarter and any revealing top, rear, underside, section, wireframe or posed views. Use [the Blender helper](references/targets.md#blender-inspection) when useful. Keep a consistent field of view and scale. Use orthographic views for proportion and match perspective for photographic comparisons.
2. Open and inspect the actual outputs. Rank up to five meaningful discrepancies per view. Include their location and consequence. Never fill a quota with invented faults. Code execution alone cannot establish visual quality.
3. For substantial builds, dispatch independent reviewers with complementary roles following [the review protocol](references/review.md). Keep one modeller in charge of edits. Use different models when available and authorised. Reviewers stay within their assigned scope, return findings and stop.
4. Reproduce findings. Fix the highest-impact cause first. Render or measure again using identical settings and check adjacent views for regressions. Keep a short internal record of the revision, evidence, correction and retest. Never count rerunning an unchanged command as a new critique.
5. Continue while a material defect has a viable correction. If progress stalls, switch technique, diagnose the constraint or identify the missing evidence. Preserve the best result and describe any genuine limitation.

## 5. Verify the handoff

Check the exact delivered revision against the brief and target tests. Reopen or re-import requested exports in a clean context where possible. Check dimensions, orientation, components and relevant materials, motion, fit or budgets again. Distinguish editor counts from exported counts. Keep camera rigs, guides and review data out of asset exports unless required.

Deliver the requested editable source, exports and useful views. Summarise verified dimensions or budgets, material assumptions, consequential changes and unresolved checks. State which review routes actually ran when relevant. Call out unfinished forms, failed hard constraints, missing files and unverified claims explicitly. Label a draft or partial result accurately.
