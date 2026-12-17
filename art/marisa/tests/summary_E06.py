"""Aggregate and verify independent BVH batches. Use only matching builds."""
import json,sys,hashlib,collections
from pathlib import Path
folder=Path(sys.argv[1])
def read(name):return json.loads((folder/(name+'.json')).read_text())
def write(name,data):
    with (folder/(name+'.json')).open('x') as f:json.dump(data,f,ensure_ascii=False,indent=1,sort_keys=True)
geom=read('geometry')
check=read('verify')
old=json.loads(Path('review/E05/geometry.json').read_text())
assert geom['sha256']==check['sha256'] and geom['version']=='4.3.2'
assert geom['totals']==old['totals']
assert geom['base_cages']==old['base_cages'] and not geom['self_pairs']
for n,v in old['checker'].items():
    assert all(v[k]==geom['checker'][n][k] for k in ('face_map','orientation','flips','uv_zero'))
assert len(geom['contacts'])==518 and geom['contacts'].keys()==old['contacts'].keys()
assert not geom['external']
poses=read('poses')
assert len(poses)==40
frames={}
for batch in 'abc':
    subset=read(batch)
    assert not (frames.keys()&subset.keys())
    frames.update(subset)
assert len(frames)==183
assert set(frames)=={k+'/'+str(i) for k,a in check['actions'].items() for i in range(1,a['samples']+1)}
def summary(rows):
    for n,v in rows.items():
        assert not (v['self_pairs'] or v['new'] or v['zero']),n
        assert v['triangles']==172294
        assert v['contacts']==518-len(v['lost'])
    a=[v['contacts'] for v in rows.values()]
    return dict(samples=len(rows),min_contacts=min(a),max_contacts=max(a),new_pairs=0,self_pairs=0,zero_area=0,
                lost_across_samples=sorted(set(k for v in rows.values() for k in v['lost'])))
cage=read('cage')
assert len(cage)==28 and not any(v['zero'] or v['body_self_pairs_below_neck'] for v in cage.values())
results=dict(sha256=geom['sha256'],poses=summary(poses),frames=summary(frames),cage=len(cage),
             actions={k:summary({n:v for n,v in frames.items() if n.startswith(k+'/')}) for k in check['actions']})
write('frames',frames)
write('summary',results)
print('PASS',results['sha256'])
for k,info in results['actions'].items():print(k,info['samples'],info['min_contacts'],info['max_contacts'])
