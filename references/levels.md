# Scale the evidence to the asset

Choose a level for each subject while planning. The level sets how much evidence is needed. It never changes the order of work or the standard of the finished result.

| Level | Use it for | Evidence |
| --- | --- | --- |
| full | Main characters, every human head and base body, bosses, hero equipment | The complete protocol in [the ledger](stages.md) and [sheets](sheets.md) |
| standard | Everyday gear, creatures, non-human people, buildings | A 7 to 13 image sheet, three extra grey passes on the main angles and, for gear, four worn views per body |
| light | Scenery and clutter | A 4 or 5 image sheet and a wireframe |
| clip | Animation | [Key poses, grip and foot close-ups and a measured trace per body](animation.md) |

An ordinary human in a crowd reuses an approved full-level base with standard gear. It needs no new head or body sheet. Raise any asset that will be seen in close-up. The checker rejects a level below the minimum for its kind.

| Kind | Lowest level | Sheet |
| --- | --- | --- |
| character, base, boss | full | [Full sheets](sheets.md) |
| gear | standard | [Gear](#gear) |
| creature | standard | [Creatures](#creatures) |
| building | standard | [Buildings](buildings.md) |
| scenery | light | [Scenery](scenery.md) |
| clutter | light | [Clutter](clutter.md) |

## What every level keeps

1. **References first.** Freeze the target images before building. Record where each came from.
2. **One work sheet per asset.** Print it with `python3 scripts/levels.py PROJECT SUBJECT`, save it in the project and fill it in. Write down [which techniques the asset needs](techniques.md).
3. **The same four stages.** reference, grey, textured, lod. Each ends in pass or repair. Repair at the earliest faulty stage and repeat what depends on it. Omit lod if the asset has no distance versions.
4. **A fresh reviewer who sees only the images**, at every stage and retest. Follow [the first visual verdict](review.md#first-visual-verdict). Self-review stays provisional.
5. **One ledger.** Use `scripts/gate.py` exactly as for full subjects. Subjects of different levels can share a project.

## Plan it

Existing projects need no change. A subject set to "sheet" or to a list of views stays at full. For the other levels write the level name as the subject's value and describe it under assets or clips.

```json
{
  "style": "high-res-low-poly",
  "subjects": {"barrel":"light", "tunic":"standard", "sword-cut":"clip"},
  "components": {"barrel":["staves","hoops"], "tunic":["tunic"]},
  "assets": {
    "barrel": {"kind":"clutter", "reason":"Background prop", "distance":"4 m", "triangles":1500},
    "tunic": {"kind":"gear", "reason":"Everyday outfit", "distance":"3 m", "triangles":8000,
              "slot":"chest", "neighbours":["hands","waist","legs"]}
  },
  "slots": ["head","shoulders","chest","hands","waist","legs","feet","cape","weapon"],
  "fits": {"tunic":["male","female"]},
  "bodies": {
    "male": {"kind":"male", "file":"bodies/male.glb", "skeleton":"human-50"},
    "female": {"kind":"female", "file":"bodies/female.glb", "skeleton":"human-50"}
  },
  "clips": {
    "sword-cut": {"type":"attack", "bodies":["male","female"], "arms":["right"], "strike":"edge",
                  "hit_time":0.42, "loop":false, "planted":[{"foot":"left","from":0.2,"to":0.8}],
                  "holds":[{"hand":"right","from":0,"to":1.1}]}
  },
  "lod_views": {"barrel":["far","switch"], "tunic":["far","switch"], "sword-cut":["far"]},
  "plane_views": {"barrel":["far"], "tunic":["far"]}
}
```

See [how to plan a clip](animation.md#plan-the-clip). Give every asset a reason for its level, its closest play distance and a triangle budget. Add `extra_views` for anything the sheet misses, such as an underside players can see. In a project that also holds full characters keep `"character": true`. The full subjects still need every sheet.

## Stage records

Each subject row keeps the common fields in [the ledger](stages.md#after-each-review): revision, reviewer, comparison, retest, verdict, blockers and evidence. It also needs [visual_review](findings.md#evidence-format), blind and views. Images are PNG, JPEG or WebP and no two may be identical. A history entry is optional and is checked when supplied. The composition, reconstruction, target-map and heatmap studies belong to full subjects. Use them here only when they answer a real question.

**reference.** `views` maps names to the frozen images. Standard needs front, left54, left and back. Light needs at least one image under any name. Clips need [their own set](animation.md#reference). Add `work_sheet`, a file, and `sources`, a sentence for each image on its origin and permission.

**grey and textured.** `views` holds every image on the work sheet. Also supply:

- `components`, a finding for each named part, and `checks`, an answer to each check on the sheet.
- `mesh`, with revision and a triangulated `obj`. For the faceted style add labels, measurements and plane_finding as described in [same planes](same-planes.md#standard-and-light).
- `passes` at grey only, mapping each extra pass to its images.
- `native_engine` true and a `capture_log` at textured. Capture the finished asset in the game and [judge it there](techniques.md#judge-it-in-the-target-engine).
- `discrepancies`, empty once repaired.

**lod.** Supply every image planned in lod_views, compared with the textured master, and [plane_match](same-planes.md#check-the-game-model) for the views in plane_views. Test switches in motion both ways.

In `blind` use stage, revision, reviewer, report, verdict, blockers and the four true flags. For each view record finding, verdict, candidate_sha256 and, after the reference stage, reference_sha256 for the frozen image it was compared with. Attach only observations the critic actually made.

## Gear

The sheet has the empty piece from front, left54, left and back, its opening, one close detail and the play camera. Each fit adds front, side, back and a moving pose on the real body. A held item counts as worn when gripped.

Settle the shared body, skeleton and slot list **before** making gear. Then for each piece:

1. Build it on the shared body and carry it to both the male and female shape. Record any hand correction.
2. Wear it with a real piece in every slot listed as a neighbour. Look for overlap, gaps and doubled layers.
3. Hide the skin it covers. Look for holes at the cuffs, collar and hem.
4. Play the approved idle, walk and attack. Inspect the widest gap and the worst frame.

Record this in `fit_checks` for each body: revision, reviewer, verdict, blockers, report, actual_body, body_sha256, worn_with for each neighbour, clips, hidden_skin and widest_gap. A changed body file makes the fit stale. The checks are construction, attachment, neighbours, motion and both_bodies. See [measuring fit](wearable-fit.md).

Use the full 53 view equipment sheet for hero items, such as a main character's signature armour.

## Creatures

The sheet has six turnaround angles, top, a low angle, two head close-ups, an action pose and the play camera. List the subject under creatures. The checks are support, joints, silhouette, motion and attachments. Add `motion_check` with revision, verdict, report and separate rest, extreme and restored images. Follow [the creature workflow](creatures.md) for anatomy. A boss or a creature with a human face needs full evidence.
