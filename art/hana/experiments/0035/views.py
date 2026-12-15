"""Locked 003.4 orthographic camera definitions. Source lighting is unchanged."""
import bpy,sys
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parents[1]/'src'))
from studio import aim,ANGLES
ANGLES['armour']=(-36,4,132,56)
s=bpy.context.scene
src=Path(bpy.data.filepath)
master=src.stem.endswith('_0034')
hero=src.stem.split('_')[0] if master else src.parent.name
tier='master' if master else src.stem
assert s['Key preset']=='key'
base,n,samples,*views=sys.argv[sys.argv.index('--')+1:]
folder=Path(base)/hero
folder.mkdir(exist_ok=True,parents=True)
s.cycles.samples=int(samples)
for v in views:
    if hero=='mechanic' and v=='armour':continue
    out=folder/(tier+'-'+v+'.png')
    if out.exists(): continue
    aim(s,v,int(n))
    if v=='armour':s.render.resolution_x=int(n)
    s.render.filepath=str(out.resolve())
    bpy.ops.render.render(write_still=True)
