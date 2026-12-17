"""Read back 002C, D03R and 003R without saving. Compare only like-for-like geometry."""
import bpy,sys,json,hashlib
from pathlib import Path
import numpy as np

def digest(a):
    return hashlib.sha256(a).hexdigest()
def data(seq,key,width,typ=np.float32):
    arr=np.empty(len(seq)*width,dtype=typ)
    seq.foreach_get(key,arr)
    return arr.tobytes()
def compare(path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    face={}
    checks={}
    sides={}
    mats={}
    for o in s.objects:
        if o.type!='MESH':continue
        m=o.data
        slots=tuple((k.name,tuple(k.diffuse_color),k.use_nodes) for k in m.materials)
        mats[o.name]=slots
        if o.users_collection[0].name[:2]<'10':
            face[o.name]=digest(data(m.vertices,'co',3)+data(m.loops,'vertex_index',1,np.int32)+
                                data(m.polygons,'material_index',1,np.int32)+np.array(o.matrix_world).tobytes())
        if o.name in ('Head pad','Horn • check L','Puff.L','Puff.R','Trousers.L','Hip skirt.R'):
            uvs=data(m.uv_layers.active.data,'uv',2)
            colours=data(m.polygons,'material_index',1,np.int32)
            # The old dome ended with a 72-sided hole after its last row of quads.
            if o.name=='Head pad':
                assert len(m.polygons) in (1440,1512)
                assert all(len(f.vertices)==4 for f in m.polygons[:1440])
                assert all(len(f.vertices)==3 for f in m.polygons[1440:])
                colours=colours[:1440*4]
                uvs=uvs[:1440*4*8]
            checks[o.name]=digest(colours+uvs)
        if o.name.startswith(('Horn •','Trousers.')):
            sides[o.name]=[sum(v.co.x for v in m.vertices)/len(m.vertices),[k.name for k in m.materials]]
    return face,checks,sides,mats

root=Path('models')
ca,_,_,_=compare(root/'MARISA_001_blockout_v002C.blend')
da,dc,ds,dm=compare(root/'MARISA_001_D03R.blend')
ra,rc,rs,rm=compare(root/'MARISA_001_D03R_clean.blend')
result=dict(unchanged_002C=ca==da==ra,unchanged_D03R_slots=dm==rm,source_uv=dc,original_region_uv=rc,
            clean_sides=rs,original_sides=ds,base_objects=len(ca),changed_face=[n for n in ra if ca.get(n)!=ra[n]])
for n,(cx,mats) in rs.items():
    left=n.endswith('L')
    assert (cx>0)==left and ('003 / Cream' in mats)==left
print(result)
with Path(sys.argv[-1]).open('x') as f:json.dump(result,f,indent=2,sort_keys=True)
