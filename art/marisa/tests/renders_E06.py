"""Check PNG integrity and framing. Optional exact pixel comparison after restore."""
from PIL import Image
from pathlib import Path
import json,hashlib,sys,numpy as np
folder=Path('review/E06')
names='idle_neutral idle_asymmetrical walk_contact run attack skill_cast dodge hit_reaction knockback death_fall shoulder_rotation elbow_max hip_knee_ankle thigh_tabard arms_close torso_head expression_extreme ik_reach ik_pole finger_curl'.split()
sizes={n:((960,600) if n=='death_fall' else (620,808)) for n in names}
sizes.update(poses_sheet=(1750,2090),face_sheet=(2020,1012),clip_sheet=(1820,2630))
assert {p.stem for p in folder.glob('*.png')}==sizes.keys()
def read(path):
    with Image.open(path) as im:im.verify()
    with Image.open(path) as im:
        assert im.mode=='RGB' and im.size==sizes[path.stem]
        return np.asarray(im,dtype=np.int16)
report={}
for n in sizes:
    path=folder/(n+'.png')
    a=read(path)
    assert np.ptp(a)>90
    record=dict(size=sizes[n],bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    if n in names and n!='finger_curl':
        y,x=np.where(np.max(abs(a-a[0,0]),axis=2)>16)
        w,h=sizes[n]
        record['margin_LTRB']=[int(x.min()),int(y.min()),int(w-1-x.max()),int(h-1-y.max())]
        assert min(record['margin_LTRB'])>8,(n,record)
    if n=='face_sheet':
        def patch(i):
            x,y=32+494*(i%4),102+429*(i//4)
            return a[y+112:y+201,x+88:x+391]
        assert np.mean(abs(patch(1)-patch(2)))>4.
        for i,j in [(4,5),(6,7)]:assert np.mean(abs(patch(i)-patch(j)))>2.
    report[n]=record
assert len({v['sha256'] for v in report.values()})==len(sizes)
if len(sys.argv)>2:
    copies=list(Path(sys.argv[2]).glob('*.png'))
    assert copies
    for p in copies:
        pixels=int(np.any(read(p)!=read(folder/p.name),axis=2).sum())
        print(p.name,'differing pixels',pixels)
        assert pixels==0
with Path(sys.argv[1]).open('x') as f:json.dump(report,f,indent=2,sort_keys=True)
print('PASS',len(report),'PNGs')
