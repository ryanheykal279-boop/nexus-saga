"""Compare both original binaries in a separate read-only Blender process."""
from pathlib import Path
import bpy, sys, json, hashlib, numpy as np
root=Path(__file__).resolve().parents[1]
hashes={'002B':'13847a83a01948e4b04c8ba6b882a0a5e11bed9488512fab36b85ec671129952',
        '002C':'386495f38057d69aed77c053a53a12daa9e29b495ee96b213aa422d8b4d9323d'}
out=Path(sys.argv[-1])
assert not out.exists()

def data(items,field,n=1,dtype=np.int32):
    arr=np.empty(len(items)*n,dtype=dtype)
    items.foreach_get(field,arr)
    return arr.reshape(-1,n)

def measure(version):
    path=root/f'models/MARISA_001_blockout_v{version}.blend'
    assert hashlib.sha256(path.read_bytes()).hexdigest()==hashes[version]
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    studio={}
    topo={}
    meshes={}
    groups={}
    for o in scene.objects:
        if o.type in ('CAMERA','LIGHT'):
            studio[o.name]=([list(r) for r in o.matrix_world],o.data.type,
                o.data.ortho_scale if o.type=='CAMERA' else [o.data.energy,list(o.data.color),o.data.angle if o.data.type=='SUN' else o.data.size])
        if o.type!='MESH':continue
        me=o.data
        topo[o.name]=([list(r) for r in o.matrix_world],len(me.vertices),
            *(hashlib.sha256(d.tobytes()).hexdigest() for d in (
                data(me.edges,'vertices',2),data(me.loops,'vertex_index'),
                data(me.polygons,'loop_start'),data(me.polygons,'material_index'))))
        points=data(me.vertices,'co',3,np.float32).astype(float)*4
        meshes[o.name]=points
        if o.name.startswith('Marisa'):
            names=[g.name for g in o.vertex_groups]
            groups={n:[] for n in names}
            for v in me.vertices:
                for g in v.groups:groups[names[g.group]].append(v.index)
    body=meshes['Marisa • continuous anatomy']
    metrics={}
    for side in 'LR':
        pts=body[groups['Eye.'+side+'.Aperture']]
        camera='Face34' if side=='L' else 'Face34Left'
        right=np.array(studio[camera][0])[:3,0]
        pupil=meshes['Pupil.'+side]
        flick=meshes['Outer flick.'+side].reshape(-1,4,3)
        metrics[side]={
            'front_width_H':np.ptp(pts[:,0]),'front_height_H':np.ptp(pts[:,2]),
            'max_Z_H':pts[:,2].max(),'min_Z_H':pts[:,2].min(),
            'far_eye_width_H':np.ptp(pts@right),
            'pupil_Z_over_X':np.ptp(pupil[:,2])/np.ptp(pupil[:,0]),
            'max_flick_Z_thickness_H':np.ptp(flick[:,:,2],axis=1).max()}
    return meshes,topo,studio,groups,body,metrics

b,t,s,g,p,old=measure('002B')
c,u,l,h,q,new=measure('002C')
assert t==u and s==l and g==h
assert len(t)==34 and len(g['Eye.L.Aperture'])==58
for side in 'LR':
    for key in ['front_height_H','max_flick_Z_thickness_H','far_eye_width_H']:
        assert new[side][key]<old[side][key]
    assert abs(new[side]['pupil_Z_over_X']-old[side]['pupil_Z_over_X'])<.001
for name in b:
    if name.startswith(('Double curl','Diamond','Ear')):assert np.array_equal(b[name],c[name])
for k,ids in g.items():
    # 002B labels rings up to the chin and occiput as Neck. Only the
    # basal rings are wholly below the intended chin and nape regions.
    if (k.startswith('Mouth.') and k!='Mouth.Transition') or k.startswith(('Neck.base','Neck.-')):assert np.array_equal(p[ids],q[ids]),k
protected=p[:,2]<=5.49
assert np.array_equal(p[protected],q[protected])
def stats(m):
    d=np.linalg.norm(q[m]-p[m],axis=1)*250
    return {'max_mm':float(d.max()),'changed':int((d>0).sum())}
assert stats(p[:,2]<=5.50)['max_mm']<.001
transition=np.isin(np.arange(len(p)),g['Mouth.Transition'])
assert stats(transition)['max_mm']<.1
result={'throat_at_or_below_5_50H':stats(p[:,2]<=5.50),'mouth_transition':stats(transition),'hashes':hashes,'identical_indexed_meshes':len(t),'identical_cameras_and_lights':len(s),
        'same_vertices_at_or_below_5_49H':int(protected.sum()),'same_selection_groups':len(g),
        'same_lip_and_basal_neck_rings_and_ear_cheek_objects':True,'002B':old,'002C':new,
        'chin':stats((p[:,2]<5.63)&(p[:,1]<-.1)&(p[:,2]>5.5)),
        'nose':stats((p[:,2]<5.82)&(p[:,2]>5.72)&(p[:,1]<-.34)&(abs(p[:,0])<.06)),
        'back':stats((p[:,1]>.125)&(p[:,2]>5.64))}
print(result)
with out.open('x') as f:json.dump(result,f,indent=2,sort_keys=True)
