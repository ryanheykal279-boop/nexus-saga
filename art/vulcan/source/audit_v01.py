"""Run from a separate process with a never-before-used output filename.

blender -b input.blend --python-exit-code 1 -P source/audit_v01.py -- report.json

Counts are per linked character mesh object at rest. Geometry is checked before
modifiers. The Studio collection is excluded from model totals. Boundary edges
are informational: the hem, hair and facial overlay meshes use open surfaces.
"""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys

import bmesh
import bpy
import numpy as np


def inspect_mesh(obj, materials):
    mesh = obj.data
    tmp = mesh.copy()
    try:
        changed = tmp.validate(clean_customdata=False)
    finally:
        bpy.data.meshes.remove(tmp)

    counts = Counter(objects=1, vertices=len(mesh.vertices),
                     faces=len(mesh.polygons), edges=len(mesh.edges),
                     invalid_meshes=int(changed), empty_meshes=int(not mesh.polygons),
                     meshes_with_uv=int(bool(mesh.uv_layers)))
    slots = [slot.material for slot in obj.material_slots]
    counts['empty_material_slots'] = slots.count(None)
    for mat in slots:
        if mat:
            materials.add(mat.name)
    counts['faces_missing_material'] = sum(
        poly.material_index >= len(slots) or not slots[poly.material_index]
        for poly in mesh.polygons
    )

    # Measure true world bounds and areas, including non-uniform object transforms.
    vertices = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", vertices)
    matrix = np.asarray(obj.matrix_world, dtype=np.float64)
    points = vertices.reshape(-1, 3) @ matrix[:3, :3].T + matrix[:3, 3]
    valid = np.isfinite(points).all(axis=1)
    counts['nonfinite_vertices'] = int((~valid).sum())
    if changed or not valid.all() or not mesh.polygons:
        return counts, points[valid]

    mesh.calc_loop_triangles()
    counts['triangles'] = len(mesh.loop_triangles)
    indices = np.empty(len(mesh.loop_triangles) * 3, np.int32)
    mesh.loop_triangles.foreach_get("vertices", indices)
    triangle = points[indices.reshape(-1, 3)]
    normals = np.cross(triangle[:, 1] - triangle[:, 0], triangle[:, 2] - triangle[:, 0])
    counts['zero_area_triangles'] = int((np.linalg.norm(normals, axis=1) == 0).sum())
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        counts['isolated_vertices'] = sum(not v.link_edges for v in bm.verts)
        counts['wire_edges'] = sum(e.is_wire for e in bm.edges)
        counts['boundary_edges'] = sum(e.is_boundary for e in bm.edges)
        counts['edges_over_two_faces'] = sum(len(e.link_faces) > 2 for e in bm.edges)
        counts['inconsistent_winding'] = sum(
            e.is_manifold and not e.is_contiguous for e in bm.edges
        )
    finally:
        bm.free()
    return counts, points


def inspect_resources():
    images = {}
    for image in bpy.data.images:
        if image.type in {'RENDER_RESULT', 'COMPOSITING'}:
            continue
        images[image.name] = {
            'source': image.source, 'pixels': list(image.size),
            'packed': bool(image.packed_files),
            'sha256': [sha256(item.packed_file.data).hexdigest() for item in image.packed_files],
        }
    return {
        'images': images,
        # In Blender 4.3.2 packed=True *includes* the original source paths
        # of embedded files. Only report assets required at runtime.
        'external_files': sorted(set(bpy.utils.blend_paths(packed=False))),
        'linked_libraries': len(bpy.data.libraries),
        'empty_image_nodes': sorted(
            f"{mat.name}/{node.name}" for mat in bpy.data.materials if mat.node_tree
            for node in mat.node_tree.nodes if node.type == 'TEX_IMAGE' and not node.image
        ),
        'armatures': len(bpy.data.armatures),
        'shape_key_datablocks': len(bpy.data.shape_keys),
        'actions': len(bpy.data.actions),
        'keyframes': sum(len(curve.keyframe_points) for action in bpy.data.actions
                         for curve in action.fcurves),
    }


def main(report):
    source = Path(bpy.data.filepath)
    if not source.is_file():
        raise ValueError("Open a saved Blender file before running this audit")
    groups = defaultdict(Counter)
    total = Counter()
    issues = {}
    ignored = []
    materials = set()
    bounds = []
    checks = ('invalid_meshes', 'empty_meshes', 'nonfinite_vertices',
              'zero_area_triangles', 'isolated_vertices', 'wire_edges',
              'edges_over_two_faces', 'inconsistent_winding',
              'empty_material_slots', 'faces_missing_material')
    for obj in sorted(bpy.context.scene.objects, key=lambda o: o.name):
        if obj.type != 'MESH':
            continue
        names = sorted(c.name for c in obj.users_collection)
        if any(name.startswith("Studio") for name in names):
            ignored.append(obj.name)
            continue
        counts, points = inspect_mesh(obj, materials)
        if len(points):
            bounds.extend((points.min(axis=0), points.max(axis=0)))
        groups[names[0] if names else "Scene"].update(counts)
        total.update(counts)
        bad = {k: counts[k] for k in checks if counts[k]}
        if bad:
            issues[obj.name] = bad

    resources = inspect_resources()
    dimensions = {}
    if bounds:
        metres = np.array(bounds) * bpy.context.scene.unit_settings.scale_length
        dimensions = {k: v.round(7).tolist() for k, v in (
            ('min', metres.min(axis=0)), ('max', metres.max(axis=0)),
            ('size', np.ptp(metres, axis=0)))}
    errors = [k for k in checks if total[k]]
    errors.extend(k for k, v in resources.items() if k != 'images' and v)
    if not bounds or not materials:
        errors.append('missing_character')
    if any(not min(im['pixels']) or not im['packed'] for im in resources['images'].values()):
        errors.append('unpacked_or_empty_image')
    audit = {
        'blender': bpy.app.version_string,
        'file': source.name,
        'sha256': sha256(source.read_bytes()).hexdigest(),
        'by_collection': groups, 'totals': total,
        'materials': sorted(materials), 'bounds_xyz_m': dimensions,
        'excluded_studio_meshes': ignored, 'geometry_issues': issues,
        'resources': resources, 'failed_checks': errors,
    }
    with report.open('x', encoding='utf-8') as stream:
        json.dump(audit, stream, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False)
        stream.write('\n')
    print("V01 totals", dict(total))
    print("V01 failed checks", errors)
    if errors:
        raise RuntimeError("Inspect " + str(report))


if __name__ == '__main__':
    main(Path(sys.argv[sys.argv.index('--') + 1]))
