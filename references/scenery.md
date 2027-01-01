# Scenery sheet

Use this at the light level for paths, terrain pieces, cliffs, rocks, trees and plants. Follow [the shared records](levels.md#stage-records). Raise a landmark to standard.

**Images.** left54, back, a close view of where it meets the ground, repeat, which shows many copies or tiles together, and the play camera with a character standing in it.

**Checks to answer**

| Check | Look for |
| --- | --- |
| scale | Believable beside a person, a door and neighbouring scenery |
| ground | Soil, grass and stone blend. No hard edge, floating root or buried base |
| repeats | No obvious tile, row or copied rotation from the play camera |
| collision | Players can tell what blocks them, and the path stays clear |
| readability | Characters stand out against it in the usual light |

**Planes.** Use broad, quiet breaks on cliffs and rocks, with fine texture between them. Leaves and grass can be simple shapes. Judge the whole patch of world, not one rock.

**Materials.** [Choose the techniques](techniques.md). Ground, rock and bark usually need normal and roughness maps with mipmaps. Drift their colour slowly over many metres to hide repeats. Copies should share instances, and swaying plants can use vertex animation.

**Order.** Review one patch at the play camera before making variations. Then make the fewest variations that hide the repeat. Check wind, distant versions and frame rate with the real number of copies.

**Ground against objects. Provisional** until pictures of it are approved. Where sand, snow, soil or leaves bank up against a wall or rock, raise and shape the ground itself. Never add the drift as a separate piece, which shows a seam and looks placed. Let the ground's own material run up to the object with a soft, uneven edge.
