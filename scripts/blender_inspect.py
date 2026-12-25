"""Measure evaluated geometry and optionally render four aligned clay views in Blender."""
import argparse
import json
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector


def measure(mesh, matrix):
    coords = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
    mesh.vertices.foreach_get("co", coords)
    world = np.asarray(matrix, dtype=float)
    xyz = coords.reshape(-1, 3) @ world[:3, :3].T + world[:3, 3]
    if not np.isfinite(xyz).all():
        raise ValueError("Non-finite coordinates")
    mesh.calc_loop_triangles()
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        counts = {
            "vertices": len(mesh.vertices),
            "triangles": len(mesh.loop_triangles),
            "boundary_edges": sum(edge.is_boundary for edge in bm.edges),
            "non_manifold_edges_incl_boundary": sum(not edge.is_manifold for edge in bm.edges),
            "inconsistent_winding_edges": sum(edge.is_manifold and not edge.is_contiguous
                                              for edge in bm.edges),
            "loose_vertices": sum(vert.is_wire and not vert.link_edges for vert in bm.verts),
            "zero_area_faces_local": sum(face.calc_area() == 0 for face in bm.faces),
        }
    finally:
        bm.free()
    return counts, xyz.min(axis=0), xyz.max(axis=0)


def snapshot(collection):
    scene = bpy.context.scene
    graph = bpy.context.evaluated_depsgraph_get()
    members = set(collection.all_objects)
    objects, copies, skipped = [], [], set()
    for item in graph.object_instances:
        obj = item.object
        owner = item.parent if item.is_instance else obj
        if owner is None or owner.original not in members or not item.show_self:
            continue
        if obj.type not in {"MESH", "CURVE", "SURFACE", "FONT", "META"}:
            skipped.add(obj.name)
            continue
        matrix = item.matrix_world.copy()
        mesh = bpy.data.meshes.new_from_object(obj, depsgraph=graph)
        if mesh is None or not len(mesh.vertices):
            skipped.add(obj.name)
            continue
        counts, lo, hi = measure(mesh, matrix)
        objects.append(dict(name=obj.name, instance=item.is_instance,
                            minimum=lo.tolist(), maximum=hi.tolist(),
                            dimensions=(hi - lo).tolist(), **counts))
        copies.append((mesh, matrix))
    if not objects:
        raise ValueError("No visible geometry in the chosen collection and active view layer")
    low = np.min([part["minimum"] for part in objects], axis=0)
    high = np.max([part["maximum"] for part in objects], axis=0)
    totals = {key: sum(part[key] for part in objects) for key in counts}
    report = {
        "collection": collection.name, "frame": scene.frame_current,
        "evaluation": graph.mode, "view_layer": bpy.context.view_layer.name,
        "units": "Blender units", "unit_system": scene.unit_settings.system,
        "metres_per_unit": (scene.unit_settings.scale_length
                            if scene.unit_settings.system != 'NONE' else None),
        "minimum": low.tolist(), "maximum": high.tolist(),
        "dimensions": (high - low).tolist(), "totals_including_instances": totals,
        "objects": objects, "skipped_non_geometry_or_empty": sorted(skipped),
        "framing": {"centre": ((high + low) / 2).tolist(),
                    "span": float(np.linalg.norm(high - low)) * 1.12},
    }
    return report, copies


def render(copies, frame, folder, pixels):
    centre, span = Vector(frame["centre"]), float(frame["span"])
    if len(centre) != 3 or not np.isfinite([*centre, span]).all() or span <= 0:
        raise ValueError("Invalid camera framing")
    scene = bpy.data.scenes.new("Inspection")
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.cycles.max_bounces = 2
    scene.cycles.use_denoising = False
    scene.render.resolution_x = scene.render.resolution_y = pixels
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.world = bpy.data.worlds.new("Inspection sky")
    scene.world.color = (0.16, 0.18, 0.21)
    scene.view_settings.view_transform = "Standard"

    def add(data, name):
        ob = bpy.data.objects.new(name, data)
        scene.collection.objects.link(ob)
        return ob

    def aim(ob, direction, radius):
        offset = Vector(direction).normalized() * radius
        ob.location = centre + offset
        ob.rotation_euler = (-offset).to_track_quat("-Z", "Y").to_euler()

    clay = bpy.data.materials.new("Clay")
    clay.diffuse_color = (0.48, 0.48, 0.48, 1)
    for mesh, matrix in copies:
        mesh.materials.clear()
        mesh.materials.append(clay)
        mesh.polygons.foreach_set("material_index", np.zeros(len(mesh.polygons), dtype=np.int32))
        # Bake the full transform into the disposable copy, including parent shear.
        mesh.transform(matrix)
        if matrix.to_3x3().determinant() < 0:
            mesh.flip_normals()
        add(mesh, "Part")
    for direction, strength in [((-2, -3, 4), 32), ((3, 1, 2), 16)]:
        light = bpy.data.lights.new("Softbox", "AREA")
        light.energy = strength * span * span
        light.size = span * 1.3
        aim(add(light, "Softbox"), direction, span * 2)
    camera = bpy.data.cameras.new("Orthographic")
    camera.type = "ORTHO"
    camera.ortho_scale = span
    camera.clip_start = max(1e-6, span * 0.001)
    camera.clip_end = span * 10
    scene.camera = add(camera, "Camera")
    for name, direction in [("front", (0, -1, 0)), ("right", (1, 0, 0)),
                            ("top", (0, 0, 1)), ("three-quarter", (1, -1.6, 0.9))]:
        aim(scene.camera, direction, span * 3)
        scene.render.filepath = str(folder / (name + ".png"))
        if "FINISHED" not in bpy.ops.render.render(write_still=True, scene=scene.name):
            raise RuntimeError("Failed to render " + name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="New folder per revision")
    parser.add_argument("--collection", help="Asset collection including child collections")
    parser.add_argument("--views", action="store_true", help="Render orthographic clay images")
    parser.add_argument("--match", type=Path, help="Earlier metrics.json for locked framing")
    parser.add_argument("--pixels", type=int, default=640)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    if not bpy.app.background:
        raise RuntimeError("Run in a disposable background process")
    if not 64 <= args.pixels <= 4096:
        parser.error("Choose a resolution between 64 and 4096")
    collection = (bpy.data.collections[args.collection] if args.collection
                  else bpy.context.scene.collection)
    report, copies = snapshot(collection)
    if args.match:
        report["framing"] = json.loads(args.match.read_text(encoding="utf-8"))["framing"]
    args.out.mkdir(parents=True, exist_ok=False)
    (args.out / "metrics.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n",
                                           encoding="utf-8")
    if args.views:
        render(copies, report["framing"], args.out.resolve(), args.pixels)


if __name__ == "__main__":
    main()
