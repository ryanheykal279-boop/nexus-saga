"""E06 to standard binary glTF 2.0. Blender 4.3.2, background, autoexec off.
Read the evaluated Mask and retain every visible vertex's armature influences.
Never save Blender or require addons. All changes below are process-local.
"""
import bpy, json, struct, hashlib, sys, re
from pathlib import Path
from mathutils import Matrix
import numpy as np
source=Path(bpy.data.filepath)
assert hashlib.sha256(source.read_bytes()).hexdigest()=='5976161bbe1f4cd195404f5096702f18d02e69bd5de08ee87511c6d38d692072'
dest=Path(sys.argv[-1])
assert not dest.exists()
s=bpy.context.scene
r=s.objects['MARISA_001 • E06']
bones=list(r.data.bones)
names=[b.name for b in bones]
objects=sorted([o for o in s.objects if o.type=='MESH'],key=lambda o:o.name)
assert len(objects)==236 and len(bones)==53 and not bpy.data.images
clips={'Idle':'Idle','Walk':'Walk','Run':'Run','Attack':'BasicAttack','SkillCast1':'SkillCast1','Hit':'HitReaction','Fall':'DeathFall'}
keys={o.name:list(o.data.shape_keys.key_blocks.keys())[1:] for o in objects if o.data.shape_keys}
eyes=[o.name for o in objects if o.parent_bone.startswith('Eye_') and not o.name.startswith('Eye insert')]
assert len(eyes)==12
for n in eyes:keys[n]=['LookLeft','LookRight','LookUp','LookDown']
G=dict(asset=dict(version='2.0',generator='NEOFRAME • E07'),scene=0,scenes=[dict(name='Marisa',nodes=[0])],
       accessors=[],bufferViews=[],skins=[],nodes=[],meshes=[],materials=[],animations=[])
raw=bytearray()
def add(a,form='VEC3',kind=5126,bounds=False):
    a=np.ascontiguousarray(a,{5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[kind])
    assert len(a)>0 and np.isfinite(a).all()
    while len(raw)%4:raw.append(0)
    entry=dict(bufferView=len(G['bufferViews']),componentType=kind,count=len(a),type=form)
    if bounds:
        entry.update(min=np.atleast_1d(a.min(axis=0)).tolist(),max=np.atleast_1d(a.max(axis=0)).tolist())
    G['bufferViews'].append(dict(buffer=0,byteOffset=len(raw),byteLength=a.nbytes))
    raw.extend(a.tobytes())
    G['accessors'].append(entry)
    return len(G['accessors'])-1
def read(items,k,size,d=np.float32):
    a=np.empty(size*len(items),d)
    items.foreach_get(k,a)
    return a.reshape(-1,size)
C=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))
def trs(b):
    m=b.matrix if isinstance(b,bpy.types.PoseBone) else b.matrix_local
    if b.parent:
        up=b.parent.matrix if isinstance(b,bpy.types.PoseBone) else b.parent.matrix_local
        m=up.inverted()@m
    else:m=C@m
    q=m.to_quaternion().normalized()
    return list(m.translation),[q.x,q.y,q.z,q.w]
for b in bones:
    p,q=trs(b)
    node=dict(name=b.name,translation=p,rotation=q)
    if b.children:node['children']=[names.index(v.name) for v in b.children]
    G['nodes'].append(node)
assert names[0]=='Root'
ibm=[np.array((C@b.matrix_local).inverted()).T.ravel() for b in bones]
G['skins'].append(dict(joints=list(range(len(bones))),skeleton=0,inverseBindMatrices=add(ibm,'MAT4'),name='E06'))
palette={}
for i,m in enumerate(bpy.data.materials):
    node=next(v for v in m.node_tree.nodes if v.type=='GROUP')
    pars={v.name:list(v.default_value) if v.type=='RGBA' else v.default_value for v in node.inputs}
    family=int(node.node_tree.name.split('•')[1].strip()[:2])
    code='D04_%02d'%i
    palette[code]=dict(title=m.name,family=family,inputs=pars)
    pbr=dict(baseColorFactor=pars['Base'],metallicFactor=.56 if family==6 else 0.,roughnessFactor=.32 if family==6 else .86)
    G['materials'].append(dict(name=code,doubleSided=True,pbrMetallicRoughness=pbr,extras=palette[code]))
