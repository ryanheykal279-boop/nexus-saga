"""Blender 4.3 headless inspection of a reopened master. No .blend writes."""
import argparse
from collections import Counter, defaultdict
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils.bvhtree import BVHTree


LIMIT = 1e-8  # cm² in Hana's modelling coordinates
EXPECTED_KEYS = ['Basis', 'Focused', 'Determined', 'Calm', 'Blink', 'Mouth']


def require(condition, message):
    if not condition:
        raise ValueError(message)


def islands(mesh):
    """Component IDs let us separate a folded face from two overlapping locks."""
    root = list(range(len(mesh.vertices)))

    def find(v):
        while root[v] != v:
            root[v] = root[root[v]]
            v = root[v]
        return v

    for e in mesh.edges:
        a, b = e.vertices
        root[find(a)] = find(b)
    return [find(v) for v in range(len(root))]


def surface(obj, mesh, classify=False):
    mesh.calc_loop_triangles()
    points = [obj.matrix_world @ v.co for v in mesh.vertices]
    triangles = [tuple(t.vertices) for t in mesh.loop_triangles]
    require(points and triangles, f'Empty object {obj.name}')
    require(all(math.isfinite(n) for p in points for n in p), f'Invalid XYZ {obj.name}')
    tree = BVHTree.FromPolygons(points, triangles, all_triangles=True)
    component = islands(mesh) if classify else None
    count = internal = 0
    for a,b in tree.overlap(tree):
        if a >= b or not set(triangles[a]).isdisjoint(triangles[b]):
            continue
        count += 1
        if classify and component[triangles[a][0]] == component[triangles[b][0]]:
            internal += 1
    return tree, count, internal


def inspect(obj, graph):
    ev = obj.evaluated_get(graph)
    m = ev.to_mesh()
    try:
        tree, count, internal = surface(ev, m, classify=True)
        bm = bmesh.new()
        bm.from_mesh(m)
        details = dict(
            vertices=len(m.vertices),
            triangles=len(m.loop_triangles),
            faces=len(m.polygons),
            quads=sum(p.loop_total == 4 for p in m.polygons),
            ngons=sum(p.loop_total > 4 for p in m.polygons),
            boundary_edges=sum(e.is_boundary for e in bm.edges),
            overfull_edges=sum(len(e.link_faces) > 2 for e in bm.edges),
            inconsistent_edges=sum(e.is_manifold and not e.is_contiguous for e in bm.edges),
            wire_edges=sum(e.is_wire for e in bm.edges),
            loose_vertices=sum(not v.link_edges for v in bm.verts),
            tiny_triangles=sum(t.area < LIMIT for t in m.loop_triangles),
            invalid_materials=sum(p.material_index >= len(m.materials)
                                  or m.materials[p.material_index] is None for p in m.polygons),
            self_overlap_pairs=count,
            same_island_pairs=internal,
            separate_island_pairs=count-internal,
        )
        bm.free()
        if obj.type == 'MESH':
            obj.data.calc_loop_triangles()
            details['base_vertices'] = len(obj.data.vertices)
            details['base_triangles'] = len(obj.data.loop_triangles)
        return tree, details
    finally:
        ev.to_mesh_clear()


def morph_checks(obj, trees, graph):
    blocks = obj.data.shape_keys.key_blocks
    require([k.name for k in blocks] == EXPECTED_KEYS, 'Unexpected shape keys')
    for key in blocks:
        require(len(key.data) == len(obj.data.vertices), key.name + ' vertex mismatch')
        require(all(math.isfinite(n) for v in key.data for n in v.co), key.name + ' invalid')
        require(key.value == 0, 'Expected neutral file')
    results = {}
    for idx, key in enumerate(blocks):
        for weight in ([0] if idx == 0 else [i/10 for i in range(1,11)]):
            key.value = weight
            bpy.context.view_layer.update()
            ev = obj.evaluated_get(graph)
            mesh = ev.to_mesh()
            try:
                tree, overlaps, _ = surface(ev, mesh)
                results[f'{key.name}@{weight}'] = dict(
                    triangles=len(mesh.loop_triangles),
                    min_area=min(t.area for t in mesh.loop_triangles),
                    tiny_triangles=sum(t.area < LIMIT for t in mesh.loop_triangles),
                    self_overlap_pairs=overlaps,
                    other_contacts={other:len(hits) for other, t in trees.items()
                                    if other != obj.name and (hits := tree.overlap(t))})
            finally:
                ev.to_mesh_clear()
                key.value = 0
    bpy.context.view_layer.update()
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    src = Path(bpy.data.filepath)
    require(src.stem in ('mechanic', 'masked'), 'Unexpected Blender file')
    scene = bpy.context.scene
    graph = bpy.context.evaluated_depsgraph_get()
    group_totals = defaultdict(Counter)
    types = Counter(o.type for o in scene.objects)
    stats, mats, objects, trees, keys = Counter(), set(), {}, {}, {}
    require(not bpy.data.libraries, 'External library')
    require(not any(im.source == 'FILE' and not im.packed_file for im in bpy.data.images),
            'External texture')
    for obj in sorted(scene.objects, key=lambda o:o.name):
        if obj.type not in ('MESH', 'CURVE'):
            continue
        mats.update(s.material.name for s in obj.material_slots if s.material)
        if obj.data.shape_keys:
            keys[obj.name] = [k.name for k in obj.data.shape_keys.key_blocks]
        trees[obj.name], detail = inspect(obj, graph)
        stats.update(detail)
        group = obj.users_collection[0].name
        group_totals[group].update(detail)
        objects[obj.name] = dict(collection=group, type=obj.type, **detail)
    expected = {'Hana • expression contours': EXPECTED_KEYS} if src.stem == 'mechanic' else {}
    require(keys == expected, 'Unexpected key layout')
    pairs = []
    for (a,ta),(b,tb) in combinations(trees.items(), 2):
        hits = ta.overlap(tb)
        if hits:
            pairs.append([a,b,len(hits)])
    result = dict(file=src.name, bytes=src.stat().st_size,
                  sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
                  blender=bpy.app.version_string, objects=len(scene.objects), types=types,
                  materials_used=len(mats), materials_total=len(bpy.data.materials),
                  geometry=stats, shape_keys=keys, external_libraries=len(bpy.data.libraries),
                  contact_object_pairs=len(pairs), contact_triangle_pairs=sum(p[2] for p in pairs),
                  min_area_threshold_cm2=LIMIT)
    print('AUDIT',json.dumps(result))
    result['morph_checks'] = {name:morph_checks(scene.objects[name], trees, graph) for name in keys}
    result['by_collection'] = group_totals
    result['by_object'] = objects
    result['contact_pairs'] = sorted(pairs, key=lambda p:-p[2])
    args.out.parent.mkdir(exist_ok=True, parents=True)
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False)+'\n')
    if not args.baseline:
        for field in ('overfull_edges','inconsistent_edges','wire_edges','loose_vertices',
                      'tiny_triangles','invalid_materials','same_island_pairs'):
            require(stats[field] == 0, f'{field} = {stats[field]}')
        for checks in result['morph_checks'].values():
            for label, state in checks.items():
                require(state['tiny_triangles'] == 0, 'Tiny triangles in '+label)
                require(not state['self_overlap_pairs'] and not state['other_contacts'],
                        'Unexpected contour contact in '+label)


if __name__ == '__main__':
    main()
