# 3D Modelling and Design

An agent skill for taking a brief, drawing or existing model through construction, visual review and verified delivery. Use it with Blender, CAD or another modelling tool your agent can operate. It covers game assets, characters, product renders, assemblies, 3D printing and CNC work.

## Get started

Put this repository in the skills directory used by your agent, in a folder named `design-3d-models`. For example, for a project using `.agents/skills` run this from the project root.

```sh
git clone https://github.com/jralph/3d-modeling-skill.git .agents/skills/design-3d-models
```

You can also give an agent [SKILL.md](SKILL.md) directly with the accompanying `references` and `scripts` directories. The modelling tool runs in your own environment. The [review ledger](references/stages.md) tracks stage order and evidence.

### Example requests

> Use $design-3d-models to make a side table for our reading room scene. Match the existing furniture and keep it under 600 triangles. Deliver an editable model and a GLB.

> Design a printable charging cradle around the base in my drawing. Show me a rounded and an angular silhouette so I can choose. Handle the rest.

> Review this character at gameplay distance. Compare the silhouette with my concept and check the shoulders at full reach. Report the highest-impact fixes without editing the file.

## How the agent works

The agent starts with the existing project. If its style and purpose settle a decision, work continues automatically. When you want to participate, the agent offers a small number of meaningful alternatives. If a missing measurement would change the fit, it asks about that measurement and continues independent work.

The agent checks proportions before detailing. It compares consistent views, measures evaluated geometry and tests corrections against the intended use. Production follows **full reference library → eleven geometry passes → 1:1 textured master → LODs**. Each stage has a visual comparison and correction loop. A material mismatch in one defining view blocks progression, even when technical tests pass. The [target checks](references/targets.md) distinguish visual, real-time and fabrication requirements.

| Reviewer | Evidence | Typical finding |
| --- | --- | --- |
| Form | Matched reference and model views | An apparent width change comes from camera perspective |
| Construction | Sections, joint poses and measurements | A lid collides with the rim at half travel |
| Surface | Clay and finished renders | A highlight reveals a ripple in the underlying surface |
| Delivery | Geometry reports and re-import tests | An exported mesh exceeds its vertex budget after UV splits |

One modeller makes changes. Independent reviewers work from the same revision without seeing each other's conclusions. The modeller verifies each finding before acting on it and repeats the affected checks afterwards.

## Optional tools

- [Blender inspection](references/targets.md#blender-inspection) measures evaluated geometry, reports common topology issues and renders four clay views with reusable framing. It runs in a separate background process. Viewport statistics can differ from final exports.
- [Review runner](references/review.md) prepares native subagent prompts or invokes an authorised installation of Claude Code or Antigravity CLI. Python 3.9+ with the standard library is sufficient. Without independent reviewers the agent performs separate self-checks.
- External reviews require a configured CLI and the explicit `--send` flag. They may transmit the selected evidence to that provider and consume credits. Use an isolated, trusted runtime and only share material you are authorised to send. CLI settings and available models vary by installation.

Preview a review request locally from the skill root.

```sh
python3 scripts/review.py --role form --brief brief.txt --view front.png --view top.png
```

## Tests

```sh
python3 -B -m unittest discover -s tests -v
```

The offline tests exercise the CLI adapters with simulated provider responses. If Blender is on your path, the integration test measures a bevelled mesh and an open surface and produces four temporary renders. No provider account is needed for these tests.

## Before LODs

Review every component before dependent work and the whole assembly before texturing and again before reduction. Compare grey, red, blue and green views alongside MatCap, normals, ambient occlusion, wireframe, depth and component IDs. The [comparison tool](scripts/compare.py) uses Pillow, NumPy and SciPy to measure registered views and generate thermal maps. Brighter regions flag larger differences for inspection. See the [review ledger](references/stages.md) for inputs and evidence. Existing reviews need new evidence and fresh approval records.

Aim for 1:1 design fidelity. Document harmless variation and correct conspicuous errors even in small regions. Change method after two ineffective attempts. A fresh independent reviewer must judge the complete textured master against the originals before reduction. A low-poly aesthetic alone sets no triangle budget.

Check the entire silhouette in colour and greyscale for every view. Use matched dark and light backdrops if a single background loses edges. Preserve raw data passes and exclude backgrounds from deviation maps.

## Required surface review

Sculpt and inspect organic forms before deliberately introducing facets. Compare the smooth and intended surfaces under matched cameras. Use [surface.py](scripts/surface.py) for the mesh and every geometry view. Inspect straight lines, grids, repetition and curvature, starting with the normal pass. Review visible patterns against the reference and explain intentional edges. A missing map or unresolved finding blocks texturing and LODs.

The [surface protocol](references/stages.md#mandatory-surface-checks) covers setup, commands, the interactive map viewer and required evidence. Use Python 3.9+, NumPy, SciPy and Pillow. Recheck older geometry approvals before proceeding.
