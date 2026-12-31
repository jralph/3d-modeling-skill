# Building sheet

Use this at the standard level for houses, bridges, walls, towers and modular kits. Follow [the shared records](levels.md#stage-records).

**Images.** Six turnaround angles, top, approach from a player's eye height, entrance, one join between modules, a view beside a person for scale, and the play camera. Set `interior` to true if players can go in, which adds an interior view.

**Checks to answer**

| Check | Look for |
| --- | --- |
| scale | Doors, steps, rails and windows suit a person of the project's height |
| entrance | The tallest and widest player passes through with a weapon. The door swing is clear |
| collision | Walkable floors, steps and walls match what is seen. No invisible ledges |
| joins | Modules meet without gaps, overlaps or shading breaks, on the project's grid |
| roof | The play camera sees mostly roof. Its shape, tiles and ridge hold up there |
| repeats | Repeated windows, beams and tiles vary enough at street scale |
| ground | The base meets sloped and flat ground without floating |

**Walk it and seal it.** Pictures miss faults that a simple script finds.

- Settle the inside in plain grey before texturing, because stairs and rooms can change the size of the building. Move a body-sized shape along every route, through each door and up the stairs, and fail the building if it is blocked. Record this under entrance and collision.
- Look for gaps that let light through. Shut the doors, treat glass as solid and shoot many rays from the lights and from standing height in every room. A ray fails if it leaves the building, passes between floors away from the stairs, or meets the hidden back of a face. Record this under joins. Shadow maps can hide thin gaps that ray traced light will show.
- Light rooms from something a person could see burning. Never place a light without its source. See [things that glow](techniques.md#things-that-glow).

**Materials.** [Choose the techniques](techniques.md) and check that the exported file carries the maps. A building with colour alone looks flat.

**Planes.** Buildings follow the faceted style on a larger, quieter scale. Give a beam, stone or roof tile one or two planes, with slightly uneven edges. Read the wall as one mass first. If the facets are the first thing a reviewer mentions, they are too strong.

**Order.** Block out the masses with a person beside them. Approve one module and one join before building the kit. Place lights, doors and collision as named, stable parts so the world editor can move the building without losing them. Check the finished building at the time of day players will see it.
