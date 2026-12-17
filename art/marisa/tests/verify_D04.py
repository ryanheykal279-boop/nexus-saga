"""Blender 4.3.2. Run inside art/marisa with -- new.json. Read only both models."""
import bpy, sys, hashlib, json
import numpy as np
from pathlib import Path
from collections import Counter

out=Path(sys.argv[-1])
assert not out.exists()
base=Path('models/MARISA_001_D03R_clean.blend')
target=Path('models/MARISA_001_D04_materials_v001.blend')
assert bpy.app.version_string=='4.3.2'
def sha(b):return hashlib.sha256(b).hexdigest()
def buffer(items,key,n,typ=np.int32):
    a=np.empty(n*len(items),dtype=typ)
    items.foreach_get(key,a)
    return a.tobytes()

def fingerprint(obj,m):
    parts=[np.asarray(obj.matrix_world,dtype=np.float64).tobytes(),
           buffer(m.vertices,'co',3,np.float32),buffer(m.edges,'vertices',2),
           buffer(m.loops,'vertex_index',1),buffer(m.polygons,'loop_start',1),
           buffer(m.polygons,'material_index',1),buffer(m.polygons,'use_smooth',1,np.bool_)]
    for layer in m.uv_layers:
        parts.extend([layer.name.encode(),buffer(layer.data,'uv',2,np.float32)])
    return sha(b''.join(len(b).to_bytes(8,'little')+b for b in parts))

def read(path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),load_ui=False,use_scripts=False)
    dg=bpy.context.evaluated_depsgraph_get()
    result={}
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        e=o.evaluated_get(dg)
        em=e.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
        result[o.name]=dict(source=fingerprint(o,o.data),evaluated=fingerprint(e,em),
                            family=o.users_collection[0].name[:2],hidden=o.hide_render,
                            uv=o.data.uv_layers.active.name if o.data.uv_layers.active else None)
        e.to_mesh_clear()
    return result

a=json.loads(Path('review/003R/after.json').read_text())
b=json.loads(Path('review/D04/geometry.json').read_text())
assert a.pop('sha256')==sha(base.read_bytes())=='8a393322525b01a03def944cf4cf35caa8234aec0f5d16bb1eb8dcb0362980ed'
assert b.pop('sha256')==sha(target.read_bytes())
assert a==b and len(b['checker'])==6
assert all(c['flips']==c['uv_zero']==0 for c in b['checker'].values())
before=read(base)
after=read(target)
assert before==after and len(after)==236
s=bpy.context.scene
assert not s.view_layers[0].material_override and not s.world.use_nodes
assert not (bpy.data.libraries or bpy.data.images or list(bpy.utils.blend_paths(absolute=True)))
assert not (bpy.data.actions or bpy.data.armatures or bpy.data.shape_keys)
assert s.view_settings.view_transform=='Standard' and s.view_settings.look=='None'
assert s.view_settings.exposure==0 and s.view_settings.gamma==1
slots={}
usage=Counter()
for name,rec in after.items():
    o=s.objects[name]
    assert o.material_slots and all(slot.material for slot in o.material_slots)
    ids={f.material_index for f in o.data.polygons}
    assert max(ids)<len(o.material_slots)
    colours=[slot.material.name.removeprefix('D04 • ') for slot in o.material_slots]
    slots[name]=colours
    usage.update(colours[i] for i in ids)
    if rec['family']=='10':assert rec['uv'] and colours[0].startswith('Hair / ')
    if name in b['checker']:
        assert ids=={0,1} and colours==['Violet cloth','Ivory cloth']
    if name in ('Horn • solid R','Trousers.R'):assert colours==['Violet cloth']
    if name in ('Horn • solid R','Horn • check L','Trousers.R','Trousers.L'):
        assert (sum(v.co.x for v in o.data.vertices)>0)==name.endswith('L')
assert slots['Diamond.L']==['Diamond / wearer left']
assert slots['Double curl.R']==slots['Double curl.R.001']==['Curl / wearer right']
assert slots['Marisa • continuous anatomy']==['Peach skin','Trickster smile']
for part,role in [('Iris','Violet iris'),('Pupil','Oval pupil'),('Catchlight','Catchlight'),('Eye insert','Sclera')]:
    assert slots[part+'.R']==slots[part+'.L']==[role]
def srgb(v):
    def enc(t):return round(255*(12.92*t if t<=.0031308 else 1.055*t**(1/2.4)-.055))
    return '#'+''.join(f'{enc(t):02X}' for t in v[:3])

prefix='D04 • '
materials={}
def check(t):
    assert all(l.is_valid and not l.is_muted for l in t.links)
    assert not any(n.mute or n.type in ('TEX_IMAGE','SCRIPT') for n in t.nodes)
    for n in t.nodes:
        if n.type=='GROUP':assert n.node_tree and n.node_tree.name.startswith(prefix)
for t in bpy.data.node_groups:
    check(t)
    assert t.users and all(i.is_linked for n in t.nodes if n.type=='GROUP_OUTPUT' for i in n.inputs if i.enabled and i.type!='CUSTOM')
for m in bpy.data.materials:
    assert m.name.startswith(prefix) and m.use_nodes
    name=m.name.removeprefix(prefix)
    assert usage[name]>0
    t=m.node_tree
    check(t)
    outnode,=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output]
    e=outnode.inputs['Surface'].links[0].from_node
    g=e.inputs['Color'].links[0].from_node
    assert e.type=='EMISSION' and e.inputs['Strength'].default_value==1 and g.type=='GROUP'
    assert m.cycles.emission_sampling=='NONE' and g.node_tree.name==m['family']
    vals={i.name:srgb(i.default_value) if i.type=='RGBA' else round(i.default_value,6) for i in g.inputs}
    assert srgb(m.diffuse_color)==vals['Base']==m['srgb']
    materials[name]=dict(inputs=vals,group=g.node_tree.name,objects=usage[name])
assert len(materials)==28 and len(bpy.data.node_groups)==9
palette={'Violet cloth':'4B2766','Berry cloth':'853665','Magenta piping':'C13A7A','Ivory cloth':'F5DFC2',
         'Gold trim and bells':'D7A45C','Hair / Silk':'D9C8DF','Hair / Silk.Shadow':'B997F2',
         'Hair / Silk.Light':'F4E8F8','Violet iris':'A764D9','Violet iris.Deep':'6E3AA6',
         'Peach skin':'FFE7D9','Curl / wearer right':'7A3DA6','Diamond / wearer left':'C13A7A'}
for k,expected in palette.items():
    name,_,channel=k.partition('.')
    assert materials[name]['inputs'][channel or 'Base']=='#'+expected
for k in ['Hair / Light','Hair / Shade','Hair / Lilac']:
    for ch in ('Base','Shadow','Light'):assert materials[k]['inputs'][ch]==materials['Hair / Silk']['inputs'][ch]
print('PASS',len(after),'meshes',len(materials),'materials',len(palette),'swatches')
report=dict(blender=bpy.app.version_string,sha256=sha(target.read_bytes()),geometry_audit_identical=True,
            meshes=after,materials=materials,slots=slots,channels_srgb=palette,external=[],groups=len(bpy.data.node_groups))
with out.open('x') as f:json.dump(report,f,indent=2,sort_keys=True,ensure_ascii=False)
