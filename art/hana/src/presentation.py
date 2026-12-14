"""Temporary Cycles sets. Nothing here is serialized into the character masters."""
from contextlib import contextmanager
from math import tau, cos, sin, exp
import bpy
from mathutils import Vector
import kit


def ink(name, color):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.cycles.emission_sampling = 'NONE'
    tree = m.node_tree
    tree.nodes.clear()
    emit = tree.nodes.new('ShaderNodeEmission')
    emit.inputs[0].default_value = kit.linear(color)
    out = tree.nodes.new('ShaderNodeOutputMaterial')
    tree.links.new(emit.outputs[0], out.inputs[0])
    return m


def wire():
    """Show the actual tessellation sent to Cycles, including swept curves."""
    m = ink("Proof · triangle edges", 'EDDFD1')
    tree = m.node_tree
    stroke = tree.nodes.new('ShaderNodeWireframe')
    stroke.use_pixel_size = True
    stroke.inputs[0].default_value = .65
    palette = tree.nodes.new('ShaderNodeMixRGB')
    palette.inputs[1].default_value = kit.linear('F3EAE0')
    palette.inputs[2].default_value = kit.linear('251A34')
    tree.links.new(stroke.outputs[0], palette.inputs[0])
    tree.links.new(palette.outputs[0], tree.nodes.get('Emission').inputs[0])
    return m


def set_piece(obj):
    obj.visible_shadow = False
    obj.visible_diffuse = False
    return obj


def cyclorama(scene, close):
    """A graded background in camera space and concentric brass inlay."""
    cam = scene.camera
    width = cam.data.ortho_scale
    origin = cam.matrix_world @ Vector((0, 0, -630))
    axes = cam.matrix_world.to_3x3()

    def at(x, y, offset=0):
        return origin + axes @ Vector((x*width, y*width, offset))

    points, colors, faces = [], [], []
    n = 80
    for j in range(n+1):
        for i in range(n+1):
            x, y = (i/n-.5)*1.04, (j/n-.5)*1.04
            points.append(at(x, y))
            blue = exp(-((x-.15)**2*13+(y+.03)**2*6))
            plum = exp(-((x+.17)**2*14+(y-.19)**2*9))
            cap = exp(-((x+.22)**2*9+(y-.48)**2*32))
            colors.append((.007+.065*blue+.13*plum+.028*cap,
                           .006+.081*blue+.055*plum+.018*cap,
                           .019+.134*blue+.10*plum+.026*cap,1))
            if i and j:
                a = len(points)-1
                faces.append((a-n-2,a-n-1,a,a-1))
    m = ink('Set · indigo dusk','FFFFFF')
    bg = set_piece(kit.mesh('Set · dusk',points,faces,m))
    attr = bg.data.color_attributes.new(name="Wash",type="FLOAT_COLOR",domain="POINT")
    for v,c in zip(attr.data,colors):
        v.color=c
    field = m.node_tree.nodes.new('ShaderNodeVertexColor')
    field.layer_name = 'Wash'
    m.node_tree.links.new(field.outputs[0],m.node_tree.nodes.get('Emission').inputs[0])
    bright = ink('Set · gold leaf','E0B885')
    soft = ink('Set · patina','AE8274')
    y = .092 if close else .247
    radius = .36 if close else .191
    for r,w,c in [(radius,.00102,bright),(radius+.012,.00052,soft)]:
        pts = [at(r*cos(i*tau/64), y+r*sin(i*tau/64), 3) for i in range(64)]
        set_piece(kit.path('Set · orbit',pts,c,width*w,cyclic=True))
    for i in range(16):
        a = i*tau/16
        r = radius+.012
        h = .014 if i%4 == 0 else .006
        pts = [at((r+u)*cos(a)-v*sin(a), y+(r+u)*sin(a)+v*cos(a), 4)
               for u,v in [(0,-.4*h),(h,0),(0,.4*h),(-h,0)]]
        set_piece(kit.mesh('Set · lozenge',pts,[(0,1,2,3)],bright))
    if close:
        return
    stone = kit.mat('Set · basalt', '363145')
    for radius, z, depth, material in [(51,-2.0,1.3,stone),(50.8,-1.33,.19,soft),(50,-.70,1.1,stone)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=144,radius=radius,depth=depth,location=(0,0,z))
        kit.assign(bpy.context.object, material)
    for r in (43,47,49.6):
        pts = [(r*cos(i*tau/72),r*sin(i*tau/72),-.14) for i in range(72)]
        kit.path('Set · inlay',pts,soft,.072,cyclic=True)


@contextmanager
def lighting(scene, view):
    layer = bpy.context.view_layer
    if view == 'wireframe':
        prev = layer.material_override
        layer.material_override = wire()
        try:
            yield
        finally:
            layer.material_override = prev
        return
    if view not in ('showcase','beauty'):
        yield
        return
    objects = set(scene.objects)
    backups = []
    sun = scene.objects['Key']
    rotation = sun.rotation_euler.copy()
    key = Vector((-.82,-.63,.63)).normalized()
    sun.rotation_euler = key.to_track_quat('Z','Y').to_euler()

    def set_value(socket, value):
        backups.append((socket, tuple(socket.default_value)))
        socket.default_value = value

    for m in bpy.data.materials:
        if not m.use_nodes or 'Edge tint' not in m.node_tree.nodes:
            continue
        nodes = m.node_tree.nodes
        set_value(nodes['Key direction'].inputs[1], key)
        set_value(nodes['Fill direction'].inputs[1], Vector((.7,-.58,.34)).normalized())
        set_value(nodes['Rim direction'].inputs[1], Vector((.98,.02,.32)).normalized())
        set_value(nodes['Key tint'].outputs[0], (1.15,1.03,1.02,1))
        set_value(nodes['Edge tint'].outputs[0], (.54,.65,1.12,1))
    try:
        layer.update()
        cyclorama(scene, view == 'beauty')
        yield
    finally:
        for obj in set(scene.objects) - objects:
            bpy.data.objects.remove(obj, do_unlink=True)
        for socket, value in backups:
            socket.default_value = value
        sun.rotation_euler = rotation
