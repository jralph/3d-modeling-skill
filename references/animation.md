# Animation sheet

A clip is a subject in the ledger, like a model. Prove it on the real bodies, still by still and in motion. The aim is natural, flowing movement. Shoulder, elbow and wrist work together, the body carries the weight, and a weapon meets its target with the correct edge or face.

Measurements catch joint, contact and timing faults. They cannot tell you that a move feels right. The owner's judgement of the playing clip is final.

## Before you start

- The bodies, skeleton and weapon in use are approved at the stage you need. Record the exact files under `bodies`.
- Prove the grip in one still pose first. If the wrist or fingers look wrong standing still, no swing will fix them. Fit grips only to finished hands that pass [the closed fist test](#closed-fist). Work fitted to temporary hands is lost.
- Give the game's hit moment to the animator. Change the clip to meet it, never the reverse, unless the owner changes the design.

- Expect a library or captured clip to need correction. Raw clips can slide the feet and bend the wrist past its limit. Keep the body movement, and let the engine set the feet, aim, wrist limits and hit time. Then measure the corrected result.

### Closed fist

Do this on each body before planes, clothing or export. Close the hand around a plain cylinder as thick as a typical handle in the project.

- Finger bones have real adult proportions, scaled to the body. Check them against a published source. A short little finger cannot hold anything.
- Each joint sits inside the finger at its crease, with a mesh ring on both sides. Each segment follows mostly its own joint.
- The thumb has a base joint near the wrist and enough skin at the web to cross the palm.
- All four fingertips come back towards the palm, the thumb rests over the index or middle finger, and no skin crosses.
- Left and right match.

## Plan the clip

```json
"subjects": {"sword-cut":"clip"},
"clips": {
  "sword-cut": {
    "type":"attack", "bodies":["male","female"], "loop":false,
    "arms":["right"], "strike":"edge", "hit_time":0.42,
    "planted":[{"foot":"left","from":0.2,"to":0.8}],
    "holds":[{"hand":"right","from":0,"to":1.1}]
  }
}
```

Times are seconds from the start. `strike` is edge for a blade, face for a hammer or point for a thrust. List every arm that acts under `arms`. A two-handed weapon has two arms and two holds. For no planted foot explain `airborne`. For no acting arm explain `no_arms`. Human clips need a male and a female body with one skeleton. Explain `single_body` if only one can ever use the clip. A creature uses its own body.

| Type | Key poses |
| --- | --- |
| attack | ready, load, contact, follow, recover |
| locomotion | plant-left, passing-left, plant-right, passing-right |
| idle | rest, shift, return |
| action, such as a draw, parry or cast | ready, action, recover |

Add `extra_poses` for a second blow, a turn or a landing. Run `python3 scripts/levels.py PROJECT sword-cut` to print the sheet.

## Reference

Supply one still for each key pose, plus one called grip when a hand holds something. Take them from the reference clip where you can. Add `motion_source` with the clip `file`, its `origin`, its `licence` as read on the source page, and `uses`, which says what you are taking: timing, body weight, footwork or the whole movement. A clip with an unclear licence is reference only and cannot ship.

## Grey and textured

Grey proves the movement on the plain body with a plain weapon. Textured repeats it in the game engine on the dressed body, with the game's aim, foot placement and hit timing switched on.

For **each body** supply:

- Every key pose from the front and from the side, named like `female-load-front`.
- A wrist close-up for every key pose when a hand holds something, such as `female-load-wrist`. Show the back of the wrist, the thumb and the fingers closed around the grip.
- A foot close-up, at contact for an attack and at each plant for a walk or run.
- A trace, its report and a playback file.

An attack on two bodies is 32 images a stage. Script the cameras once and reuse them.

### Trace the movement

A trace is JSON with world-space points at 30 samples a second or more. Use metres and include travel.

| Point | Where |
| --- | --- |
| hips, neck | Pelvis and base of the neck |
| shoulder_right, elbow_right, wrist_right | Joint centres |
| hand_right | Middle knuckle |
| index_right, little_right | First and last knuckles of the fingers |
| palm_right, grip_right | Centre of the palm, and the matching spot on the handle |
| foot_left, foot_right | The part of the sole that should stay still |
| weapon_base, weapon_tip | Ends of the striking length |
| weapon_strike | A point beside weapon_base, towards the cutting edge or hammer face |
| target | What the blow should hit |

Use left names for the other arm. Only the points the plan needs are read. In Blender map each point to an object or bone, with an optional offset in its own axes:

```json
{"wrist_right":{"object":"Rig","bone":"hand.R"}, "foot_left":{"object":"Rig","bone":"foot.L","offset":[0,0.08,-0.05]}}
```

```sh
blender -b clip.blend --python-exit-code 1 -P scripts/blender_trace.py -- points.json male.json --clip sword-cut --body male --revision r1 --body-file PROJECT/bodies/male.glb --contact 0.42
python3 scripts/motion.py PROJECT sword-cut male.json male-report.json
```

At textured write the same fields from the engine after its own corrections: clip, body, revision, source "engine", body_sha256, units "m", space "world", up "Y" or "Z", times, events and points. The checker rejects a Blender trace at that stage. Animation can look right in Blender and fail once the game moves the feet and aims the weapon.

### Limits

These are **working values**. Test them against clips you like. To change one add `limits` and `limits_reason` to the clip plan.

| Check | Limit |
| --- | --- |
| Wrist bend towards the little finger | 35° |
| Wrist bend towards the thumb | 20° |
| Wrist bend forward or back | 58° |
| Planted foot movement | 10 mm |
| Palm movement on the grip | 5 mm |
| Edge, face or point away from the direction of travel at contact | 30° |
| Weapon to target at contact | 50 mm |
| Contact away from the game's hit time | One frame at 60 fps |
| Gap between the ends of a loop | 5 mm |
| Movement in each of the shoulder, elbow and wrist | At least 5° in an attack, 1° otherwise |

The report also requires shoulder with elbow, and elbow with wrist, to overlap in time. One may lead. They may not take turns.

### Watch it

Play each clip on each body at normal speed from the play camera, then slowly from the front and side. Record both under playback as `file`, `normal_speed` and `slow`. In `motion_review` give revision, reviewer, verdict, blockers, report and a note on each of these:

| Note | Ask |
| --- | --- |
| weight | Do the hips and feet drive the move? Does a heavy weapon look heavy? |
| flow | Is there a clear build, release and settle, with no frozen or snapping frames? |
| joints | Do shoulder, elbow and wrist move as one arm in the attack, recovery and idle? |
| grip | Are the fingers closed on the handle and the wrist believable in every pose? |
| feet | Do planted feet hold and steps match the distance travelled? |
| timing | Does the hit read on the frame the game counts it? |
| recovery | Does the body return through a natural path to the next move? |
| bodies | What differs between the male and female result, and does either clip through itself or its gear? |

A blind critic judges the key poses first, each against its own reference still. They judge wrist close-ups against the grip still. Then show the clip to the owner. Repair at the source and trace again after any change to the body, skeleton, weapon, timing or engine corrections.

## Records

Use the common row in [levels](levels.md#stage-records). Add `motion`, keyed by body, with trace, report and playback, and `motion_review`. At lod check the clip on each distance version of the body.
