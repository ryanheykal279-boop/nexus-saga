"""PNG integrity, crop, facial side and optional relocated render comparisons. Read pixels only."""
from PIL import Image
import numpy as np
import json,sys,hashlib
from pathlib import Path
root=Path('review/E05')
names='rig_neutral rig_front rig_side face_neutral smile blink_left blink_right jaw_open shoulder_test elbow_test knee_test hair_control_test clay_deformation wireframe_rig expression_sheet'.split()
sizes=[(864,1440)]*3+[(1056,876)]*5+[(1192,1120),(1056,1112),(1032,1216),(1160,944),(864,1440),(1152,1680),(1720,1712)]
assert sorted(p.stem for p in root.glob('*.png'))==sorted(names)
def pixels(p):
    with Image.open(p) as im:im.verify()
    with Image.open(p) as im:
        assert im.mode=='RGB'
        return np.asarray(im,dtype=np.int16)
result={}
neutral=pixels(root/'face_neutral.png')
for n,(w,h) in zip(names,sizes):
    p=root/(n+'.png')
    im=pixels(p)
    assert im.shape==(h,w,3) and np.ptp(im)>100
    entry=dict(dimensions=[w,h],bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    if n in ('rig_neutral','rig_front','rig_side','clay_deformation','wireframe_rig','hair_control_test','shoulder_test','knee_test'):
        y,x=np.where(np.max(abs(im-im[0,0]),axis=2)>10)
        margins=[int(x.min()),int(y.min()),int(w-1-x.max()),int(h-1-y.max())]
        entry['margins_LTRB']=margins
        if n in ('rig_neutral','rig_front','rig_side','clay_deformation','wireframe_rig'):
            assert min(margins)>0,(n,margins)
    if n in ('smile','blink_left','blink_right','jaw_open'):
        # Camera range .338 m, centre at Z=1.471. Eye and mouth patches exclude the bangs.
        diff=abs(im-neutral).max(axis=2)>24
        left,right=int(diff[366:494,582:765].sum()),int(diff[366:494,291:474].sum())
        mouth=int(diff[559:664,419:637].sum())
        entry['changed_px_L_R_mouth']=[left,right,mouth]
        if n=='blink_left':assert left>2500 and right<50
        elif n=='blink_right':assert right>2500 and left<50
        else:assert mouth>500
    result[n]=entry
    print(n,entry.get('margins_LTRB',entry.get('changed_px_L_R_mouth','')))
if len(sys.argv)>2:
    files=list(Path(sys.argv[2]).glob('*.png'))
    assert files
    for p in files:
        assert p.stem in result
        a=pixels(p)
        b=pixels(root/p.name)
        count=int((a!=b).any(axis=2).sum())
        print('Re-render',p.stem,'different pixels',count)
        assert count==0
with Path(sys.argv[1]).open('x') as f:json.dump(result,f,indent=2,sort_keys=True)
