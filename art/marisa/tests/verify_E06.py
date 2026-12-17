"""Compare rest cages, evaluated world geometry and Blender node data, then test FK and all expressions."""
from pathlib import Path
import sys,json,hashlib,bpy,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src/E06'))
from motion import *
from build import SOURCE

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
assert bpy.app.version[:3]==(4,3,2)
def keys_hash():
    return {o.name:{k.name:digest(buf(k.data,'co',3,np.float32).tobytes()) for k in o.data.shape_keys.key_blocks}
            for o in bpy.context.scene.objects if o.type=='MESH' and o.data.shape_keys}
def bones():
    rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    return {b.name:[b.parent.name if b.parent else None,list(b.head_local),list(b.tail_local),b.use_connect,b.use_deform]
            for b in rig.data.bones}
old=Path('models/MARISA_001_E05_rig_v001.blend')
reference=Path('review/E06/reference.json')
if old.is_file():
    assert digest(old.read_bytes())==SOURCE
    a,p,ma,ta=read(old)
    ref={'sha256':SOURCE,'keys':keys_hash(),'bones':bones(),'mesh':packed(a),'materials':ma,'groups':ta}
    d04=Path('models/MARISA_001_D04_materials_v001.blend')
    assert digest(d04.read_bytes())=='2edda2408dc5c082dfbba29d75cd716bd9381ea9b93340d02b9253d534974da3'
    d,_,md,td=read(d04)
    assert ma==md and ta==td and packed(a)==packed(d)
    if not reference.exists():
        with reference.open('x') as f:json.dump(ref,f,indent=2,sort_keys=True,ensure_ascii=False)
    assert json.loads(reference.read_text())==ref
else:
    ref=json.loads(reference.read_text())
    assert ref['sha256']==SOURCE
b,q,mb,tb=read(new)
assert ref['mesh']==packed(b) and len(b)==236
assert mb==ref['materials'] and tb==ref['groups'] and len(mb)==28 and len(tb)==9
assert ref['keys']==keys_hash()
current=bones()
for n,v in ref['bones'].items():
    assert v[0]==current[n][0] and v[3:]==current[n][3:] and np.allclose(v[1:3],current[n][1:3],atol=1e-7),n
err=max(float(np.linalg.norm(q[n]-p[n],axis=1).max()) for n in p) if old.is_file() else None
if err is not None:assert err<1e-6,err
assert not list(bpy.utils.blend_paths(absolute=True)) and not bpy.data.libraries and not bpy.data.images
assert len(bpy.data.actions)==7 and len(bpy.data.armatures)==1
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
for side,_ in SIDES:
    for key in ('Index','Middle','Ring','Little','Thumb'):assert hierarchy[key+'_'+side]=='Hand_'+side
    for key in ('IK_Hand','IK_Foot','Pole_Elbow','Pole_Knee'):assert hierarchy[key+'_'+side]=='Root'
assert len(hierarchy)==53 and hierarchy['Root'] is None
assert all(b.length>0 for b in rig.data.bones)
weights={}
for n in b:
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
print('PASS neutral',len(b),err,len(mb),len(tb),len(hierarchy),flush=True)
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
assert s.render.fps==20 and s.render.fps_base==1 and (not rig.animation_data or not rig.animation_data.action)
assert all(rig[k]==0 for k in LABELS+['Look_X','Look_Z'])
assert len(channels)==15 and sum(map(len,channels.values()))==86
baseverts=sum(len(o.data.vertices) for o in s.objects if o.type=='MESH')
basetris=sum(len(o.data.loop_triangles) for o in s.objects if o.type=='MESH')
assert all(not o.data.copy().validate(clean_customdata=False) for o in s.objects if o.type=='MESH')
ik={}
for pose in ('IK_rest','IK_reach','IK_pole','IK_mix','Neutral'):
    apply(pose)
    ik[pose]={}
    for side,_ in SIDES:
        for limb,tip,pole in CHAINS:
            pb=rig.pose.bones['Lower'+limb+'_'+side]
            c=pb.constraints[0]
            assert c.type=='IK' and not c.use_stretch and c.chain_count==2
            assert c.subtarget=='IK_'+tip+'_'+side and c.pole_subtarget=='Pole_'+pole+'_'+side
            assert c.influence==(.5 if pose=='IK_mix' else 0 if pose=='Neutral' else 1)
            target=rig.pose.bones[c.subtarget].head
            gap=1000*(pb.tail-target).length
            drift=1000*(pb.head-pb.bone.head_local).length
            if pose!='IK_mix':assert gap<.01,(pose,gap)
            if pose in ('IK_rest','Neutral'):assert drift<.003
            else:assert drift>10
            ik[pose][pb.name]={'target_error_mm':round(gap,6),'joint_mm':[v*1000 for v in pb.head],'offset_mm':drift}
