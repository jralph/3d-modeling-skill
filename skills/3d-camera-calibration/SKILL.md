---
name: 3d-camera-calibration
description: Verify scale, pose and lens assumptions across fixed views. Use when matching artwork to a camera rig, testing projection drift or preparing optional multiview conditioning.
---

# Camera calibration

Follow the [production contract](../../references/production.md) and [optional reference comparison](../../references/reference-comparison.md). Preserve the originals and the project's existing review decisions.

1. Label every camera measured, fitted or nominal. Check up axis, subject side, elevation, aspect, roll, pivot, principal point and scale. Preserve the native frame and record a reversible mapping for the square input.
2. Divide views into fitting and withheld views before fitting. Use view_fit.py for a bounded orthographic fit with independent landmarks when available. Test lens sensitivity separately. Report residuals on the crown, chin, both eyes and ears. Head height alone cannot resolve focal length.
3. Use the declared horizontal yaw convention. Verify left and right with an asymmetric landmark. The stock optional adapter handles a centred level orbit only. Never substitute its angles for unknown shots without disclosing the assumption.
4. If calibration is unreliable, keep 2D guidance. Check the same pose under a lens change before sculpting a dimensional correction. Return to reference review for changed target cameras.

Record the decision and any exclusions with the subject. If two revisions fail to improve the result, change approach. Keep optional local work outside required stage approvals.
