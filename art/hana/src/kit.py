"""Blender 4.3 construction tools. Mesh inputs are in cm, positive Z up, front -Y."""
import bpy
from math import pi, sin, cos
from mathutils import Vector

SKIN = 'D99773'
PURPLE = '503758'
CLOTH = '39313D'
INK = '1C1826'
BRONZE = 'BB7446'
GOLD = 'DBA86D'
LEATHER = '5D3D36'


def linear(color):
    if isinstance(color, str):
        rgb = (v / 255 for v in bytes.fromhex(color.lstrip("#")))
        return tuple(x / 12.92 if x < 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in rgb) + (1,)
    return (*color[:3], 1)


def mat(name, color, metal=0.0, rough=0.65, glow=0.0):
    """Ramped, directional anime light with warm key, cool fill, back edge and occlusion."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = linear(color)
    m.roughness = rough
    m.metallic = metal
    m["emission_strength"] = glow
    tree = m.node_tree
    tree.nodes.clear()

    def node(kind, x, y):
        n = tree.nodes.new("ShaderNode" + kind)
        n.location = x, y
        return n

    def feed(socket, val):
        if isinstance(val, bpy.types.NodeSocket):
            tree.links.new(val, socket)
        else:
            socket.default_value = val

    def calc(op, a, b, x, y):
        n = node("Math", x, y)
        n.operation = op
        feed(n.inputs[0], a)
        feed(n.inputs[1], b)
        return n.outputs[0]

    def scale_rgb(rgba, weights):
        return tuple(a*b for a, b in zip(rgba, weights)) + (1,)

    def mix(mode, a, b, fac, x, y):
        n = node("MixRGB", x, y)
        n.blend_type = mode
        feed(n.inputs[0], fac)
        feed(n.inputs[1], a)
        feed(n.inputs[2], b)
        return n.outputs[0]

    geom = node("NewGeometry", -1150, 150)
    def dot(v, y):
        n = node("VectorMath", -935, y)
        n.operation = 'DOT_PRODUCT'
        feed(n.inputs[0], geom.outputs['Normal'])
        feed(n.inputs[1], Vector(v).normalized())
        return n.outputs[1]

    skin = name.lower().startswith('skin')
    hair = name.lower().startswith('hair')
    eyes = name.lower().startswith(('eye','iris'))
    base = linear(color)
    if glow or eyes:
        paint = base
    else:
        key = dot((-0.43, -0.68, 0.62), 500)
        fill = dot((0.85, -0.21, 0.35), 250)
        rim = dot((0.64, 0.7, 0.3), 0)
        key = calc('MULTIPLY', key, 0.48, -715, 550)
        key = calc('ADD', key, 0.5, -515, 550)
        ramp = node("ValToRGB", -290, 550)
        tree.links.new(key, ramp.inputs[0])
        ramp.color_ramp.interpolation = "LINEAR"
        colors = ramp.color_ramp.elements
        colors.remove(colors[1])
        if metal > 0.22:
            bands = [(0.12,(.27,.26,.35)), (.55,(.52,.43,.48)), (.56,(.98,.91,.9)),
                     (.74,(1.05,.97,.96)),(.78,(1.8,1.82,1.72)),(.82,(1.4,1.25,1.2)),
                     (.89,(1.03,.98,1.0)),(.97,(1.64,1.75,1.93))]
        elif skin:
            bands = [(.05,(.52,.37,.46)),(.48,(.72,.53,.59)),(.53,(1,.94,.91)),
                     (.76,(1.09,1.05,1.04)),(.8,(1.18,1.15,1.14))]
        else:
            bands = [(.12,(.32,.33,.46)),(.51,(.48,.5,.62)),(.54,(.91,.9,.95)),
                     (.77,(1,1,1)),(.8,(1.26,1.21,1.29)),(1,(1.39,1.31,1.39))]
        for i, (pos, tint) in enumerate(bands):
            elem = colors.new(pos) if i else colors[0]
            elem.position = pos
            elem.color = scale_rgb(base, tint)
        ramp.label = "Key • stepped shadow"
        fill = calc("MAXIMUM", fill, 0.0, -710, 245)
        paint = mix("ADD", ramp.outputs[0], scale_rgb(base, (.13,.17,.27)), fill, 25, 475)
        rim = calc("MAXIMUM", rim, 0, -710, 5)
        rim = calc("POWER", rim, 7, -510, 5)
        edge = (.22,.19,.27,1) if hair else (.18,.15,.20,1)
        paint = mix("ADD", paint, edge, rim, 245, 455)
        ao = node('AmbientOcclusion', 25, 35)
        ao.samples = 4
        ao.inputs['Distance'].default_value = 2.4 if skin else 4
        paint = mix("MULTIPLY",paint,ao.outputs[0],0.30 if skin else 0.44,465,440)
        if not (skin or hair) and rough >= .35:
            grain = node("TexNoise", 250, 30)
            grain.inputs["Scale"].default_value = 7
            grain.inputs["Detail"].default_value = 2
            feed(grain.inputs[0], geom.outputs["Position"])
            flecks = calc("MULTIPLY", grain.outputs[0], 2, 460, 15)
            paint = mix("MULTIPLY",paint,flecks,0.14,680,410)
    emission = node("Emission", 900, 440)
    feed(emission.inputs[0], paint)
    emission.inputs[1].default_value = glow if glow else 1.0
    output = node("OutputMaterial", 1120, 440)
    tree.links.new(emission.outputs[0], output.inputs['Surface'])
    return m


def assign(obj, material):
    if material is None:
        return
    for m in material if isinstance(material, (list, tuple)) else [material]:
        obj.data.materials.append(mat(m, m) if isinstance(m, str) else m)


def mesh(name, verts, faces, material, smooth=True, sub=0, solid=0.0, bevel=0.0):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    assign(obj, material)
    if smooth:
        data.polygons.foreach_set('use_smooth', [True]*len(data.polygons))
    if sub:
        mod = obj.modifiers.new('Contour', 'SUBSURF')
        mod.levels = mod.render_levels = sub
    if solid:
        mod = obj.modifiers.new('Lining', 'SOLIDIFY')
        mod.thickness = solid
    if bevel:
        mod = obj.modifiers.new('Rolled edge', 'BEVEL')
        mod.width, mod.segments = bevel, 2
    return obj


def path(name, points, material, radius=0.1, radii=None, cyclic=False, resolution=3):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = '3D'
    data.resolution_u = resolution
    data.bevel_depth, data.bevel_resolution = radius, 1
    data.use_fill_caps = not cyclic
    spline = data.splines.new('BEZIER')
    spline.bezier_points.add(len(points)-1)
    for i, (bp, pt) in enumerate(zip(spline.bezier_points, points)):
        bp.co = pt
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
        bp.radius = radii[i] if radii is not None else 1
    spline.use_cyclic_u = cyclic
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    assign(obj, material)
    return obj


def oval(name, center, scale, material, seg=20, rings=12):
    verts = [(0,0,-scale[2])]
    faces = []
    for i in range(1, rings):
        a = pi*i/rings
        for j in range(seg):
            b = 2*pi*j/seg
            verts.append((scale[0]*sin(a)*cos(b), scale[1]*sin(a)*sin(b), -scale[2]*cos(a)))
            k = 1 + (i-1)*seg + j
            f = 1 + (i-1)*seg + (j+1)%seg
            faces.append((0,f,k) if i == 1 else (k-seg,f-seg,f,k))
            if i == rings-1:
                faces.append((k,f,1+(rings-1)*seg))
    verts.append((0,0,scale[2]))
    obj = mesh(name, verts, faces, material)
    obj.location = center
    return obj
