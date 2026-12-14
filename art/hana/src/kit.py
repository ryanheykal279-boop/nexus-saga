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
    leather = 'leather' in name.lower() or 'suede' in name.lower()
    fabric = name.startswith(('Mantle', 'Cowl', 'Wool', 'Field', 'Sleeve'))
    base = linear(color)
    m["surface"] = ('enamel' if glow or eyes else 'complexion' if skin else
                    'locks' if hair else 'metal' if metal > .22 else
                    'hide' if leather else 'weave' if fabric else 'matte')
    if glow or eyes:
        paint = base
    else:
        key = dot((-0.43, -0.68, 0.62), 500)
        fill = dot((0.85, -0.21, 0.35), 250)
        rim = dot((0.64, 0.7, 0.3), 0)
        cosine = key
        key.node.name = "Key direction"
        fill.node.name = "Fill direction"
        rim.node.name = "Rim direction"
        key = calc('MULTIPLY', key, 0.48, -715, 550)
        key = calc('ADD', key, 0.5, -515, 550)
        ramp = node("ValToRGB", -290, 550)
        tree.links.new(key, ramp.inputs[0])
        ramp.color_ramp.interpolation = "LINEAR"
        colors = ramp.color_ramp.elements
        colors.remove(colors[1])
        if metal > 0.22:
            # A dark reflected horizon and a broken hot band across convex plates.
            bands = [(.05,(.21,.17,.22)),(.38,(.49,.38,.42)),(.52,(.29,.22,.32)),
                     (.535,(.72,.62,.62)),(.69,(.93,.85,.79)),(.71,(1.53,1.42,1.27)),
                     (.745,(2.05,2.32,2.3)),(.76,(1.29,1.08,.91)),(.9,(.92,.8,.78)),
                     (.925,(1.26,1.14,1.17)),(1,(1.81,1.88,1.92))]
        elif skin:
            bands = [(.05,(.46,.31,.38)),(.48,(.67,.46,.5)),(.55,(.96,.9,.9)),
                     (.72,(1,.98,.97)),(.79,(1.066,1.08,1.08)),(1,(1.12,1.12,1.1))]
        elif hair:
            bands = [(.10,(.36,.32,.48)),(.56,(.68,.55,.71)),(.58,(.88,.85,.92)),
                     (.72,(1.07,.98,1.02)),(.74,(1.40,1.30,1.39)),(.79,(1.06,1,1.13)),
                     (.89,(1.15,1.1,1.15)),(1,(1.41,1.28,1.34))]
        elif leather:
            bands = [(.08,(.31,.28,.36)),(.49,(.56,.49,.58)),(.54,(.86,.8,.83)),
                     (.83,(1.1,1.04,1)),(.85,(1.42,1.35,1.33)),(.975,(1.58,1.49,1.43))]
        else:
            bands = [(.10,(.26,.25,.37)),(.5,(.46,.4,.54)),(.53,(.76,.73,.82)),
                     (.78,(.91,.89,.95)),(.8,(1.09,1.08,1.14)),(1,(1.29,1.21,1.29))]
        for i, (pos, tint) in enumerate(bands):
            elem = colors.new(pos) if i else colors[0]
            elem.position = pos
            elem.color = scale_rgb(base, tint)
        ramp.label = "Key • stepped shadow"
        fill = calc("MAXIMUM", fill, 0.0, -710, 245)
        paint = mix("ADD", ramp.outputs[0], scale_rgb(base, (.13,.17,.27)), fill, 25, 475)
        # The backlight is visible at a glancing angle only, including in rear views.
        normal_view = node("VectorMath", -935, -230)
        normal_view.operation = 'DOT_PRODUCT'
        feed(normal_view.inputs[0], geom.outputs['Normal'])
        feed(normal_view.inputs[1], geom.outputs['Incoming'])
        grazing = calc('SUBTRACT', 1, normal_view.outputs[1], -710, -190)
        grazing.node.use_clamp = True
        rim = calc("MAXIMUM", rim, 0, -710, 5)
        rim = calc("POWER", rim, 3.4, -510, 5)
        silk = calc("POWER", grazing, 1.55, -510, -190)
        rim = calc("MULTIPLY", rim, silk, -300, 5)
        edge = ((.25,.18,.34,1) if hair else (.075,.067,.105,1) if fabric
                else (.45,.31,.18,1) if metal > .22 else (.15,.13,.18,1))
        rim_color = node("RGB", -300, -200)
        rim_color.name = 'Edge tint'
        rim_color.outputs[0].default_value = edge
        paint = mix("ADD", paint, rim_color.outputs[0], rim, 245, 455)
        ao = node('AmbientOcclusion', 25, 35)
        ao.samples = 6
        ao.inputs['Distance'].default_value = 2.8 if skin else 4.8
        paint = mix("MULTIPLY", paint, ao.outputs[0], 0.35 if skin else 0.56, 465, 440)
        if not (skin or hair):
            # In model centimetres. Uneven vat dye, small hide pores, brushed alloy.
            grain = node("TexNoise", 250, 30)
            grain.inputs["Scale"].default_value = 1.8 if leather else 4
            grain.inputs["Detail"].default_value = 2
            pos = geom.outputs["Position"]
            if metal > .22:
                brush = node("VectorMath", 15, -235)
                brush.operation = 'MULTIPLY'
                feed(brush.inputs[0], pos)
                feed(brush.inputs[1], (.22,.3,2.5))
                pos = brush.outputs[0]
            feed(grain.inputs[0], pos)
            flecks = calc("MULTIPLY", grain.outputs[0], 2, 460, 15)
            paint = mix("MULTIPLY", paint, flecks, .34 if leather else .24, 680, 410)
            if fabric or leather or metal > .22:
                dye = node('TexNoise', 465, -245)
                dye.inputs['Scale'].default_value = .26
                dye.inputs['Detail'].default_value = 4
                feed(dye.inputs[0], geom.outputs['Position'])
                wash = calc('MULTIPLY', dye.outputs[0], 2, 680, -225)
                paint = mix('MULTIPLY', paint, wash, .38, 900, 405)
        # Taper ink on curved edges. Keep the graphic eye layers unlit.
        ink = calc("POWER", grazing, 4 if skin else 3, 920, 30)
        paint = mix('MULTIPLY', paint, (.27,.19,.35,1), ink, 1130, 410)
        # A separate warm key for the optional editorial lighting setup.
        grade = node('RGB', 1130, 160)
        grade.name = 'Key tint'
        grade.outputs[0].default_value = (1,1,1,1)
        paint = mix('MULTIPLY', paint, grade.outputs[0], 1, 1350, 410)
    # Compensate the direct light in lit areas. Occluders remove just that
    # component, leaving a cool painted shadow and preserving the bands.
    m.cycles.emission_sampling = 'NONE'
    emission = node("Emission", 1980, 440)
    output = node("OutputMaterial", 2420, 440)
    if glow or eyes:
        feed(emission.inputs[0], paint)
        shader = emission.outputs[0]
    else:
        weight = (.45,.59,.53,1) if skin else (.52,.54,.46,1)
        bounce = mix('MULTIPLY', paint, weight, 1, 1560, 190)
        lambert = calc('MAXIMUM', cosine, 0, 1350, -100)
        indirect = mix('SUBTRACT', paint, bounce, lambert, 1770, 440)
        feed(emission.inputs[0], indirect)
        diffuse = node('BsdfDiffuse', 1980, 185)
        feed(diffuse.inputs[0], bounce)
        add = node('AddShader', 2210, 440)
        feed(add.inputs[0], emission.outputs[0])
        feed(add.inputs[1], diffuse.outputs[0])
        shader = add.outputs[0]
    emission.inputs[1].default_value = glow if glow else 1.0
    tree.links.new(shader, output.inputs['Surface'])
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
