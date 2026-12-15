"""Compare per-corner UVs despite potential vertex reordering."""
from pathlib import Path
import json
import numpy as np

def read(path):
    raw=path.read_bytes()
    n=int.from_bytes(raw[12:16],'little')
    doc=json.loads(raw[20:20+n])
    def view(i):
        v=doc['bufferViews'][i]
        start=28+n+v['byteOffset']
        return raw[start:start+v['byteLength']]
    def array(i):
        a=doc['accessors'][i]
        return np.frombuffer(view(a['bufferView']),{5123:'<u2',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
    p=doc['meshes'][0]['primitives'][0]
    idx=array(p['indices']).ravel()
    return doc['materials'],view(doc['images'][0]['bufferView']),{k:array(v)[idx] for k,v in p['attributes'].items()}

root=Path(__file__).resolve().parent
mat,palette,a=read(root.parent/'002/models/mechanic_low.glb')
new,image,b=read(root/'mechanic_low.glb')
assert mat==new and palette==image and np.array_equal(a['TEXCOORD_0'],b['TEXCOORD_0'])
delta=b['POSITION']-a['POSITION']
assert len(delta)==9714*3 and np.linalg.norm(delta,axis=1).max()<.0006
# Rest projection in metres, with reversed vertical axis.
assert np.allclose(b['TEXCOORD_1']-a['TEXCOORD_1'],delta[:,:2]/[.64,-1.44],atol=3e-7)
assert np.allclose(np.linalg.norm(b['NORMAL'],axis=1),1,atol=.001)
print('PASS material, palette, UV0, UV1 projection, unit normals')
