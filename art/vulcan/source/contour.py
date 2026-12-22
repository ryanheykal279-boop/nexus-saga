"""C02 contour pass from the first recovered sculpt refinement."""
import sys,bpy
from pathlib import Path
from math import exp
from mathutils import Vector
D=bpy.data
dest=Path(__file__).resolve().parent.parent/'checkpoints/VULCAN_V01_C02.blend'
if dest.exists(): raise FileExistsError(dest)
# Smooth the sagittal profile away from the midline between navel and sternum.
# Apply the same displacement field to the mesh, plates and fitted veins.
for o in D.collections['torso'].objects:
    for v in o.data.vertices:
        x,y,z=v.co/.0025
        if y>-15 or not 495<z<593:continue
        a=exp(-((x-9)/10)**2)+exp(-((x+9)/10)**2)
        dz=sum(k*exp(-((z-b-.23*(abs(x)-9))/w)**2) for b,k,w in [(515,2.6,10),(538,4.1,9),(558,4.3,8.8),(575,3.3,6)])
        v.co.y+=.0025*a*dz*min(1,(-15-y)/14)
    o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
