"""V01 static preview check. Run in a separate Blender 4.3.2 process.

blender -b --factory-startup --python-exit-code 1 -P source/inspect_glb.py -- model.glb new-report.json
"""
import hashlib
import json
import math
from pathlib import Path
import re
import struct
import sys

import bpy
from mathutils import Vector


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def texture_refs(obj):
    """Include texture data in material extensions as well as core PBR."""
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key.endswith('Texture') and isinstance(value, dict):
                yield value['index']
            else:
                yield from texture_refs(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from texture_refs(value)


def inspect_binary(raw):
    require(struct.unpack_from('<4sII', raw) == (b'glTF', 2, len(raw)), 'Invalid GLB header')
    offset = 12
    chunks = []
    for expected in (b'JSON', b'BIN\x00'):
        length, code = struct.unpack_from('<I4s', raw, offset)
        offset += 8
        require(length > 0 and length % 4 == 0 and code == expected, 'Bad chunk')
        chunks.append(raw[offset:offset + length])
        offset += length
    require(offset == len(raw), 'Truncated GLB or unexpected data')
    doc, buf = json.loads(chunks[0]), chunks[1]
    require(doc['asset']['version'] == '2.0', 'Expected glTF 2.0')
    require(len(doc['buffers']) == 1 and 'uri' not in doc['buffers'][0], 'External buffer')
    size = doc['buffers'][0]['byteLength']
    require(0 <= len(buf) - size <= 3, 'Invalid buffer size')
    views = doc['bufferViews']
    for view in views:
        start = view.get('byteOffset', 0)
        require(view['buffer'] == 0 and 0 <= start < start + view['byteLength'] <= size,
                'Buffer view outside the BIN chunk')

    require(not any(doc.get(k) for k in ('skins', 'animations', 'cameras')), 'Non-static payload')
    require('KHR_lights_punctual' not in doc.get('extensionsUsed', []), 'Scene lights present')
    for node in doc['nodes']:
        require(not {'skin', 'camera', 'weights'}.intersection(node), 'Rig or camera node')
        require(not re.search(r'\b(studio|floor|ground|backdrop|softbox|armature)\b',
                              node.get('name', ''), re.I), 'Non-character node in preview')

    images = []
    magic = {'image/png': b'\x89PNG\r\n\x1a\n', 'image/jpeg': b'\xff\xd8\xff'}
    for image in doc.get('images', []):
        require('uri' not in image and 'bufferView' in image, 'External image')
        view = views[image['bufferView']]
        start = view.get('byteOffset', 0)
        data = buf[start:start + view['byteLength']]
        require(data.startswith(magic[image['mimeType']]), 'Invalid image header')
        images.append(dict(name=image.get('name'), mime=image['mimeType'], bytes=len(data),
                           sha256=hashlib.sha256(data).hexdigest()))
    require(images, 'No embedded textures')
    tex = doc['textures']
    for texture in tex:
        require(0 <= texture['source'] < len(images), 'Missing texture source')
    mats = doc['materials']
    used = set()
    primitive_count = triangle_count = 0
    for mesh in doc['meshes']:
        for prim in mesh['primitives']:
            attrs = prim['attributes']
            require(prim.get('mode', 4) == 4 and not prim.get('targets'), 'Expected static triangles')
            require(not any(a.startswith(('JOINTS_', 'WEIGHTS_')) for a in attrs), 'Skin data')
            count = doc['accessors'][prim.get('indices', attrs['POSITION'])]['count']
            require(count > 0 and count % 3 == 0, 'Invalid triangle count')
            idx = prim['material']
            require(0 <= idx < len(mats), 'Invalid material')
            used.add(idx)
            if list(texture_refs(mats[idx])):
                require('TEXCOORD_0' in attrs, 'Textured mesh is missing a UV set')
            triangle_count += count // 3
            primitive_count += 1
    refs = {i for m in used for i in texture_refs(mats[m])}
    require(all(0 <= i < len(tex) for i in refs), 'Invalid texture index')
    require({tex[i]['source'] for i in refs} == set(range(len(images))), 'Unlinked image')
    strengths = {}
    for m in mats:
        if any(m.get('emissiveFactor', [])):
            strengths[m['name']] = m.get('extensions', {}).get(
                'KHR_materials_emissive_strength', {}).get('emissiveStrength', 1)
    return dict(asset=doc['asset'], binary_bytes=size, buffer_views=len(views),
                extensions=doc.get('extensionsUsed', []), nodes=len(doc['nodes']),
                meshes=len(doc['meshes']), primitives=primitive_count, triangles=triangle_count,
                materials=len(mats), used_material_names=sorted(mats[i]['name'] for i in used),
                emissive_strength=strengths, textures=len(tex), embedded_images=images,
                animation_clips=0, skins=0, cameras=0, lights=0)


def reimport(path, meta):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    require('FINISHED' in bpy.ops.import_scene.gltf(filepath=str(path)), 'Import failed')
    bpy.context.view_layer.update()
    objs = list(bpy.context.scene.objects)
    require(all(o.type in ('MESH', 'EMPTY') for o in objs), 'Unexpected object after import')
    require(not bpy.data.actions and not bpy.data.armatures, 'Unexpected animation or rig')
    meshes = [o for o in objs if o.type == 'MESH']
    require(meshes, 'Empty preview')
    points = [o.matrix_world @ Vector(v) for o in meshes for v in o.bound_box]
    require(all(math.isfinite(c) for p in points for c in p), 'Non-finite bounds')
    lo, hi = [[op(axis) for axis in zip(*points)] for op in (min, max)]
    require(all(a < b for a, b in zip(lo, hi)), 'Flat bounds')
    triangles = sum(len(o.data.loop_triangles) for o in meshes)
    require(triangles == meta['triangles'], 'Triangle count changed on import')
    mats = {slot.material for o in meshes for slot in o.material_slots}
    require(None not in mats and all(m.use_nodes for m in mats), 'Broken material slot')
    names = sorted(m.name for m in mats)
    require(names == meta['used_material_names'], 'Materials lost or renamed on import')
    images = {node.image for m in mats for node in m.node_tree.nodes if node.type == 'TEX_IMAGE'}
    require(None not in images and len(images) >= len(meta['embedded_images']), 'Missing image nodes')
    loaded = {}
    for img in images:
        require(min(img.size) > 0 and img.has_data, 'Unreadable texture ' + img.name)
        loaded[img.name] = list(img.size)
    return dict(mesh_objects=len(meshes), triangles=triangles,
                vertices=sum(len(o.data.vertices) for o in meshes),
                bounds_xyz_m={'min': lo, 'max': hi}, material_names=names, loaded_images_px=loaded)


if __name__ == '__main__':
    path, report = (Path(arg).resolve() for arg in sys.argv[sys.argv.index('--') + 1:])
    raw = path.read_bytes()
    data = dict(file=path.name, sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw),
                blender=bpy.app.version_string, glb=inspect_binary(raw))
    data['reimport'] = reimport(path, data['glb'])
    with report.open('x', encoding='utf-8') as out:
        json.dump(data, out, ensure_ascii=False, indent=2, allow_nan=False)
        out.write('\n')
    print('Verified GLB', path.name, data['sha256'], data['reimport']['triangles'], 'triangles')
