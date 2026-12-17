"""Run from art/marisa. Read original Cycles outputs, including the face side-tests."""
from pathlib import Path
from hashlib import sha256
import numpy as np
from PIL import Image
from scipy.ndimage import label
import sys,json
D=Path('review/002B')
G=json.loads((D/'geometry.json').read_text())
assert G['sha256']==sha256(Path('models/MARISA_001_blockout_v002B.blend').read_bytes()).hexdigest()
assert not G['external'] and abs(G['summary']['ratio']-6.5)<.001
A=json.loads((D/'sections.json').read_text())
assert len(A['unchanged_cameras'])==8 and A['unchanged_vertices_below_5_34H']==110798
print('Source',G['sha256'],'A02 cameras and lower body checked')
face=['face_front','face_three_quarter','face_three_quarter_left','face_profile','face_profile_right','clay','wireframe']
allviews=face+['front','profile_left','profile_right','three_quarter_left','three_quarter_right','silhouette']
seen=set()
for name in sys.argv[1:] or allviews:
    p=D/(name+'.png')
    with Image.open(p) as im:
        assert im.format=='PNG'
        im.verify()
    with Image.open(p) as im:
        assert im.size==((1120,1120) if name in face else (864,1512)),(name,im.size)
        rgb=np.asarray(im,dtype=np.int16)[:,:,:3]
    h,w=rgb.shape[:2]
    assert rgb.std()>10 and np.isfinite(rgb).all()
    digest=sha256(p.read_bytes()).hexdigest()
    assert digest not in seen;seen.add(digest)
    print(name,w,h,digest)
    if name in face:
        # Vertical cheek band. Count chromatic pixels on the expected side, not highlights.
        r,g,b=rgb[681:777].transpose(2,0,1)
        purple=((b-r>30)&(r-g>17))
        magenta=((r-b>25)&(r-g>50))
        counts=[purple.sum(),magenta.sum()]
        if name=='face_front':
            assert purple[:,:w//2].sum()>300 and magenta[:,w//2:].sum()>300
            assert purple[:,w//2:].sum()<100 and magenta[:,:w//2].sum()<100
        if name in ('face_profile','face_profile_right'):
            assert counts[int(name=='face_profile')]>300 and counts[int(name!='face_profile')]<100
        if name.startswith('face_three'):assert min(counts)>300
        if name=='clay':assert max(counts)<100
        print('Cheek band violet / magenta',*counts)
        continue
    mask=np.max(np.abs(rgb-rgb[0,0,:]),axis=2)>40
    if name=='silhouette':mask=rgb.mean(axis=2)<128
    ys,xs=np.where(mask)
    assert xs.min()>1 and xs.max()<w-2 and ys.min()>1 and ys.max()<h-2
    assert .88<(1+ys.max()-ys.min())/h<.92
    print('Bounds',xs.min(),ys.min(),xs.max(),ys.max())
    if name=='silhouette':
        assert label(mask)[1]==1
        print('One connected front silhouette')
print('PASS',len(seen),'distinct checksummed Blender renders')
