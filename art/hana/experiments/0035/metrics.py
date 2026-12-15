"""Measure rendered silhouette coverage against the master, and check Godot counters."""
from pathlib import Path
from PIL import Image
import numpy as np
import csv,json
root=Path(__file__).resolve().parent
def mask(f):
    rgb=np.asarray(Image.open(f).convert('RGB'),dtype=np.int16)
    return np.max(abs(rgb-rgb[0,0]),axis=2)>35
rows=list(csv.DictReader((root/'frames.csv').open()))
assert len({(r['model'],r['count']) for r in rows})==24
models=json.loads((root/'glb.json').read_text())
for r in rows:
    assert int(r['draw_primitives'])==int(r['count'])*models[r['model']]['triangles']
    assert int(r['objects'])==int(r['draw_calls'])==int(r['count'])
    assert abs(float(r['frame_ms'])*float(r['fps'])-1000)<.01
for f in [*(root/'review').glob('*.jpg'),*(root/'godot-proof').glob('*.png'),*(root/'renders').glob('*/*.png')]:
    im=Image.open(f)
    im.load()
    assert np.std(im)>10
for k in ['static_bytes','video_bytes','texture_bytes']:
    values=[int(r[k])/1048576 for r in rows]
    print(k,round(min(values),2),round(max(values),2))
with (root/'silhouette.csv').open('w') as out:
    print('model,front_iou,portrait_iou,isometric_iou',file=out)
    for model in models:
        hero,tier=model.split('_')
        path=root/'renders'/hero
        values=[]
        for angle in ['front','portrait','isometric']:
            a=mask(path/('master-'+angle+'.png'))
            b=mask(path/(tier+'-'+angle+'.png'))
            values.append(round((a&b).sum()/(a|b).sum(),5))
        print(model,*values,sep=',',file=out)
