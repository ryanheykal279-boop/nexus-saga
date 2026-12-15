"""003.4-F: render missing review plates, never save over a master or an earlier plate."""
from pathlib import Path
import argparse
import sys
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from build import ROOT, ANGLES, npr, aim
from presentation import lighting

# Preserve the exact lens, pose and head-space lighting of the 003.3 controls.
npr.SUN['reverse']=(.43,.68,.62)
SHOTS={
    'front':('front','key',1440), 'back':('back','key',1440),
    'three_quarter':('three_quarter','key',1440), 'left':('left','key',1440),
    'right':('right','key',1440), 'rear_fill':('back','reverse',1440),
    'portrait':('portrait','key',1024), 'turn':('close_turn','key',1024),
    'profile':('profile','key',1024), 'bun':('back_hair','reverse',1024),
    'mirror':('portrait','mirror',1024), 'rake':('portrait','rake',1024),
    'wireframe':('wireframe','key',1800),
    'hero':('hero','key',1600), 'stage':('stage','key',1800)
}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=ROOT/'renders')
    p.add_argument('--draft',action='store_true')
    p.add_argument('--views',nargs='+',choices=list(SHOTS))
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    scene=bpy.context.scene
    src=Path(bpy.data.filepath)
    hero=src.stem.split('_')[0]
    assert hero in ('mechanic','masked') and scene.render.engine=='CYCLES'
    assert scene['HANA_001 | NPR']=='003.4'
    folder=args.out.resolve()
    folder.mkdir(parents=True,exist_ok=True)
    if args.draft and folder==ROOT/'renders':
        p.error('Drafts need a separate --out folder')
    done={'front','back','three_quarter'} if hero=='mechanic' else {'turn'}
    views=args.views or [v for v in SHOTS if v not in done]
    for label in views:
        target=folder/f'{hero}-{label}.png'
        if target.exists():
            print('Retained', target.name)
            continue
        view,light,h=SHOTS[label]
        beauty=label in ('hero','stage')
        if beauty:
            import theatre
            theatre.configure(ANGLES,hero)
        h=576 if args.draft else h
        aim(scene,view,h)
        if label=='bun':
            scene.render.resolution_x=h
        if label=='hero':
            scene.render.resolution_x=round(h*.82)
        npr.light(scene,light)
        scene.cycles.samples=3 if args.draft else (16 if beauty else 8)
        scene.render.filepath=str(target)
        hulls=[o for o in scene.objects if 'origin_mesh' in o]
        for obj in hulls:
            obj.hide_render=label=='wireframe'
        bpy.context.view_layer.update()
        context=theatre.set_up(scene,label,hero) if beauty else lighting(scene,view)
        with context:
            bpy.context.view_layer.update()
            bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    main()
