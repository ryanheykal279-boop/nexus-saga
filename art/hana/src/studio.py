"""Reproducible Blender studio. Run via command line as documented in PROGRESS.md."""
import argparse
import sys
import math
from pathlib import Path
import bpy
from mathutils import Vector
from math import sin, cos, radians
sys.path.insert(0, str(Path(__file__).parent))
from presentation import lighting
import lower, torso, arms, face, hair, hood, mantle

ROOT = Path(__file__).resolve().parents[1]
ANGLES = {
    'front': (0, 0, 84, 190), 'right': (-90, 0, 84, 190),
    'left': (90, 0, 84, 190), 'back': (180, 0, 84, 190),
    'three_quarter': (38, 2, 84, 190), 'back_turn': (143, 3, 84, 190),
    'portrait': (0, 0, 151.4, 44), 'profile': (90, 0, 151.4, 44),
    'close_turn': (-37, 1, 151.4, 44), 'wireframe': (28, 4, 84, 190),
    'isometric': (37, 48, 84, 175), 'showcase': (-23, 6, 84, 192),
    'beauty': (-24, -2, 144, 60),
}

def construct(masked):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = .01
    for part in [lower, torso, arms, mantle] + ([hood] if masked else [face,hair]):
        before = set(bpy.data.objects)
        if part in [lower, torso, arms, mantle]:
            part.build(masked)
        else:
            part.build()
        section = bpy.data.collections.new(part.__name__.capitalize())
        scene.collection.children.link(section)
        for obj in set(bpy.data.objects) - before:
            for parent in list(obj.users_collection):
                parent.objects.unlink(obj)
            section.objects.link(obj)
    bpy.context.view_layer.update()
    return scene


def studio(scene, samples):
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 0
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'Standard'
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new("Rice paper")
    scene.world.color = (.87,.85,.82)
    scene.world.cycles.sampling_method = 'NONE'
    scene.world.cycles_visibility.diffuse = False
    light = bpy.data.lights.new("Key", 'SUN')
    light.angle = radians(4)
    light.energy = math.pi
    sun = bpy.data.objects.new(light.name, light)
    scene.collection.objects.link(sun)
    sun.location = (-125, -190, 265)
    sun.rotation_euler = Vector((-.43,-.68,.62)).to_track_quat('Z','Y').to_euler()
    for obj in scene.objects:
        if obj.name.startswith("Hana • expression"):
            obj.visible_shadow = False
    cam = bpy.data.cameras.new("Turntable")
    cam.type = 'ORTHO'
    cam.clip_end = 1600
    scene.camera = bpy.data.objects.new(cam.name,cam)
    scene.collection.objects.link(scene.camera)
    scene.use_nodes = True
    nodes = scene.node_tree.nodes
    nodes.clear()
    layer = nodes.new('CompositorNodeRLayers')
    glare = nodes.new('CompositorNodeGlare')
    glare.glare_type = 'FOG_GLOW'
    glare.quality = 'HIGH'
    glare.threshold = 1.35
    glare.size = 6
    glare.location.x = 300
    final = nodes.new('CompositorNodeComposite')
    final.location.x = 600
    scene.node_tree.links.new(layer.outputs[0],glare.inputs[0])
    scene.node_tree.links.new(glare.outputs[0],final.inputs[0])


def aim(scene, view, height):
    angle,elevation,target,field = ANGLES[view]
    a,b = radians(angle),radians(elevation)
    cam = scene.camera
    ray = Vector((sin(a)*cos(b),-cos(a)*cos(b),sin(b)))
    cam.location = Vector((0,0,target)) + 450*ray
    cam.rotation_euler = (-ray).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale = field
    aspect = 1 if view in ['beauty','portrait','profile','close_turn','isometric'] else .64
    scene.render.resolution_x = round(height * aspect)
    scene.render.resolution_y = height


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("variant", choices=['masked','mechanic'])
    parser.add_argument('--output', type=Path, default=ROOT/'review'/'refined')
    parser.add_argument('--reopen',action='store_true', help='Render the already-loaded master without rebuilding')
    parser.add_argument('--views', choices=list(ANGLES), nargs='+', default=['front','back','three_quarter','portrait'])
    parser.add_argument('--height', type=int, default=1024)
    parser.add_argument('--samples', type=int, default=4)
    parser.add_argument('--save',action='store_true')
    parser.add_argument('--save-only', action='store_true', help='Save the editable scene and skip rendering')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    args.output.mkdir(exist_ok=True, parents=True)
    if args.reopen:
        if args.save or args.save_only or Path(bpy.data.filepath).stem != args.variant:
            parser.error('--reopen requires a matching .blend and cannot be used with --save or --save-only')
        scene = bpy.context.scene
        scene.cycles.samples = args.samples
    else:
        scene = construct(args.variant=='masked')
        studio(scene,args.samples)
    aim(scene,'front',args.height)
    if args.save or args.save_only:
        (ROOT / 'models' / 'refined').mkdir(exist_ok=True, parents=True)
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type == 'VIEW_3D':
                    viewport = area.spaces.active.region_3d
                    viewport.view_location = (0, 0, 85)
                    viewport.view_distance = 265
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'models'/'refined'/(args.variant+'.blend')),compress=True)
    if args.save_only:
        return
    for view in args.views:
        aim(scene,view,args.height)
        scene.render.filepath = str(args.output / f'{args.variant}-{view}.png')
        with lighting(scene,view):
            bpy.ops.render.render(write_still=True)

if __name__ == '__main__':
    main()
