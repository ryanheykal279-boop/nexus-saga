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
from build import BASE, npr
from itertools import combinations
from audit import surface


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
    variant=src.stem.split('_')[0]
    require(style=='003.4' and src.stem==variant+'_0034','Unexpected style')
    require(scene['003.2 | source SHA256'] == BASE[variant], 'Wrong input')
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
    unmasked = variant == 'mechanic'
    require(len(maps)==(7 if unmasked else 1), 'Missing texture')
    keys, trees, issues = {}, {}, {}
    geo, ink = Counter(), Counter()
    mats = set()
    core = sha256()
    for obj in sorted(scene.objects, key=lambda ob: ob.name):
        if obj.type not in ('MESH','CURVE'):
            continue
        mats.update(s.material.name for s in obj.material_slots if s.material)
        if 'origin_mesh' in obj:
            _,details=inspect(obj,graph)
            ink.update(details)
            ink['objects']+=1
            for key in ('boundary_edges','overfull_edges','inconsistent_edges','wire_edges','loose_vertices',
                        'tiny_triangles','invalid_materials','same_island_pairs'):
                if details[key]:
                    issues.setdefault(obj.name,{})[key]=details[key]
            require(obj['origin_mesh'] in scene.objects, 'Missing contour source')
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
    contacts=[[a,b,len(hits)] for a,b in combinations(trees,2) if (hits:=trees[a].overlap(trees[b]))]
    combos={}
    if unmasked:
        obj=scene.objects['Hana • expression contours']
        blocks=list(obj.data.shape_keys.key_blocks)[1:]
        for first,second in combinations(blocks,2):
            for a,b in [(.1,.9),(.25,.75),(.5,.5),(.75,.25),(.9,.1),(.5,1.),(1.,.5),(1.,1.)]:
                first.value,second.value=a,b
                bpy.context.view_layer.update()
                ev=obj.evaluated_get(graph)
                m=ev.to_mesh()
                t,pairs,_=surface(ev,m)
                hits={name:len(h) for name,tree in trees.items() if name!=obj.name and (h:=tree.overlap(t))}
                tiny=sum(f.area<LIMIT for f in m.loop_triangles)
                allowed=second.name=='Mouth' or a+b<=1
                combos[f'{first.name}@{a}+{second.name}@{b}']=dict(in_range=allowed,
                         self_overlap=pairs,contacts=hits,tiny=tiny,passed=not(pairs or hits or tiny))
                ev.to_mesh_clear()
                first.value=second.value=0
    data = dict(file=src.name, bytes=src.stat().st_size, style=style,
                blender=bpy.app.version_string, sha256=sha256(src.read_bytes()).hexdigest(),
                source_sha256=BASE[variant], packed_maps=maps, objects=len(scene.objects),
                materials_used=len(mats), evaluated_geometry=geo, geometry_sha256=core.hexdigest(),
                render_only_hulls=ink, face_custom_normals=unmasked, shape_keys=keys,
                triangles_with_ink=geo["triangles"]+ink["triangles"],contact_pairs=contacts,
                paired_states=combos,threshold_cm2=LIMIT, findings=issues, isolated_states=tests)
    src.with_suffix('.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    print('Inspection',src.name,core.hexdigest(),geo,ink,issues)
    for checks in tests.values():
        for label,state in checks.items():
            require(not any(state[k] for k in ['self_overlap_pairs','other_contacts','tiny_triangles']),label)
    require(all(state['passed'] or not state['in_range'] for state in combos.values()),'Expression conflict')
    require(not issues, 'Inspect geometry findings')


if __name__ == '__main__':
    main()
