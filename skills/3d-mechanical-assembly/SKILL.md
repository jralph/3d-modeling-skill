---
name: 3d-mechanical-assembly
description: Construct interacting mechanisms, nested equipment, pivots, stops and linked parts. Test motion and reversibility before detailing.
---

# Mechanical assembly

Keep the [production order](../../references/production.md) and a single project ledger. Apply the [construction decision](../../references/hybrid-construction.md) only within the current stage. Return the source, tested state, evidence, remaining risks and next correction to the coordinator.

Define stable component IDs and a hierarchy with local axes and physical units. Record degrees of freedom, limits, start states, dependencies and permissible contacts separately from the presentation rig.

1. Block out one complete functional chain. Place origins at the actual hinges and slide axes. Capture a transparent view with joint markers. Move the chain before adding fillets or decoration.
2. Exercise rest, intermediate points, extremes, linked combinations and the return to neutral. Sample more finely near contact. An unobstructed pair of endpoints cannot prove a clear sweep. Check both directions and order-dependent interlocks.
3. Track penetration, clearance, attachment slip, axis drift and unexpected scale. Preserve rigid dimensions. Model flexible parts using appropriate curves, deformations or constraints and check cross-section under load.
4. Preserve artist controls and keyframes. Put derived motion and the exploded display on reversible separate controls. Explode by parent frame. Restore exactly and compare object transforms, attachments and evaluated geometry.
5. Repeat with full geometry and in the target engine. Review isolated mechanisms, assembly and use in context. Separate simulated motion from authored motion, unloaded tests from loaded tests, and static fit from verified movement.
