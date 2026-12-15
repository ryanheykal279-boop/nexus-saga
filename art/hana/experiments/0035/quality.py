"""Read-only geometry checks after LOD and revised neutral face sculpt."""
import bpy,bmesh,sys,json,hashlib
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parents[1]/'src'))
from audit import inspect,surface
report={}
for hero in ('mechanic','masked'):
    for tier in ('showcase','high','medium','low'):
        p=root/hero/(tier+'.blend')
        metadata=json.loads(p.with_suffix('.json').read_text())
        assert metadata['sha256']==hashlib.sha256(p.read_bytes()).hexdigest()
        bpy.ops.wm.open_mainfile(filepath=str(p),use_scripts=False)
        scene=bpy.context.scene
        g=bpy.context.evaluated_depsgraph_get()
        totals=Counter()
        findings={}
        trees={}
        for o in scene.objects:
            if o.type!='MESH':continue
            trees[o.name],info=inspect(o,g)
            totals.update(info)
            if info['same_island_pairs']:
                findings[o.name]=info['same_island_pairs']
        assert totals['triangles']==metadata['triangles']
        assert not totals['invalid_materials']
        row=dict(totals=totals,self_crossings=findings)
        if hero=='masked':
            row['sleeve_pauldron_hits']=sum(len(a.overlap(b)) for i,a in trees.items() if i.startswith('Sleeve') for j,b in trees.items() if j.startswith('Pauldron'))
        else:
            o=scene.objects['Hana • expression contours']
            def contacts(tree):
                return {n:len(c) for n,other in trees.items() if n!=o.name and (c:=other.overlap(tree))}
            row['neutral_contacts']=contacts(trees[o.name])
            if tier=='showcase':
                keys=o.data.shape_keys.key_blocks
                results={}
                for label,d in json.loads((root.parent/'0034/mechanic_0034.json').read_text())['paired_states'].items():
                    for pair in label.split('+'):
                        k,w=pair.split('@')
                        keys[k].value=float(w)
                    bpy.context.view_layer.update()
                    ev=o.evaluated_get(g)
                    m=ev.to_mesh()
                    tree,cross,_=surface(ev,m)
                    results[label]=dict(supported=d['in_range'],crossings=cross,contacts=contacts(tree),tiny=sum(f.area<1e-8 for f in m.loop_triangles))
                    ev.to_mesh_clear()
                    for k in keys:k.value=0
                row['expression_pairs']=results
        report[hero+'_'+tier]=row
        print('CHECK',hero,tier,totals['same_island_pairs'],row.get('neutral_contacts'),row.get('sleeve_pauldron_hits'),flush=True)
print(json.dumps({k:v['totals']['triangles'] for k,v in report.items()}))
dest=Path(sys.argv[-1])
dest.write_text(json.dumps(report,indent=2,ensure_ascii=False,sort_keys=True)+'\n')
