"""Cross sections and geometric invariants, not an artistic similarity score."""
from pathlib import Path
import sys, json, hashlib, bpy
import numpy as np
root=Path(__file__).resolve().parents[1]
old=root/'models/002/MARISA_001_blockout_v001.blend'
assert hashlib.sha256(old.read_bytes()).hexdigest()=='10c4a27ccc7b3a5f492951e73258e1a9bdeac4603517cf65959803a584526084'
anatomy=bpy.data.objects['Marisa • continuous anatomy']
def verts(o):
    return np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])*4.
v=verts(anatomy)
anatomy.data.calc_loop_triangles()
f=np.array([tuple(t.vertices) for t in anatomy.data.loop_triangles])
def section(z,limit):
    a=v[f.ravel()];b=v[np.roll(f,1,axis=1).ravel()]
    m=(a[:,2]<z)&(b[:,2]>=z);ab=b[m]-a[m]
    pts=a[m]+ab*((z-a[m,2])/ab[:,2])[:,None]
    return round(float(np.ptp(pts[np.abs(pts[:,0])<limit,0])),5)
oldwidths=json.loads((root/'review/002/sections.json').read_text())['widths_H']
widths=[[n,z,w,section(z,{'waist excluding arms':.64,'hips excluding arms':.78}.get(n,1))] for n,z,w in oldwidths]
assert all(w==new for _,_,w,new in widths[2:])
def span(name):
    group=anatomy.vertex_groups[name]
    pts=v[[i.index for i in anatomy.data.vertices if any(g.group==group.index for g in i.groups)]]
    return {'min_H':pts.min(0).tolist(),'max_H':pts.max(0).tolist(),'count':len(pts)}
regions={g:span(g) for g in ['Eye.L.Aperture','Eye.R.Aperture','Mouth.Line','Neck.base','Neck.-0.027']}
eyes=[regions['Eye.'+side+'.Aperture'] for side in 'RL']
assert eyes[0]['max_H'][0]<0<eyes[1]['min_H'][0]
for side in 'RL':
    pupil=verts(bpy.data.objects['Pupil.'+side])
    assert np.ptp(pupil[:,2])>1.5*np.ptp(pupil[:,0])
cams={o.name:[list(o.location),list(o.rotation_euler),o.data.ortho_scale] for o in bpy.context.scene.objects if o.type=='CAMERA'}
with bpy.data.libraries.load(str(old),link=False) as (a,b):
    b.objects=[k for k in a.objects if k.startswith('BODY') or k in cams]
source=verts(next(o for o in b.objects if o.name.startswith('BODY')))
def low(v):return v[v[:,2]<5.34]
assert np.array_equal(low(source),low(v))
equal=[]
for o in b.objects:
    if o.type=='CAMERA':
        name=o.name.split('.')[0]
        assert cams[name]==[list(o.location),list(o.rotation_euler),o.data.ortho_scale]
        equal.append(name)
assert len(equal)==8
result=dict(sections_label_z_A02_002B_H=widths,landmarks=regions,unchanged_vertices_below_5_34H=len(low(v)),unchanged_cameras=sorted(equal))
print(result)
with Path(sys.argv[-1]).open('x') as out:json.dump(result,out,indent=2)
