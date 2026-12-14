"""Inspect an actual saved experiment. No writes to Blender assets."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import sys

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT.parents[1] / 'src')]
from audit import EXPECTED_KEYS, LIMIT, inspect, morph_checks, require
from lab import BASE, npr


def fingerprint(obj, graph, digest):
    mesh = obj.evaluated_get(graph)
    data = mesh.to_mesh()
    try:
        # Compare real geometry across styles independently of material names.
        digest.update(obj.name.encode())
        for items, key, stride, dtype in [(data.vertices, 'co', 3, '<f4'),
                                          (data.loops, 'vertex_index', 1, '<i4'),
                                          (data.polygons, 'loop_total', 1, '<i4')]:
            values = np.empty(stride*len(items), dtype=dtype)
            items.foreach_get(key, values)
            digest.update(values.tobytes())
        digest.update(np.asarray(obj.matrix_world, dtype='<f4').tobytes())
    finally:
        mesh.to_mesh_clear()


def main():
    src = Path(bpy.data.filepath)
    scene = bpy.context.scene
    style = scene['HANA_001 | NPR']
    require(style == src.parent.name and style in ('A','B','C'), 'Unexpected style')
    require(scene['003.2 | source SHA256'] == BASE[src.stem], 'Wrong input')
    require(scene.render.engine == 'CYCLES' and scene['Key preset']=='key', 'Not the default shot')
    require(npr.GROUP in bpy.data.node_groups, 'Missing shader control')
    require(not bpy.data.libraries and not bpy.data.armatures and not bpy.data.actions, 'Check dependencies')
    graph = bpy.context.evaluated_depsgraph_get()
    maps = {}
    for im in bpy.data.images:
        if im.type == 'RENDER_RESULT':
            continue
        require(im.packed_file and im.colorspace_settings.name=='Non-Color', 'Unpacked or gamma-corrected '+im.name)
        maps[im.name] = dict(size=list(im.size), sha256=sha256(im.packed_file.data).hexdigest())
    unmasked = src.stem == 'mechanic'
    require(len(maps)==(5 if unmasked else 0), 'Missing texture')
    keys, trees, issues = {}, {}, {}
    geo, ink = Counter(), Counter()
    mats = set()
    core = sha256()
    for obj in sorted(scene.objects, key=lambda ob: ob.name):
        if obj.type not in ('MESH','CURVE'):
            continue
        mats.update(s.material.name for s in obj.material_slots if s.material)
        if 'origin_mesh' in obj:
            require(obj['origin_mesh'] in scene.objects, 'Missing contour source')
            obj.data.calc_loop_triangles()
            ink.update(dict(objects=1, triangles=len(obj.data.loop_triangles)))
            continue
        if obj.data.shape_keys:
            keys[obj.name] = [k.name for k in obj.data.shape_keys.key_blocks]
        fingerprint(obj, graph, core)
        trees[obj.name], details = inspect(obj, graph)
        geo.update(details)
        geo[obj.type] += 1
        defects = {k: details[k] for k in ('tiny_triangles','overfull_edges','inconsistent_edges',
                   'wire_edges','loose_vertices','invalid_materials','same_island_pairs') if details[k]}
        if defects:
            issues[obj.name] = defects
    require(ink['objects']>0, 'Missing outline')
    expected = {'Hana • expression contours': EXPECTED_KEYS} if unmasked else {}
    require(keys == expected, 'Key layout changed')
    if unmasked:
        head = scene.objects['Hana • facial sculpt'].data
        require(head.has_custom_normals and 'FacePlan' in head.uv_layers, 'Missing normal or UV')
    tests = {name: morph_checks(scene.objects[name],trees,graph) for name in keys}
    data = dict(file=src.name, bytes=src.stat().st_size, style=style,
                blender=bpy.app.version_string, sha256=sha256(src.read_bytes()).hexdigest(),
                source_sha256=BASE[src.stem], packed_maps=maps, objects=len(scene.objects),
                materials_used=len(mats), evaluated_geometry=geo, geometry_sha256=core.hexdigest(),
                render_only_hulls=ink, face_custom_normals=unmasked, shape_keys=keys,
                threshold_cm2=LIMIT, findings=issues, isolated_states=tests)
    src.with_suffix('.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    print('Inspection',src.name,core.hexdigest(),geo,ink,issues)
    for checks in tests.values():
        for label,state in checks.items():
            require(not any(state[k] for k in ['self_overlap_pairs','other_contacts','tiny_triangles']),label)
    require(not issues, 'Inspect geometry findings')


if __name__ == '__main__':
    main()
