"""Inspect the saved PNGs without touching any pixels. Requires Pillow, NumPy, SciPy."""
from pathlib import Path
import sys,hashlib,json
from PIL import Image
import numpy as np
from scipy.ndimage import label
d=Path('review/003R')
views='front three_quarter_right three_quarter_left side_right side_left back face_hair_hat costume_detail clay silhouette wireframe'.split()
report={}
for n in views:
    p=d/(n+'.png')
    with Image.open(p) as im:im.verify()
    with Image.open(p) as im:
        a=np.asarray(im,dtype=np.int16)
        w,h=im.size
    assert a.shape==(h,w,3)
    assert np.ptp(a)>90
    entry=dict(size=[w,h],sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    if n not in ('face_hair_hat','costume_detail'):
        mask=(np.abs(a-a[0,0]).max(2)>8) if n!='silhouette' else (a[:,:,0]<128)
        lab,num=label(mask,np.ones((3,3)))
        mass=np.bincount(lab.ravel())[1:]
        y,x=np.where(mask)
        entry['margin_LTRB']=[int(x.min()),int(y.min()),int(w-x.max()-1),int(h-y.max()-1)]
        entry['components_over_16px']=int((mass>16).sum())
        entry['foreground_px']=int(mask.sum())
        assert min(entry['margin_LTRB'])>0
        if n=='silhouette':
            white,num=label(~mask)
            closed=np.bincount(white.ravel())[2:]
            entry['interior_holes_px']=sorted([int(v) for v in closed if v>16],reverse=True)
    report[n]=entry
    print(n,entry.get('margin_LTRB'),entry.get('components_over_16px'),entry.get('interior_holes_px',''))
with Path(sys.argv[-1]).open('x') as f:json.dump(report,f,indent=2)
