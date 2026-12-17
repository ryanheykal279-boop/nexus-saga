"""Compare rest cages, evaluated world geometry and Blender node data, then test FK and all expressions."""
from pathlib import Path
import sys,json,hashlib,bpy,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src/E05'))
from rig import RIG,BODY,D04,skeleton
from poses import apply,POSES,LABELS

def digest(data):return hashlib.sha256(data).hexdigest()
def packed(a):return digest(json.dumps(a,sort_keys=True,ensure_ascii=False).encode())
def buf(s,k,n=1,dtype=np.int32):
    a=np.empty(n*len(s),dtype)
    s.foreach_get(k,a)
    return a
def xyz(m):return buf(m.vertices,'co',3,np.float32).reshape(-1,3)
def topology(m):
    chunks=[buf(m.edges,'vertices',2),buf(m.loops,'vertex_index'),buf(m.polygons,'loop_start'),
            buf(m.polygons,'use_smooth',1,np.bool_),buf(m.polygons,'material_index')]
    for uv in m.uv_layers:chunks.append(buf(uv.data,'uv',2,np.float32))
    return packed([[digest(a.tobytes()) for a in chunks],[u.name for u in m.uv_layers],[s.name for s in m.materials]])
def prop(x):
    if isinstance(x,(str,float,int,bool)) or x is None:return x
    if hasattr(x,'name'):return x.name
    return list(x)
def graph(t):
    data={}
    for n in t.nodes:
        v={k:prop(getattr(n,k)) for k in ('bl_idname','mute','node_tree','operation','samples','blend_type','clamp',
                'use_clamp','interpolation_type','vector_type','object','uv_map','image') if hasattr(n,k)}
        v['inputs']=[(i.identifier,prop(i.default_value)) for i in n.inputs if hasattr(i,'default_value')]
        if hasattr(n,'color_ramp'):
            v['ramp']=[n.color_ramp.interpolation,[(a.position,list(a.color)) for a in n.color_ramp.elements]]
        data[n.name]=v
    links=sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in t.links)
    return packed([data,links])
def read(path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),load_ui=False,use_scripts=False)
    originals,world={},{}
    dg=bpy.context.evaluated_depsgraph_get()
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        ev=o.evaluated_get(dg)
        A=np.asarray(ev.matrix_world)
        world[o.name]=xyz(ev.data)@A[:3,:3].T+A[:3,3]
        originals[o.name]=[topology(o.data),digest(xyz(o.data).tobytes()),topology(ev.data),o.hide_render]
    mats={m.name:[graph(m.node_tree),list(m.diffuse_color),m.cycles.emission_sampling] for m in bpy.data.materials}
    trees={t.name:graph(t) for t in bpy.data.node_groups if t.type=='SHADER'}
    return originals,world,mats,trees

dest=Path(sys.argv[-1])
assert not dest.exists()
new=Path(bpy.data.filepath)
old=Path('models/MARISA_001_D04_materials_v001.blend')
assert digest(old.read_bytes())==D04
a,p,ma,ta=read(old)
b,q,mb,tb=read(new)
assert a==b and len(a)==236,[k for k in a if a[k]!=b.get(k)]
assert ma==mb and ta==tb and len(ma)==28 and len(ta)==9
err=max(float(np.linalg.norm(q[n]-p[n],axis=1).max()) for n in p)
assert err<1e-6,err
assert not list(bpy.utils.blend_paths(absolute=True)) and not bpy.data.libraries and not bpy.data.images
assert not bpy.data.actions and len(bpy.data.armatures)==1
s=bpy.context.scene
rig=s.objects[RIG]
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=rig
rig.select_set(True)
assert rig.select_get()
bpy.ops.object.mode_set(mode='POSE')
assert rig.mode=='POSE'
bpy.ops.object.mode_set(mode='OBJECT')
hierarchy={b.name:b.parent.name if b.parent else None for b in rig.data.bones}
assert hierarchy=={k:v[0] for k,v in skeleton().items()}
assert len(hierarchy)==35 and hierarchy['Root'] is None
assert all(b.length>0 for b in rig.data.bones)
weights={}
for n in a:
    o=s.objects[n]
    mods=[m for m in o.modifiers if m.type=='ARMATURE']
    if not mods:
        assert o.parent==rig and o.parent_type=='BONE' and o.parent_bone in hierarchy
        weights[n]=o.parent_bone
        continue
    assert len(mods)==1 and mods[0].object==rig
    indices={g.index for g in o.vertex_groups if g.name in hierarchy}
    w=[[g.weight for g in v.groups if g.group in indices] for v in o.data.vertices]
    assert all(abs(sum(row)-1)<1e-5 and min(row)>0 for row in w),n
    weights[n]=max(map(len,w))
