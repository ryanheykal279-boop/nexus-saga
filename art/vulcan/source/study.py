"""Blender -b -t 2 -P study.py -- face,hair x y z span azimuth elevation output.png [resolution]"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import forge as f
from importlib import import_module
a=sys.argv[sys.argv.index('--')+1:]
f.init()
for k in a[0].split(','):
    f.collection(k)
    import_module(k).build()
f.finish()
f.rig_studio()
pix=int(a[8]) if len(a)>8 else 540
f.frame(*map(float,a[1:7]),pix,pix)
f.render(a[7],4)
