"""Re-open a 003.4 master in Blender with --disable-autoexec. Never save it."""
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import bpy

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[2] / "src"))
from audit import inspect, require


def trace(material):
    """Walk from the Cycles output, not from unreferenced data blocks."""
    tree = material.node_tree
    output = tree.get_output_node('CYCLES') if material.use_nodes else None
    require(output and output.inputs['Surface'].is_linked, material.name)
    reached = set()
    todo = [output]
    while todo:
        node = todo.pop()
        if node in reached:
            continue
        reached.add(node)
        for socket in node.inputs:
            for link in socket.links:
                require(link.is_valid and not link.is_muted, material.name)
                todo.append(link.from_node)
        if node.type == 'GROUP':
            # Hana's only group is the light controller. Check as well that
            # it introduces no unexamined image or UV dependencies.
            require(node.node_tree and all(n.type in ('GROUP_OUTPUT','COMBXYZ','VALUE')
                                          for n in node.node_tree.nodes), material.name)
        if node.type == 'TEX_IMAGE':
            require(node.image and node.inputs['Vector'].is_linked, material.name)
    return sorted(n.image.name for n in reached if n.type == 'TEX_IMAGE'), {
        n.uv_map for n in reached if n.type == 'UVMAP'}


def scan():
    path = Path(bpy.data.filepath)
    old = json.loads(path.with_suffix('.json').read_text())
    require(hashlib.sha256(path.read_bytes()).hexdigest() == old['sha256'], 'Master SHA mismatch')
    graph = bpy.context.evaluated_depsgraph_get()
    textures = {}
    UV = defaultdict(Counter)
    missing, clipped, collapsed = [], [], []
    groups = {'model': Counter(), 'ink': Counter()}
    detail = {}
    trees = {}
    mats = {}
    used = set()
    for obj in sorted(bpy.context.scene.objects, key=lambda o: o.name):
        if obj.type not in ('MESH','CURVE'):
            continue
        ink = 'origin_mesh' in obj
        kind = 'ink' if ink else 'model'
        tree, stats = inspect(obj, graph)
        groups[kind].update(stats)
        if ink:
            source = bpy.context.scene.objects.get(obj['origin_mesh'])
            require(source and not obj.hide_render and not obj.visible_shadow, obj.name)
            groups[kind]['objects'] += 1
        else:
            trees[obj.name] = tree
            groups[kind][obj.type] += 1
        detail[obj.name] = (kind, obj.type, stats)
        ev = obj.evaluated_get(graph)
        m = ev.to_mesh(preserve_all_data_layers=True, depsgraph=graph)
        try:
            for mat in m.materials:
                if mat and mat.name not in mats:
                    mats[mat.name] = trace(mat)
            slots = {p.material_index for p in m.polygons}
            for i in sorted(slots):
                mat = m.materials[i]
                used.add(mat.name)
                images, uv_maps = mats[mat.name]
                for name in images:
                    textures.setdefault(name, set()).add(mat.name)
                for name in sorted(uv_maps):
                    layer = m.uv_layers.get(name)
                    if not layer:
                        missing.append([obj.name, obj.type, mat.name, name])
                        continue
                    UV[name]['assignments'] += 1
                    points = [layer.data[j].uv for p in m.polygons if p.material_index == i
                              for j in p.loop_indices]
                    require(all(math.isfinite(x) for pt in points for x in pt), obj.name)
                    if images:
                        outside = sum(any(x < 0 or x > 1 for x in pt) for pt in points)
                        if outside:
                            clipped.append(dict(object=obj.name, uv=name, corners=outside,
                                                total=len(points), low=[min(pt) for pt in zip(*points)],
                                                high=[max(pt) for pt in zip(*points)],
                                                modes=sorted({n.extension for n in mat.node_tree.nodes
                                                              if n.type=='TEX_IMAGE'})))
                        if len({tuple(pt) for pt in points}) < 3:
                            collapsed.append([obj.name, name])
        finally:
            ev.to_mesh_clear()
    for name, im in old['packed_maps'].items():
        tex = bpy.data.images[name]
        require(tex.packed_file and list(tex.size) == im['size'] and tex.has_data and
                tex.colorspace_settings.name == 'Non-Color' and
                hashlib.sha256(tex.packed_file.data).hexdigest() == im['sha256'], name)
    require(set(textures) == set(old['packed_maps']), 'Unused or unexpected packed map')
    require(groups['model'] == Counter(old['evaluated_geometry']) and
            groups['ink'] == Counter(old['render_only_hulls']), 'Topology changed')
    contacts = [[a,b,len(h)] for a,b in combinations(trees,2) if (h := trees[a].overlap(trees[b]))]
    require(contacts == old['contact_pairs'], 'Contact list changed')
    def ranking(key):
        items = [[name, kind, typ, stats[key]] for name, (kind, typ, stats) in detail.items() if stats[key]]
        return sorted(items, key=lambda x: -x[-1])
    sleeves = [n for n in trees if n.startswith('Sleeve')]
    plates = [n for n in trees if n.startswith('Pauldron')]
    plate_pairs = [[a,b,len(h)] for a in plates for b in sleeves if (h := trees[a].overlap(trees[b]))]
    if path.name == 'masked_0034.blend':
        require(plates and sleeves, 'Missing sleeve or armour')
    return dict(blender=bpy.app.version_string, file=path.name, sha256=old['sha256'],
                topology_and_contacts_match=True, geometry=groups,
                material_slots_distinct=len(mats), materials_on_faces=len(used),
                image_materials={k:sorted(v) for k,v in textures.items()},
                UV=UV, missing_uv=missing, constant_image_uv=collapsed,
                image_uv_outside_unit_square=clipped,
                nonzero_boundaries=ranking('boundary_edges'),
                islands_intersecting=ranking('separate_island_pairs'),
                object_pairs=len(contacts), triangle_pairs_between_objects=sum(x[2] for x in contacts),
                top_contacts=sorted(contacts, key=lambda x:-x[2])[:12],
                shoulder_sleeve_tests=len(plates)*len(sleeves), shoulder_sleeve_hits=plate_pairs)


if __name__ == '__main__':
    report = scan()
    result = OUT / Path(report['file']).with_suffix('.json')
    result.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
    print('Inspected', report['file'], 'missing UV assignments:', len(report['missing_uv']))