print('PASS neutral',len(a),err,len(ma),len(ta),len(hierarchy),flush=True)
body=s.objects[BODY]
keys=body.data.shape_keys.key_blocks
assert list(keys.keys())==['Neutral']+LABELS
channels={o.name:list(o.data.shape_keys.key_blocks.keys()) for o in s.objects if o.type=='MESH' and o.data.shape_keys}
drivers=[d for k in bpy.data.shape_keys for d in k.animation_data.drivers]
assert len(drivers)==71 and all(d.is_valid and d.driver.is_valid and d.driver.is_simple_expression for d in drivers)
sizes={}
for k in keys[1:]:
    pts=buf(k.data,'co',3,np.float32).reshape(-1,3)
    diff=np.linalg.norm(pts-xyz(body.data),axis=1)
    sizes[k.name]=[int((diff>1e-7).sum()),round(1000*float(diff.max()),4)]
    assert sizes[k.name][0]>0
def world(n,dg):
    o=s.objects[n].evaluated_get(dg)
    A=np.asarray(o.matrix_world)
    return xyz(o.data)@A[:3,:3].T+A[:3,3]
def rigid(n):
    pb=rig.pose.bones[s.objects[n].parent_bone]
    A=np.array(pb.matrix@pb.bone.matrix_local.inverted())
    return q[n]@A[:3,:3].T+A[:3,3]
distances={}
maxmis=0.
for pose in POSES:
    apply(pose)
    dg=bpy.context.evaluated_depsgraph_get()
    for n,blocks in channels.items():
        for key in s.objects[n].data.shape_keys.key_blocks[1:]:
            assert abs(key.value-POSES[pose][1].get(key.name,0))<1e-5,(pose,n,key.name,key.value)
    for n in ('Iris.L','Iris.R','Pupil.L','Pupil.R','Catchlight.L','Catchlight.R','Eye insert.L','Eye insert.R',
              'Double curl.R','Double curl.R.001','Diamond.L'):
        delta=np.linalg.norm(world(n,dg)-rigid(n),axis=1).max()
        maxmis=max(maxmis,float(delta))
    delta=np.linalg.norm(world(BODY,dg)-q[BODY],axis=1)
    if pose in LABELS:assert delta.max()>.0001
    hand=(q[BODY][:,2]<.81)&(abs(q[BODY][:,0])>.21)
    distances[pose]=[round(float(delta.max())*1000,4),round(float(delta[hand].max())*1000,4)]
assert maxmis<1.e-6 and distances['Wrist'][1]>5
apply('Neutral')
results=dict(model_sha256=digest(new.read_bytes()),version=bpy.app.version_string,source_sha256=D04,
    original_meshes=len(a),mesh_data_sha256=packed(a),max_neutral_world_mm=round(err*1000,8),
    material_graphs=ma,shader_groups=ta,parent_map=hierarchy,bind_max_influences_or_parent=weights,
    key_names=channels,key_count=sum(map(len,channels.values())),drivers=len(drivers),key_vertex_count_and_max_mm=sizes,
    body_and_hand_max_motion_mm=distances,mark_and_eye_max_error_mm=round(1000*maxmis,8),external=[],actions=0)
with dest.open('x') as f:json.dump(results,f,ensure_ascii=False,indent=2,sort_keys=True)
print('PASS',len(channels),results['key_count'],len(drivers),'error mm',maxmis*1000,'wrist',distances['Wrist'])
