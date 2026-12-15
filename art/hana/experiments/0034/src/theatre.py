"""Camera-aligned cyc, engraved metal surround and floor. Pure Blender geometry.
These are set pieces for the two review cameras, never part of the saved masters.
"""
from contextlib import contextmanager
from math import sin, cos, exp, tau
from mathutils import Vector
import bpy
from presentation import ink, set_piece
import kit
import npr


def configure(angles,hero):
    angles['hero']=(24,-13,140,75) if hero=='mechanic' else (-31,-11,140,74)
    angles['stage']=(-20,4,84,190) if hero=='masked' else (16,4,84,190)


def backdrop(scene,close):
    camera=scene.camera
    field=camera.data.ortho_scale
    def at(x,y,d=0.):
        return camera.matrix_world@Vector((x*field,y*field,-600+d))
    # Plum photographic background. A band of warm light brushes the hair
    # from behind, above the stage. Colours are specified in linear light.
    points,faces,colors=[],[],[]
    cy=.147 if close else .218
    n=92
    for j in range(n+1):
        for i in range(n+1):
            x,y=(i/n-.5)*1.01,(j/n-.5)*1.01
            u=y-cy
            points.append(at(x,y))
            back=exp(-9*(x+.1)**2-6*(u+.09)**2)
            key=exp(-16*(x+.206)**2-19*(u-.109+.4*x)**2)
            side=exp(-31*(x-.25)**2-8*(u+.214)**2)
            band=exp(-85*(y+.39)**2) if not close else 0.
            colors.append((.009+.21*back+.65*key+.074*side+.113*band,
                           .006+.093*back+.414*key+.083*side+.058*band,
                           .022+.16*back+.252*key+.176*side+.097*band,1))
            if i*j:
                k=len(points)-1
                faces.append((k-n-2,k-n-1,k,k-1))
    m=ink('Studio | dusk','FFFFFF')
    bg=set_piece(kit.mesh('Studio | Wash',points,faces,m))
    attr=bg.data.color_attributes.new(name='Backdrop',type='FLOAT_COLOR',domain='POINT')
    for v,c in zip(attr.data,colors):
        v.color=c
    tree=m.node_tree
    grad=tree.nodes.new('ShaderNodeVertexColor')
    grad.layer_name=attr.name
    tree.links.new(grad.outputs[0],tree.nodes.get('Emission').inputs[0])
    gold=ink('Studio | brass','F4CA94')
    patina=ink('Studio | muted bronze','B98775')
    r=.293 if close else .179
    def mark(t,rad):
        return at(cos(t)*rad,cy+sin(t)*rad,1.)
    def arc(radius,start,span,width,pigment):
        trace=[mark(tau*(start+span*i/80),radius) for i in range(81)]
        set_piece(kit.path('Studio | Inlay',trace,pigment,width*field,resolution=1))
    arc(r,.027,.446,.00087,gold)
    arc(r,.527,.446,.00087,gold)
    arc(r+.009,.055,.39,.00037,patina)
    arc(r+.009,.555,.39,.00037,patina)
    for side in (1,-1):
        # A hollow diamond repeats the small insignia on the gauntlet.
        pts=[at(side*(r+x),cy+y,2) for x,y in [(0,.019),(.009,0),(0,-.019),(-.009,0)]]
        set_piece(kit.path('Studio | Lozenge',pts,gold,.00078*field,cyclic=True,resolution=1))
        for i in range(4):
            rad=r+.017+i*.009
            arc(rad,-.005 if side==1 else .495,.010,.00052,patina)
    if close:
        return
    # A shallow dais with inlaid rings. Darken the ground at boot contact
    # using a real Cycles AO lookup against the soles.
    stone=ink('Studio | obsidian','41394E')
    graph=stone.node_tree
    ao=graph.nodes.new('ShaderNodeAmbientOcclusion')
    ao.inputs['Distance'].default_value=6
    ao.inputs['Color'].default_value=kit.linear('41394E')
    ao.samples=5
    graph.links.new(ao.outputs[0],graph.nodes.get('Emission').inputs[0])
    edge=ink('Studio | lacquer','201828')
    for rad,z,depth,mat in [(47,-2.1,1.6,edge),(46.8,-1.28,.17,patina),(46,-.68,1.14,stone)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=144,radius=rad,depth=depth,location=(0,0,z))
        kit.assign(bpy.context.object,mat)
    for rad in (39,41,45.7):
        pts=[(rad*cos(i*tau/96),rad*sin(i*tau/96),-.095) for i in range(96)]
        kit.path('Studio | Brass rim',pts,patina,.086,cyclic=True)


@contextmanager
def set_up(scene,label,hero):
    original=set(scene.objects)
    value=bpy.data.node_groups[npr.GROUP].nodes['Studio'].outputs[0]
    old=value.default_value
    try:
        value.default_value=.31 if hero=='masked' else .92
        backdrop(scene,label=='hero')
        yield
    finally:
        value.default_value=old
        for obj in set(scene.objects)-original:
            bpy.data.objects.remove(obj,do_unlink=True)
