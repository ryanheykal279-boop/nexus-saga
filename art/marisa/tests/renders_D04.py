"""Read-only PNG checks from art/marisa. Optionally compare a folder of rerenders."""
from pathlib import Path
from PIL import Image
import sys,json,hashlib
import numpy as np
folder=Path('review/D04')
views='front_material three_quarter_material side_material back_material face_material_closeup hair_material_closeup costume_material_closeup gold_material_closeup clay_comparison silhouette moba_scale'.split()
expected={'face_material_closeup':(1344,1100),'hair_material_closeup':(1320,1210),
          'costume_material_closeup':(1200,1410),'gold_material_closeup':(1280,1080),
          'moba_scale':(420,300)}
assert sorted(p.stem for p in folder.glob('*.png'))==sorted(views)
report={}
def load(p):
    with Image.open(p) as im:im.verify()
    with Image.open(p) as im:return np.asarray(im,dtype=np.int16)
for n in views:
    file=folder/(n+'.png')
    a=load(file)
    w,h=expected.get(n,(864,1440))
    assert a.shape==(h,w,3) and np.ptp(a)>90
    result=dict(size=[w,h],sha256=hashlib.sha256(file.read_bytes()).hexdigest(),bytes=file.stat().st_size)
    if not n.endswith('_closeup'):
        mask=(np.abs(a-a[0,0]).max(2)>8) if n!='silhouette' else (a[:,:,0]<128)
        y,x=np.where(mask)
        result['margin_LTRB']=[int(x.min()),int(y.min()),int(w-x.max()-1),int(h-y.max()-1)]
        assert min(result['margin_LTRB'])>0
        result['height_px']=int(np.ptp(y)+1)
        result['foreground_px']=int(mask.sum())
    if n=='silhouette':
        old=load(Path('review/003R/silhouette.png'))
        result['mask_pixel_delta']=int((mask!=(old[:,:,0]<128)).sum())
        result['rgb_pixel_delta']=int((old!=a).any(axis=2).sum())
        assert result['mask_pixel_delta']==0
    if n=='face_material_closeup':
        # D04 front crop, 7x7 windows. Evaluate visible pigments separately from input palette.
        points={'curl_R':(491,668),'diamond_L':(846,699),'pupil_R':(504,544),'pupil_L':(840,544),
                'glint_R':(479,518),'glint_L':(816,517),'iris_R':(504,584),'iris_L':(840,584),
                'bridge':(672,587),'cheek_R':(568,674),'cheek_L':(767,674),'chin':(656,830)}
        samples={k:np.median(a[y-3:y+4,x-3:x+4],axis=(0,1)).astype(int).tolist() for k,(x,y) in points.items()}
        result['median_rgb']=samples
        assert samples['curl_R'][2]>samples['curl_R'][0]>samples['curl_R'][1]
        assert samples['diamond_L'][0]>samples['diamond_L'][2]>samples['diamond_L'][1]
        for side in 'RL':
            assert max(samples['pupil_'+side])<100 and min(samples['glint_'+side])>240
            r,g,b=samples['iris_'+side]
            assert b>r>g and g>100
        assert all(min(samples[k])>150 for k in ('bridge','cheek_R','cheek_L','chin'))
    report[n]=result
    print(n,result.get('height_px'),result.get('mask_pixel_delta'),result.get('rgb_pixel_delta'))
if len(sys.argv)>2:
    check=list(Path(sys.argv[2]).glob('*.png'))
    assert check
    for file in check:
        assert file.stem in report
        delta=np.abs(load(file)-load(folder/file.name))
        print('RESTORED',file.name,'changed RGB pixels',int(delta.any(axis=2).sum()),'max delta',int(delta.max()))
        assert not delta.any()
with Path(sys.argv[1]).open('x') as f:json.dump(report,f,indent=2,sort_keys=True)
