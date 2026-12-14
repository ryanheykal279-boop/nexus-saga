"""Static comparison controls and independent expression stills, never saves a scene."""
import argparse
from pathlib import Path
import sys
import bpy
sys.path.insert(0, str(Path(__file__).parent))
import studio
import kit


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['clay', 'expressions'])
    parser.add_argument('out', type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    args.out.mkdir(exist_ok=True, parents=True)
    scene = bpy.context.scene

    def shot(name):
        scene.render.filepath = str(args.out / (name+'.png'))
        bpy.ops.render.render(write_still=True)

    if args.mode == 'clay':
        # Reuse the same world, lamp, view transform and camera even on A1.
        for obj in list(scene.objects):
            if obj.type in ('LIGHT', 'CAMERA'):
                bpy.data.objects.remove(obj, do_unlink=True)
        studio.studio(scene, 8)
        studio.aim(scene, 'front', 960)
        bpy.context.view_layer.material_override = kit.mat('Proof · clay','D7C9BA')
        shot(Path(bpy.data.filepath).stem)
    else:
        studio.aim(scene, 'portrait', 512)
        scene.cycles.samples = 8
        obj = scene.objects['Hana • expression contours']
        for i, key in enumerate(obj.data.shape_keys.key_blocks):
            key.value = 1 if i else 0
            bpy.context.view_layer.update()
            shot(key.name)
            key.value = 0


if __name__ == '__main__':
    main()
