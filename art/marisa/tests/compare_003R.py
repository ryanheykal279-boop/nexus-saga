"""Compare the two Blender audits. Mark construction intent, not distance-based defect guesses."""
import json,csv,sys,re
from collections import Counter
from pathlib import Path

p=Path('review/003R')
dest=Path(sys.argv[1])
old,new=[json.loads((p/(s+'.json')).read_text()) for s in ('before','after')]
assert old['sha256']=='92c65f10f8ffa472957bade764ca4ac34af32b90e5a9a8da4337af165db4aa34'
assert old['objects'].keys()==new['objects'].keys()
assert old['landmarks']==new['landmarks'] and old['base_cages']==new['base_cages']
assert new['body_components']==[[118430,0.,1.625]]
assert not new['self_pairs'] and not new['external']
assert not any(new[k] for k in ['armatures','keys','actions'])
identity=json.loads((p/'identity.json').read_text())
assert identity['unchanged_002C'] and identity['unchanged_D03R_slots']
assert identity['original_region_uv']==identity['source_uv']
assert new['objects']['Head pad']['triangles']==old['objects']['Head pad']['triangles']+72
for a in (old,new):
    assert not any(a['totals'][k] for k in ('zero','bad','winding','invalid','broken','inverted','loose'))
    assert a['landmarks']['Diamond.L'][0]>0 and all(a['landmarks'][k][0]<0 for k in ('Double curl.R','Double curl.R.001'))
    for n,row in a['checker'].items():
        assert identity['original_region_uv'][n]==old['checker'][n]['face_map']
        if n!='Head pad':
            assert row['face_map']==old['checker'][n]['face_map']
        assert row['orientation']==1 and not row['flips'] and not row['uv_zero']
    assert a['checker']['Puff.R']['x_range'][1]<0 and a['checker']['Puff.L']['x_range'][0]>0
    assert a['checker']['Horn • check L']['x_range'][1]>.22 and a['checker']['Trousers.L']['x_range'][0]>-.01
assert old['layer_count']==519 and old['totals']['boundary']==6520

def group(n):return new['objects'][n]['group']
def role(n):
    return re.sub(r'\.(?:\d{3}|[LR])$','',n)
def purpose(n):
    g=group(n)
    if g=='01':return 'Mask leher dan dua pergelangan'
    if g=='03':return 'Kontur dan lapisan mata'
    if g=='04':return 'Grafik pipi'
    if g=='10':return 'Lapik rambut, kutub ditutup dan bawah dikekalkan'
    if n in ('Head pad','Quilted lining'):return 'Kubah, kutub ditutup dan bukaan kepala dikekalkan'
    if not new['objects'][n]['boundary']:return 'Pulangan tepi trim dengan Solidify'
    if n.startswith(('Hip skirt','Tabard','Petal shoulder','Heart yoke','Mantle')):return 'Panel bebas dan kelim'
    if n.startswith(('Sleeve inset','Collar inset','Fan pleats','Wrist ruffle')):return 'Lapik atau ruf terbuka'
    return 'Bukaan pasang pakaian dan sendi'
with (dest/'boundaries.csv').open('x',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['mesh','before','after','before_loops','after_loops','purpose'])
    for n,row in old['objects'].items():
        r=new['objects'][n]
        if row['boundary'] or r['boundary']:
            w.writerow([n,row['boundary'],r['boundary'],str(row['loops']),str(r['loops']),purpose(n)])
def intent(a,b):
    g=group(a)
    assert g==group(b)
    x,y=sorted([role(a),role(b)])
    pair=(x,y)
    if g in ('01','04'):return '002C','Cantuman telinga atau dua lengkung ungu'
    if g=='10':
        if x==y:return 'lapisan','Tindihan helaian sebaris'
        if 'Opaque underlayer' in pair or 'Crown swirl' in pair:return 'lapisan','Akar dalam lapik atau pusar'
        return 'lapisan','Pertemuan berkas rambut'
    if g=='11':
        if 'Horn' in x and 'Horn' in y:return 'jahitan','Pertemuan tanduk di tengah'
        if 'Horn' in x and y=='Quilted lining':return 'semak','Pangkal tanduk tersembunyi di dalam lapik'
        if 'Circlet' in x or 'Circlet' in y:return 'cantuman','Lapik, jalur dan tepi berlipat'
        if x=='Head pad':return 'jahitan','Tanduk ke kubah'
        return 'cantuman','Penutup, cangkuk atau pecahan loceng'
    if pair in [('Fan pleats','Heart yoke'),('Fan pleats','Mantle back'),('Fan pleats','Fitted corsage'),('Fitted corsage','Sash')]:
        return 'tembus','Kolar atau hujung bodis menembusi lapisan luar'
    if pair in [('Trousers','Trousers'),('Sash','Trousers'),('Belt gold','Trousers'),('Bishop sleeve','Puff'),('Cuff piping','Wrist ruffle')]:
        return 'risiko asal','Tindihan tidak perlu di pinggang, kaki atau manset'
    if x.startswith('Sole lily'):return 'cantuman','Relief tapak dan tiga cabang'
    if x.startswith(('Shoe','Toe scroll','Curled','Boot')) or y.startswith(('Shoe','Toe scroll','Curled','Boot')):
        return 'cantuman','Sambungan kasut, kemasan atau loceng'
    if x=='Puff' or y=='Puff':
        if x=='Puff' and y=='Puff band':return 'jahitan','Lengan terkumpul di manset'
        return 'semak','Pangkal lengan dan hiasan bahu, semak ketika deformasi'
    if pair==('Hip bridge','Trousers'):return 'semak','Cantuman terlindung di bawah panel pinggul'
    if x.startswith(('Belt','Sash')) or y.startswith(('Belt','Sash')):
        return 'jahitan','Pautan tali pinggang atau panel'
    if x in ('Bishop sleeve','Cuff piping','Wrist guard','Sleeve inset','Gather','Ankle welt'):
        return 'jahitan','Kemasan sendi dan lapik'
    if 'Fan pleats' in pair or 'Throat fillet' in pair:return 'jahitan','Lapik dan pangkal kolar'
    if 'Petal shoulder' in pair or 'Gilt ridge' in pair:return 'jahitan','Lapisan dan kemasan bahu'
    return 'cantuman','Panel, sulaman, hiasan atau jalur tepi'
counts=Counter()
with (dest/'contacts.csv').open('x',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['group','object_a','object_b','before_triangle_pairs','after_triangle_pairs','change','class','reason'])
    for k in sorted(set(old['contacts'])|set(new['contacts'])):
        a,b=k.split(' | ')
        l=old['contacts'].get(k,0)
        r=new['contacts'].get(k,0)
        kind,note=intent(a,b)
        change='kekal' if l and r else 'baharu' if r else 'terlerai'
        if group(a)>='10':counts[change,kind]+=1
        if kind in ('tembus','risiko asal'):assert r==0
        w.writerow([group(a),a,b,l,r,change,kind,note])
print(counts)
print('PASS. Same neutral cage, marks, UV/colour assignments, no cross-group contacts.')