poles={}
for n,row in ik['IK_pole'].items():
    poles[n]=float(np.linalg.norm(np.subtract(row['joint_mm'],ik['IK_reach'][n]['joint_mm'])))
    assert poles[n]>5
motions={}
gaze={}
marks=0.
for pose in STATIC:
    apply(pose)
    dg=bpy.context.evaluated_depsgraph_get()
    if pose in LABELS:assert abs(keys[pose].value-1)<1e-5
    for n in ('Double curl.R','Double curl.R.001','Diamond.L','Eye insert.L','Eye insert.R'):
        marks=max(marks,float(np.linalg.norm(world(n,dg)-rigid(n),axis=1).max()))
    diff=np.linalg.norm(world(BODY,dg)-q[BODY],axis=1)
    motions[pose]=round(1000*float(diff.max()),4)
    if pose in LABELS:assert diff.max()>.0001
    if pose.startswith('Look_') or pose in ('Thinking','Determined'):
        eyes={}
        for side,_ in SIDES:
            n='Pupil.'+side
            delta=(world(n,dg)-rigid(n))[:,[0,2]]*1000
            assert np.ptp(delta,axis=0).max()<.001
            eyes[side]=delta.mean(0).tolist()
        assert np.linalg.norm(np.subtract(*eyes.values()))<.001
        gaze[pose]=eyes
assert marks<1e-6 and motions['Digits']>4 and motions['Elbow']>300
for name,dx,dz in [('left',3.8,0),('right',-3.8,0),('up',0,1.9),('down',0,-1.9)]:
    assert np.allclose(gaze['Look_'+name]['L'],[dx,dz],atol=.001)
assert gaze['Thinking']['L'][0]>2 and abs(gaze['Determined']['L'][0])<.001
actions={}
for clip,N in CLIPS.items():
    a=bpy.data.actions['E06_'+clip]
    assert tuple(a.frame_range)==(1,N+1) and a.use_fake_user
    assert all(len(c.keyframe_points)==N+1 and c.is_valid for c in a.fcurves)
    change=max(abs(c.evaluate(i)-c.evaluate(1)) for c in a.fcurves for i in range(1,N+2))
    assert change>.02
    if clip in CYCLIC:assert max(abs(c.evaluate(1)-c.evaluate(N+1)) for c in a.fcurves)<1e-5
    actions[clip]=dict(seconds=N/20,samples=N+1,curves=len(a.fcurves),loop=clip in CYCLIC)
    apply(clip+'/1')
    assert rig.animation_data.action==a
    assert all(c.is_valid for c in a.fcurves)
apply('Neutral')
results=dict(sha256=digest(new.read_bytes()),version=bpy.app.version_string,source_sha256=SOURCE,
    mesh_count=len(b),base_vertices=baseverts,base_triangles=basetris,world_neutral_max_m=err,materials=len(mb),groups=len(tb),
    bones=hierarchy,bind=weights,keys=sum(map(len,channels.values())),shape_drivers=len(drivers),delta_sizes=sizes,
    body_max_mm=motions,marks_and_sclera_error_mm=marks*1000,pupil_XZ_mm=gaze,external=[],actions=actions,
    pole_offset_mm=poles,IK=ik)
with dest.open('x') as f:json.dump(results,f,ensure_ascii=False,indent=2,sort_keys=True)
print('PASS',len(channels),results['keys'],len(drivers),baseverts,basetris,'marks',marks*1000,'pole',poles)