assert len(palette)==28
# Bake solved local transforms and evaluated driver values before isolating morphs.
samples={}
r.animation_data_create()
for action,label in clips.items():
    a=bpy.data.actions['E06_'+action]
    r.animation_data.action=a
    data=[]
    for frame in range(1,int(a.frame_end)+1):
        s.frame_set(frame)
        dg=bpy.context.evaluated_depsgraph_get()
        er=r.evaluated_get(dg)
        pose=[trs(er.pose.bones[k]) for k in names]
        controls={n:[s.objects[n].data.shape_keys.key_blocks[k].value for k in kk] for n,kk in keys.items() if n not in eyes}
        # GN outputs are translations in local metres after the combined blink/diagonal guard.
        gn=bpy.data.node_groups['E06 • Gaze on fitted orbit']
        xy={v.label:v.outputs[0].default_value for v in gn.nodes if v.bl_idname=='ShaderNodeValue'}
        x,z=xy['Look_X']/.0038,xy['Look_Z']/.0019
        for n in eyes:controls[n]=[max(0,x),max(0,-x),max(0,z),max(0,-z)]
        data.append((pose,controls))
    samples[label]=data
    print('sampled',label,len(data),flush=True)
assert max(row[1]['Pupil.L'][2] for row in samples['SkillCast1'])>.4
assert max(row[1]['Marisa • continuous anatomy'][10] for row in samples['Idle'])>.99
r.animation_data.action=None
for pb in r.pose.bones:pb.matrix_basis=Matrix.Identity(4)
for k in r.keys():
    if isinstance(r[k],float):r[k]=0.
r.update_tag()
s.frame_set(1)
for k in bpy.data.shape_keys:
    for f in k.animation_data.drivers:f.mute=True
    for b in k.key_blocks[1:]:b.value=0.
# Keep the E05 skin mask. Bind the rest-space geometry only once.
for o in objects:
    for m in o.modifiers:
        if m.type=='ARMATURE' or m.name=='E05 • rest space':m.show_viewport=False
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
def arrays(o):
    ev=o.evaluated_get(dg)
    m=ev.data
    mat=np.array(C@ev.matrix_world)
    p=read(m.vertices,'co',3)@mat[:3,:3].T+mat[:3,3]
    normals=read(m.corner_normals,'vector',3)@mat[:3,:3].T
    return m,p,normals
# Isolate each E05 relative key, keeping masked vertex order and split normals.
deltas={n:{} for n in keys}
for n,labels in keys.items():
    o=s.objects[n]
    _,p,norm=arrays(o)
    for i,k in enumerate(labels):
        if n in eyes:
            r['Look_X']=float([1,-1,0,0][i])
            r['Look_Z']=float([0,0,1,-1][i])
            r.update_tag()
        else:o.data.shape_keys.key_blocks[k].value=1.
        bpy.context.view_layer.update()
        _,q,new=arrays(o)
        deltas[n][k]=(q-p,new-norm)
        assert np.abs(q-p).max()>1e-8,(n,k)
        if n in eyes:
            r['Look_X']=r['Look_Z']=0.
            r.update_tag()
        else:o.data.shape_keys.key_blocks[k].value=0.
        bpy.context.view_layer.update()
