"""V01 neutral model plates. Camera azimuth is measured from the -Y front."""
import bpy,sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import forge as f
# x, y, z, orthographic span, azimuth, elevation, image width/height, sample limit
views={
'three_quarter':(0,0,377,821,33,4,1200,1960,48),
'front':(0,0,377,819,0,0,1152,1920,48),
'back':(0,0,377,819,180,0,1152,1920,48),
'left':(0,32,377,819,-90,0,972,1920,40),
'right':(0,32,377,819,90,0,972,1920,40),
'face_closeup':(0,-4,693,164,12,2,1440,1320,64),
'hand_closeup':(124,-14,403,118,52,-5,1136,1360,56),
'moba_camera':(0,0,303,848,32,44,1280,1440,44)
}
def set_plate(name,ratio=1):
    x,y,z,span,az,el,w,h,n=views[name]
    f.frame(x,y,z,span,az,el,round(w*ratio),round(h*ratio))
    for o in bpy.context.scene.objects:
        if o.name=='Studio • turntable':o.hide_render=name!='moba_camera'
        if o.name=='Studio • sweep':o.location.z=0 if name=="moba_camera" else .01796; o.hide_render=name not in ['three_quarter','moba_camera']
    bpy.context.scene.cycles.samples=n
def make_plate(folder,name,ratio=1,samples=0):
    image=folder/(name+'.png')
    if image.exists():raise FileExistsError(image)
    set_plate(name,ratio)
    f.render(image,samples or views[name][-1])
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    folder=Path(args[0]).resolve()
    folder.mkdir(parents=True,exist_ok=True)
    for name in args[1:] or views:
        make_plate(folder,name)
