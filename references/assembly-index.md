# Assembly index

Declare every major component in scope.json before modelling. Use `"moving":["hero"]` for moving assemblies and `"creatures":["beast"]` for creatures. Creature entries always require motion review. An isolated static part can use its regular captures. Include all other builds in the grey and textured [stage review](stages.md). An index supplements the normal full sheets, comparisons, contrast tests, equipment fit variants and independent verdicts.

Export a manifest in the project root for each subject and stage. Use project-relative paths. List each evaluated part exactly once, including instances actually drawn. Sum evaluated triangles from the same revision and compare against the assembled scene. Include the host, interface and attachment transform or a recoverable named frame in attachment. For continuous skin identify the adjoining surface and anatomical boundary. Render isolated front, side and back views, then the assembled equivalents. Preserve relative scale, record local zoom for details, and retain the host view of each joint or occluded interface. Use contrasting backgrounds. Textured evidence comes from the target engine. Reference drawings cannot stand in for captures.

Example of a moving assembly. In a static one omit motion. Use the same subject IDs as the stage ledger. Put the motion record in each moving subject, even if it is a single component. Every filename represents a separate capture, even if neutral and restored look identical.

```json
{
  "subject":"beast", "stage":"grey", "revision":"g07", "total_triangles":110000,
  "parts":{
    "trunk":{"attachment":"root, frame pelvis","triangles":80000,
             "views":{"front":"a1.png","side":"a2.png","back":"a3.png"}},
    "shell":{"attachment":"trunk, frame shell_socket","triangles":30000,
             "views":{"front":"b1.png","side":"b2.png","back":"b3.png"}}
  },
  "assembled":{"front":"full1.png","side":"full2.png","back":"full3.png"},
  "motion":{"revision":"g07","verdict":"PASS","report":"motion.md",
            "rest":"rest.png","extreme":"bend.png","restored":"return.png"}
}
```

Run `python3 scripts/assembly_index.py PROJECT g07.json g07.html`. In the subject row of grey.json set `"assembly_index":{"manifest":"g07.json","sheet":"g07.html"}`. Use new filenames and revision at textured review. The gate rebuilds the sheet in memory and seals the captures, sheet, manifest and motion report. Validation checks consistency. Reviewers must verify the scene, recorded counts, real isolation, attachment, [motion](creatures.md#motion-review) and visual match themselves. Keep rejected attempts in the project history.

The three motion thumbnails summarise the action. In the motion report also preserve the intermediate pose with least clearance or most distortion, the value, the neighbouring samples and the return check. Keep a separate exploded view on reversible parent-relative controls. Confirm that restoring it leaves the evaluated assembly unchanged.
