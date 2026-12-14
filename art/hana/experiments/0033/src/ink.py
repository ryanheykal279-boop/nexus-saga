"""Inverted silhouettes in a dedicated removable collection. Width in cm."""
import bpy
import bmesh
from math import sin
from kit import linear


def ink_material(name, pigment):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = linear(pigment)
    m.cycles.emission_sampling = 'NONE'
    t = m.node_tree
    t.nodes.clear()
    def node(typ,x,y):
        n = t.nodes.new('ShaderNode'+typ)
        n.location=x,y
        return n
    ink = node('Emission',-50,160)
    ink.inputs[0].default_value=m.diffuse_color
    clear = node('BsdfTransparent',-50,0)
    clear.inputs[0].default_value=(1,1,1,1)
    geo = node('NewGeometry',-300,400)
    mix = node('MixShader',175,250)
    out = node('OutputMaterial',430,250)
    for i,src in enumerate((geo.outputs['Backfacing'],ink.outputs[0],clear.outputs[0])):
        t.links.new(src,mix.inputs[i])
    t.links.new(mix.outputs[0],out.inputs[0])
    return m


def apply(scene,style):
    collection = bpy.data.collections.new('Ink | inverted hulls')
    scene.collection.children.link(collection)
    inks = [ink_material('Ink | '+k, c) for k,c in zip(('skin','hair','textile'),
              {'A':('592D31','19101F','271B2C'),'B':('603038','170E23','221629'),
               'C':('48212C','130E18','170F21')}[style])]
    strength = {'A':.067,'B':.059,'C':.098}[style]
    for obj in list(scene.objects):
        name = obj.name
        if obj.type != 'MESH':
            continue
        if name.startswith(('Hana • facial sculpt','Hana • auricle','Hana • neck')):
            kind=0
        elif name.startswith(('Hair Swept','Hair Fringe','Hair Coiled')):
            kind=1
        elif name.startswith(('Cowl | bias','Shawl •','Brooch • chased','Pauldron • tiger',
                              'Battle mantle','Stand collar','Mantle • clasp','Cowl • trailing')):
            kind=2
        else:
            continue
        bm=bmesh.new()
        ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        src=ev.to_mesh()
        bm.from_mesh(src)
        ev.to_mesh_clear()
        # Open highlight ribbons and free ink strokes do not need an outline.
        if kind==1:
            strokes=[v for v in bm.verts if v.is_boundary]
            bmesh.ops.delete(bm, geom=strokes,context='VERTS')
        if not bm.faces:
            bm.free()
            continue
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.normal_update()
        offsets=[]
        for v in bm.verts:
            x,y,z=v.co
            width = (.88 if kind==0 else .68 if kind==1 else 1.)
            if kind==0 and z>150 and y < -7.5:
                width*=.72
            if 'Brooch' in name:
                width*=.56
            if kind==1 and v.link_edges:
                width*=min(1.,min(e.calc_length() for e in v.link_edges)*4.)
            # Taper light-facing edges and break the dry-brush line with the form.
            width*=1-.29*v.normal.z+.12*v.normal.x
            if style=='C':
                width*=.92+.19*sin(x*2.7+z*1.9)+.14*sin(z*4-y)
            offsets.append((v,v.normal*width*strength))
        for v,off in offsets:
            v.co+=off
        bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
        for f in bm.faces:
            f.material_index=0
        mesh=bpy.data.meshes.new('Contour | '+name)
        bm.to_mesh(mesh)
        bm.free()
        mesh.materials.append(inks[kind])
        line=bpy.data.objects.new(mesh.name,mesh)
        collection.objects.link(line)
        line.matrix_world=obj.matrix_world.copy()
        line.visible_shadow=False
        line.visible_diffuse=False
        line.display_type='WIRE'
        line['origin_mesh']=name
        line['role']='Render only. Refresh from source after sculpting.'
