"""Measure lit-independent black masks produced by masks_003R.py."""
from pathlib import Path
import json,sys
import numpy as np
from scipy.ndimage import label
from PIL import Image
m={}
for path in sorted(Path(sys.argv[1]).glob('*.png')):
    a=np.asarray(Image.open(path))[:,:,0]<128
    y,x=np.where(a)
    ids,n=label(a,np.ones((3,3)))
    areas=sorted([int(n) for n in np.bincount(ids.ravel())[1:]],reverse=True)
    bg,_=label(~a)
    holes=sorted([int(n) for n in np.bincount(bg.ravel())[2:] if n>16],reverse=True)
    m[path.stem]=dict(components=areas[:5],islands_over_16px=sum(v>16 for v in areas[1:]),
                      margin_px=[int(x.min()),int(y.min()),int(a.shape[1]-1-x.max()),int(a.shape[0]-1-y.max())],
                      enclosed_negative_space_over_16px=holes)
print(m)
with Path(sys.argv[2]).open('x') as f:json.dump(m,f,indent=2)