mesh_nodes={}
vertices=triangles=maximum=0
for idx,o in enumerate(objects):
    m,p,norm=arrays(o)
    m.calc_loop_triangles()
    n=o.name
    group={g.index:names.index(g.name) for g in o.vertex_groups if g.name in names}
    if any(x.type=='ARMATURE' for x in o.modifiers):
        weights=[sorted([(g.weight,group[g.group]) for g in v.groups if g.group in group and g.weight>0],reverse=True) for v in m.vertices]
    else:weights=[[(1.,names.index(o.parent_bone))]]*len(p)
    count=max(map(len,weights))
    maximum=max(maximum,count)
    assert count<=8 and all(abs(sum(w for w,b in row)-1)<1e-5 for row in weights)
    jw=np.zeros((len(p),8 if count>4 else 4,2))
    for j,row in enumerate(weights):jw[j,:len(row)]=row
    jw[:,:,0]/=jw[:,:,0].sum(axis=1)[:,None]
    # Keep UV seams and distinct polygon normals. UV2 encodes the rest-space face mask.
    uv=read(m.uv_layers.active.data,'uv',2) if m.uv_layers.active else np.zeros((len(m.loops),2))
    uv[:,1]=1-uv[:,1]
    vert=read(m.loops,'vertex_index',1,np.int32).ravel()
    tri=read(m.loop_triangles,'loops',3,np.int32)
    mats=read(m.loop_triangles,'material_index',1,np.int32).ravel()
    triangles+=len(tri)
    primitives=[]
    for mi in sorted(set(mats)):
        loops=tri[mats==mi].ravel()
        # Reuse a vertex only if its normals, UV and source point agree.
        data=np.column_stack((vert[loops],norm[loops],uv[loops]))
        _,first,indices=np.unique(data,axis=0,return_index=True,return_inverse=True)
        li=loops[first]
        vi=vert[li]
        vertices+=len(vi)
        attr=dict(POSITION=add(p[vi],bounds=True),NORMAL=add(norm[li]),TEXCOORD_0=add(uv[li],'VEC2'),
                  TEXCOORD_1=add(p[vi,:2],'VEC2'))
        for j in range(jw.shape[1]//4):
            part=jw[vi,4*j:4*j+4]
            attr['JOINTS_'+str(j)]=add(part[:,:,1],'VEC4',5121)
            attr['WEIGHTS_'+str(j)]=add(part[:,:,0],'VEC4')
        prim=dict(attributes=attr,indices=add(indices.ravel(),'SCALAR',5123 if len(vi)<65535 else 5125),
                  material=bpy.data.materials.find(m.materials[mi].name))
        if n in keys:
            prim['targets']=[dict(POSITION=add(dp[vi],bounds=True),NORMAL=add(dn[li])) for dp,dn in deltas[n].values()]
        # glTF buffer targets are explicit, including morph delta streams.
        for attributes in [attr]+prim.get('targets',[]):
            for accessor in attributes.values():
                G['bufferViews'][G['accessors'][accessor]['bufferView']]['target']=34962
        G['bufferViews'][G['accessors'][prim['indices']]['bufferView']]['target']=34963
        primitives.append(prim)
    code='Part%03d_'%idx+re.sub('[^a-zA-Z0-9]+','_',n).strip('_')
    mesh=dict(name=code,primitives=primitives,extras={'source':n})
    if n in keys:
        mesh['weights']=[0.]*len(keys[n])
        mesh['extras']['targetNames']=keys[n]
    mesh_nodes[n]=len(G['nodes'])
    G['scenes'][0]['nodes'].append(len(G['nodes']))
    G['nodes'].append(dict(name=code,mesh=len(G['meshes']),skin=0))
    G['meshes'].append(mesh)
assert triangles==172294 and len(mesh_nodes)==236
for label,rows in samples.items():
    anim=dict(name=label,samplers=[],channels=[])
    time=add(np.arange(len(rows))/20,'SCALAR',bounds=True)
    def track(node,path,values,form):
        anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=node,path=path)))
        anim['samplers'].append(dict(input=time,output=add(values,form),interpolation='LINEAR'))
    for i,b in enumerate(bones):
        vals=np.array([item[0][i][1] for item in rows])
        for j in range(1,len(vals)):
            if vals[j]@vals[j-1]<0:vals[j]*=-1
        track(i,'rotation',vals,'VEC4')
        if i==0:track(i,'translation',[item[0][i][0] for item in rows],'VEC3')
    for n in keys:track(mesh_nodes[n],'weights',np.array([row[1][n] for row in rows]).ravel(),'SCALAR')
    G['animations'].append(anim)
G['buffers']=[dict(byteLength=len(raw))]
def chunk(kind,b,pad=b'\0'):
    b+=pad*((-len(b))%4)
    return struct.pack('<I4s',len(b),kind)+b
out=chunk(b'JSON',json.dumps(G,separators=(',',':'),allow_nan=False).encode(),b' ')+chunk(b'BIN\0',raw)
with dest.open('xb') as f:f.write(struct.pack('<4sII',b'glTF',2,12+len(out))+out)
with dest.with_suffix('.json').open('x') as f:json.dump(palette,f,indent=2,ensure_ascii=False)
print('GLB',vertices,triangles,'max influences',maximum,dest.stat().st_size)
