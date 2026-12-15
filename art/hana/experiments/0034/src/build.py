"""Load a protected 003.2 file, refine an in-memory copy, save ONLY in the lab."""
import argparse
import hashlib
from pathlib import Path
import sys
import bpy

ROOT=Path(__file__).resolve().parents[1]
HANA=ROOT.parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT.parent/'0033'/'src'),str(HANA/'src')]
from studio import aim, ANGLES
import drape, features, locks, ink, npr, paint

BASE={'mechanic':'f1ea514b38f09682e851b22d9ad65e38fb073c2328aca45b0ae91e7ad20d6a6b',
      'masked':'8c3801353c662eca291ddd6de46f8be3a617338afba74dbb8fa63b35573d33a0'}
ANGLES.update({'bust':(0,0,144,60),'back_hair':(144,0,151.4,44)})
VIEWS={'front':('portrait','key'),'turn':('close_turn','key'),'profile':('profile','key'),
       'mirror':('portrait','mirror'),'rake':('portrait','rake'),'bust':('bust','key'),
       'bun':('back_hair','key')}
VIEWS.update({v:(v,'key') for v in ['back','left','right','three_quarter']})
VIEWS['body']=('front','key')


def swap(name, module):
    col=bpy.data.collections[name]
    for obj in list(col.objects):
        bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.orphans_purge(do_recursive=True)
    before=set(bpy.data.objects)
    module.build()
    for obj in set(bpy.data.objects)-before:
        for c in list(obj.users_collection):
            c.objects.unlink(obj)
        col.objects.link(obj)


def create(scene,src,style):
    variant=src.stem
    digest=hashlib.sha256(src.read_bytes()).hexdigest()
    if digest!=BASE[variant]:
        raise ValueError('The experiment requires the approved 003.2 input')
    scene['HANA_001 | NPR']='003.4'
    scene['003.2 | source SHA256']=digest
    masked=variant=='masked'
    if not masked:
        swap('Face',features)
        swap('Hair',locks)
        face=scene.objects['Hana • facial sculpt']
        paint.prepare(face)
        for ob in list(scene.objects):
            if ob.name.startswith('Hana • auricle'):
                ob.data.materials[0]=bpy.data.materials['Skin']
        bpy.context.view_layer.update()
        maps=(*paint.masks(),paint.occlusion(npr.SUN),paint.throat(scene.objects['Hana • neck']),paint.eye_wash())
        scene.objects['Hana • expression contours'].visible_shadow=False
    else:
        maps=None
    drape.refine(masked)
    import tailor, gesture, shawl
    gesture.refine(masked)
    if not masked:
        shawl.refine()
    else:
        import tiger, hood_fit, battle_trim
        tiger.refine()
        hood_fit.refine()
        battle_trim.refine()
    bpy.context.view_layer.update()
    tailor.refine(masked)
    npr.controls()
    for m in list(bpy.data.materials):
        if m.use_nodes and m.users:
            npr.material(m,style,maps)
    bpy.context.view_layer.update()
    ink.apply(scene,style)
    scene.cycles.transparent_max_bounces=32
    scene.render.dither_intensity=0
    scene.render.image_settings.color_mode='RGB'
    scene.render.resolution_percentage=100
    scene.render.filepath='//review/'
    scene.cycles.samples=8
    scene.render.use_persistent_data=True
    aim(scene,'front',1440)
    npr.light(scene,'key')
    bpy.context.view_layer.update()
    for area in bpy.context.screen.areas if bpy.context.screen else ():
        if area.type=='VIEW_3D':
            viewport=area.spaces.active.region_3d
            viewport.view_location=(0,0,85)
            viewport.view_distance=260


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=ROOT/'checks')
    p.add_argument('--height',type=int,default=640)
    p.add_argument('--samples',type=int,default=4)
    p.add_argument('--save',action='store_true')
    p.add_argument('--views',nargs='+',choices=list(VIEWS),default=[])
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    src=Path(bpy.data.filepath)
    scene=bpy.context.scene
    variant=src.stem.split('_')[0]
    folder=args.out.resolve()
    folder.mkdir(exist_ok=True,parents=True)
    if 'HANA_001 | NPR' in scene:
        if args.save or scene['HANA_001 | NPR']!='003.4':
            raise ValueError('Unexpected source')
    else:
        create(scene,src,'BC')
        if args.save:
            bpy.context.preferences.filepaths.save_version=0
            dest=ROOT/(variant+'_0034.blend')
            if dest.exists():
                raise FileExistsError(dest)
            bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    scene.cycles.samples=args.samples
    for label in args.views:
        view,light=VIEWS[label]
        aim(scene,view,args.height)
        if label in ("front","turn","profile","bust","mirror","rake","bun"):
            scene.render.resolution_x=args.height
        npr.light(scene,light)
        bpy.context.view_layer.update()
        scene.render.filepath=str(folder/f'{variant}-{label}.png')
        bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    main()
