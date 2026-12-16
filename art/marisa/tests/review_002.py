"""Verify 002 captures, bounds, identity sides and scene provenance without altering images."""
from pathlib import Path
from hashlib import sha256
import numpy as np
from PIL import Image
import sys,json
D=Path('review/002')
G=json.loads((D/'geometry.json').read_text())
assert G['sha256']==sha256(Path('models/002/MARISA_001_blockout_v001.blend').read_bytes()).hexdigest()
assert not G['external'] and abs(G['summary']['ratio']-6.5)<.01
A=json.loads((D/'sections.json').read_text())
assert not A['marker_self_pairs']
allowed=[('BODY','HEAD'),('HEAD','Ear • helix R'),('HEAD','Ear • helix L'),('Wing.R','Lash.R.001'),('Wing.L','Lash.L.001'),('Double curl.R','Double curl.R.001')]
assert all((a,b) in allowed or (b,a) in allowed for a,b,n in A['contacts'])
print('Study SHA-256 matches reopened model, 6.5H within 0.01H. All contacts listed.')
face=['Face','Face34','Profile','Clay']
allviews=face if '--heads' in sys.argv else face+['Front','ThreeQuarter','Right','Left','Back','Silhouette','Wire']
seen=set()
for name in allviews:
 p=D/'renders'/(name+'.png')
 with Image.open(p) as im:
    assert im.format=='PNG'
    im.verify()
 with Image.open(p) as im:
    expected=(1120,1120) if name in face else ((1200,2100) if name=='Wire' else (864,1512))
    assert im.size==expected,(name,im.size)
    rgb=np.asarray(im,dtype=np.int16)[:,:,:3]
 h,w=rgb.shape[:2]
 assert rgb.std()>10 and np.isfinite(rgb).all()
 digest=sha256(p.read_bytes()).hexdigest()
 assert digest not in seen;seen.add(digest)
 print(name,w,h,digest)
 if name in face:
    if name=='Face':
        # Chest-up framing. Vertical cheek band below the eye aperture.
        r,g,b=rgb[681:777].transpose(2,0,1)
        left=((b-r>30)&(r-g>17))[:,:w//2].sum()
        right=((r-b>25)&(r-g>50))[:,w//2:].sum()
        assert left>300 and right>300,(left,right)
        print('Front violet and magenta pixels in expected cheek regions',left,right)
    continue
 mask=np.max(np.abs(rgb-rgb[0,0,:]),axis=2)>40
 if name=='Silhouette':mask=rgb.mean(axis=2)<128
 ys,xs=np.where(mask)
 assert xs.min()>1 and xs.max()<w-2 and ys.min()>1 and ys.max()<h-2
 assert .88<(1+ys.max()-ys.min())/h<.92
 print('Bounds',xs.min(),ys.min(),xs.max(),ys.max())
 if name=='Silhouette':
    from scipy.ndimage import label
    n=label(mask)[1]
    assert n==1
    print('one connected front silhouette')
print('PASS',len(seen),'distinct checksummed Blender renders')
