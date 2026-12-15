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
    # Keep tonal separation along adjacent materials, especially at the jaw.
    inks = [ink_material('Ink | '+k,c) for k,c in
            [('skin','673441'),('hair','211326'),('textile','2A1A2F')]]
    strength = .078
    for obj in list(scene.objects):
        name = obj.name
        # Dark underlayers and little knot folds already meet bordering
        # pigment. Only the dominant silhouettes get a second mesh.
        if obj.type != 'MESH' or ('gathered pleat' in name and not name.endswith('pleat')):
            continue
        if name.startswith(('Hana • facial sculpt','Hana • auricle','Hana • neck')):
            kind=0
        elif name.startswith(('Hair Fringe','Hair Coiled')):
            kind=1
        elif name.startswith(('Cowl | bias','Shawl •','Brooch • chased','Pauldron • tiger',
                              'Battle mantle','Stand collar')):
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
        if name == 'Hana • neck':
            # Close the two ends inside the head and below the jacket.
            bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0)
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
            if name.startswith(('Brooch','Pauldron')):
                width*=.56
            if name.startswith('Pauldron'):
                # Taper the inner return where the plates tuck into the strap.
                width*=max(.16,min(1.,(-x-13.4)*.56))
            if kind==1 and v.link_edges:
                width*=min(1.,min(e.calc_length() for e in v.link_edges)*4.)
            # Taper light-facing edges and break the dry-brush line with the form.
            width*=1-.29*v.normal.z+.12*v.normal.x
            width*=.96+.13*sin(x*2.1+z*1.35)+.055*sin(z*4-y)
            # At the inside nape seam both bias panels turn back sharply.
            if name.startswith("Cowl | bias") and y>11 and abs(x)<1 and z>162:
                width*=.08
            # Hold the line inside the available radius of tight bevels.
            local=min(e.calc_length() for e in v.link_edges)
            offsets.append((v,v.normal*min(width*strength,local*.23)))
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

        # The hero stays intact. Bake a cheaper silhouette only on smooth
        # large surfaces where the faceted chords remain under the pigment.
        if kind == 0 and len(mesh.vertices)>600:
            reduce=line.modifiers.new('Silhouette budget','DECIMATE')
            reduce.ratio=.58
            graph=bpy.context.evaluated_depsgraph_get()
            candidate=bpy.data.meshes.new_from_object(line.evaluated_get(graph))
            line.modifiers.remove(reduce)
            line.data=candidate
            bpy.data.meshes.remove(mesh)
            candidate.name='Contour | '+name
