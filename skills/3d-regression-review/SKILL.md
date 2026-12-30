---
name: 3d-regression-review
description: Protect accepted regions across revisions. Use for local approvals, linked parts, repeated modelling edits and regression testing.
---

# Regional regression review

Follow the [production contract](../../references/production.md) and [composition and revision protocol](../../references/composition.md). Stay within the active stage. A scoped experiment provides evidence only.

1. Map named components and subregions, their neighbours and interactions. Assign accepted, provisional, rejected or blocked status. Capture the current approved baseline and the last rejected attempt separately. Never promote a trial by default.
2. Freeze matched cameras, raw masks, lighting and crops. Identify the intended edit, protected regions and retest criteria. Include dependent areas such as lids, cheek, temple, hair and jaw. Use compare on raw pairs before any proposed camera shift.
3. Inspect changes outside intended regions. Check vertex deltas, silhouette, shading, expression, seams, fit and assembled contacts from adjacent views. Distinguish render sampling noise from real feature drift. A changed-pixel flag requests inspection. It does not establish a defect.
4. Reopen affected neighbours and verify the whole assembly after repairs. Reject even an isolated improvement if it damages a protected feature. Restore the last defensible revision and log why.
5. Complete the regional record at grey, textured and LOD review. Carry forward accepted areas only with fresh evidence. Missing or stale reviews block progression.

Return the observations, limitations, decision and evidence paths to the shared ledger.

For local grey corrections use 3d-constrained-optimisation and the [fitting and head review protocol](../../references/shape-fitting.md). Route hair to 3d-hair-modeling. Compare bare, isolated hair and fitted captures before attributing a facial mismatch. Preserve deliberately bald designs.
