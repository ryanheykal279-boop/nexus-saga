"""Static preview. Joins only the disposable, in-memory export copy per region."""
import bpy,sys,json,struct
from pathlib import Path
src=Path(bpy.data.filepath)
dest=Path(sys.argv[sys.argv.index('--')+1]).resolve()
if dest.exists(): raise FileExistsError(dest)
assert src.name=='VULCAN_V01_WRATH.blend' and dest.suffix=='.glb'
D=bpy.data
# Bake the scalar control into glTF emission strength only, keep all physical splits.
heat=D.node_groups['V01 • Magma intensity'].nodes['HEAT'].outputs[0].default_value
expected={}
for m in D.materials:
    if not m.name.startswith('V01 •'):continue
    tree=m.node_tree
    bs=tree.nodes.get('Principled BSDF')
    e=bs.inputs['Emission Strength']
    if e.is_linked:
        link=e.links[0]
        e.default_value=link.from_node.inputs[1].default_value*heat
        tree.links.remove(link)
    # glTF preview exports the tiling albedo. Micro-relief is a Blender feature.
    for lk in list(bs.inputs['Normal'].links):
        tree.links.remove(lk)
    color=bs.inputs['Base Color']
    rgb=color.links[0].from_node.inputs[1].default_value if color.is_linked else color.default_value
    expected[m.name]=(list(rgb)[:3],color.is_linked)
    if color.is_linked:
        # The 4.3 glTF exporter only reads pigment factors on the new Mix
        # node. Translate legacy MixRGB on the export copy and verify below.
        src_tex=color.links[0].from_node.inputs[2].links[0].from_socket
        mx=tree.nodes.new('ShaderNodeMix')
        mx.data_type='RGBA'
        mx.blend_type='MULTIPLY'
        mx.inputs[0].default_value=1
        mx.inputs[6].default_value=rgb
        tree.links.new(src_tex,mx.inputs[7])
        tree.links.new(mx.outputs[2],color)
export=[]
for name in ['hair','face','torso','mantle','arms','hands','cloth','legs']:
    bpy.ops.object.select_all(action='DESELECT')
    group=sorted(D.collections[name].objects,key=lambda ob:ob.name)
    for ob in group:
        ob.select_set(True)
    active=bpy.context.view_layer.objects.active=group[0]
    assert 'FINISHED' in bpy.ops.object.join()
    active.name='Wrath • '+name
    active.data.name='V01 • '+name
    export.append(active)
bpy.ops.object.select_all(action='DESELECT')
for ob in export:ob.select_set(True)
result=bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',use_selection=True,
    export_animations=False,export_skins=False,export_morph=False,
    export_normals=True,export_texcoords=True,export_cameras=False,export_lights=False,
    export_yup=True,export_materials='EXPORT',export_draco_mesh_compression_enable=False)
assert 'FINISHED' in result
raw=dest.read_bytes()
doc=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
for m in doc['materials']:
    rgb,is_map=expected[m['name']]
    p=m.get('pbrMetallicRoughness',{})
    assert is_map==('baseColorTexture' in p),m
    assert max(abs(a-b) for a,b in zip(p.get('baseColorFactor',[1,1,1]),rgb))<.00005,m
print('Preview pigments and texture bindings match Blender')
