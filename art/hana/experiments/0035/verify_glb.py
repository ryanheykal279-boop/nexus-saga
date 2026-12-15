"""Independent container/attribute checks for the eight shipping candidates."""
import json,struct,hashlib
import numpy as np
from pathlib import Path
root=Path(__file__).resolve().parent
rows={}
for f in sorted((root/'mobile/models').glob('*.glb')):
    raw=f.read_bytes()
    magic,ver,size,n,fmt=struct.unpack_from('<4s4I',raw)
    assert (magic,ver,size,fmt)==(b'glTF',2,len(raw),0x4e4f534a)
    doc=json.loads(raw[20:20+n])
    length,tag=struct.unpack_from('<I4s',raw,20+n)
    buf=raw[28+n:]
    assert tag==b'BIN\0' and len(buf)==length and length-doc['buffers'][0]['byteLength'] in range(4)
    def view(index):
        x=doc['bufferViews'][index]
        assert x['byteOffset']%4==0 and x['byteOffset']+x['byteLength']<=len(buf)
        return buf[x['byteOffset']:][:x['byteLength']]
    def read(i):
        x=doc['accessors'][i]
        v=np.frombuffer(view(x['bufferView']),{5126:'<f4',5123:'<u2',5125:'<u4'}[x['componentType']])
        assert np.isfinite(v).all()
        return v.reshape(x['count'],{'VEC3':3,'VEC2':2,'SCALAR':1}[x['type']])
    hero,tier=f.stem.split('_')
    source=json.loads((root/hero/(tier+'.json')).read_text())
    assert len(doc['meshes'])==len(doc['materials'])==len(doc['meshes'][0]['primitives'])==1
    m=doc['meshes'][0]
    p=m['primitives'][0]
    attrs={k:read(v) for k,v in p['attributes'].items()}
    pos=attrs['POSITION']
    assert all(len(v)==len(pos) for v in attrs.values())
    assert 1.6<np.ptp(pos[:,1])<1.8
    assert np.allclose(np.linalg.norm(attrs['NORMAL'],axis=1),1,atol=.002)
    assert np.allclose((attrs['TEXCOORD_0']*[16,32])%1,.5)
    ix=read(p['indices']).reshape(-1,3)
    assert ix.max()<len(pos) and len(ix)==source['triangles']
    for target in p.get('targets',[]):
        a=read(target['POSITION'])
        assert len(a)==len(pos) and np.any(a)
    assert m.get('extras',{}).get('targetNames',[])==next(iter(source['keys'].values()),[None])[1:]
    assert view(doc['images'][0]['bufferView']).startswith(b'\x89PNG')
    rows[f.stem]=dict(vertices=len(pos),triangles=len(ix),surfaces=1,materials=1,
         keys=len(p.get('targets',[])),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
assert len(rows)==8
print(json.dumps(rows,indent=2))
