"""Blender 4.3.2 --background --factory-startup --python-exit-code 1 -P export_corrected.py"""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib, json, shutil, runpy, sys
import bpy
import numpy as np

root = Path(__file__).resolve().parent
baseline = root.parents[1] / '0035'
sources = {
    'low': ('e36baca0c01e312b520c9d6f65e7b7a6834af87fc20a88ceca589f56e09eaca9', 9714),
    'showcase': ('aa96f7a4b3431647e286e2d1831c618d04d91d1be53478e2f368eba4180ab03d', 78113),
}

def check(old, new, tier):
    def unpack(path):
        raw = path.read_bytes()
        length = int.from_bytes(raw[12:16], 'little')
        doc = json.loads(raw[20:20+length])
        buf = memoryview(raw)[28+length:]
        def view(index):
            v = doc['bufferViews'][index]
            start = v['byteOffset']
            return buf[start:start+v['byteLength']]
        def array(index):
            a = doc['accessors'][index]
            dtype = {5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
            return np.frombuffer(view(a['bufferView']),dtype).reshape(a['count'],-1)
        mesh = doc['meshes'][0]
        prim = mesh['primitives'][0]
        ix = array(prim['indices']).ravel()
        attrs = {k:array(v)[ix] for k,v in prim['attributes'].items()}
        for name,target in zip(mesh.get('extras',{}).get('targetNames',[]),prim.get('targets',[])):
            attrs[name] = array(target['POSITION'])[ix]
        return doc['materials'],view(doc['images'][0]['bufferView']),attrs
    mat,palette,a = unpack(old)
    current,swatches,b = unpack(new)
    assert mat == current and palette == swatches and a.keys() == b.keys()
    moved = np.any(a['POSITION'] != b['POSITION'],axis=1)
    assert moved.any() and np.linalg.norm(a['POSITION']-b['POSITION'],axis=1).max() < .00117
    for key in b.keys()-{'POSITION','NORMAL','TEXCOORD_1'}:
        assert np.array_equal(a[key],b[key]), key
    # UV1 is position-projected. Only displaced corners can change.
    assert np.array_equal(a['TEXCOORD_1'][~moved],b['TEXCOORD_1'][~moved])
    print(tier,'changed corners',int(moved.sum()),'palette, UV0 and morph deltas identical')

with TemporaryDirectory() as tmp:
    stage = Path(tmp)
    (stage/'mechanic').mkdir()
    models = stage/'mobile'/'models'
    models.mkdir(parents=True)
    shutil.copyfile(baseline/'export.py',stage/'export.py')
    sys.argv.append(tmp)
    for tier,(digest,count) in sources.items():
        src = root.parent/'mechanic'/(tier+'.blend')
        assert hashlib.sha256(src.read_bytes()).hexdigest() == digest
        copy = stage/'mechanic'/src.name
        shutil.copyfile(src,copy)
        copy.with_suffix('.json').write_text(json.dumps(dict(sha256=digest,triangles=count)))
        bpy.ops.wm.open_mainfile(filepath=str(copy),use_scripts=False)
        runpy.run_path(str(stage/'export.py'))
        glb = models/('mechanic_'+tier+'.glb')
        check(baseline/'mobile'/'models'/glb.name,glb,tier)
    assert (stage/'mobile/face.png').read_bytes() == (baseline/'mobile/face.png').read_bytes()
    for glb in models.glob('*.glb'):
        shutil.copyfile(glb,root/'models'/glb.name)
