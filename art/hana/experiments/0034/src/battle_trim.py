"""Refit the stamped emblem, leather pad and welt to Hana's relaxed hands."""
import bpy
import bmesh
from mathutils.bvhtree import BVHTree


def _gauntlet(side):
    items = bpy.context.scene.objects
    hand = items['Glove.' + side]
    pad = items['Glove • pad.' + side]
    emblem = items['Glove • chevrons.' + side]
    # In the source block all three local spaces coincide. Obtain the
    # subdivided hand surface, not the control cage below the topstitch.
    surface = BVHTree.FromObject(hand, bpy.context.evaluated_depsgraph_get())
    for vertex in pad.data.vertices:
        point, normal, _, _ = surface.find_nearest(vertex.co)
        row, col = divmod(vertex.index, 5)
        crown = .065 if 0 < row < 4 and 0 < col < 4 else 0
        vertex.co = point + normal * (.144 + crown)
    pad.modifiers['Lining'].thickness = .238
    pad.data.update()

    # The outline follows the new cut edge, including the two slanted tips.
    trim = next(o for o in items if o.name.startswith('Glove • piping')
                and (o.data.splines[0].bezier_points[0].co.x > 0) == (side == 'L'))
    edge = [0,5,10,15,20,21,22,23,24,19,14,9,4,3,2,1]
    for pt, idx in zip(trim.data.splines[0].bezier_points, edge, strict=True):
        v = pad.data.vertices[idx]
        pt.co = v.co + .016 * v.normal

    # Bend each broad arm of the chevron across the leather's curvature.
    # The two short ends of each arm retain their original width.
    bm = bmesh.new()
    bm.from_mesh(emblem.data)
    spans = [e for e in bm.edges if e.calc_length() > 1.25]
    bmesh.ops.subdivide_edges(bm, edges=spans, cuts=1, use_grid_fill=True)
    face = BVHTree.FromPolygons([v.co for v in pad.data.vertices],
                                [f.vertices[:] for f in pad.data.polygons])
    for v in bm.verts:
        p, n, _, _ = face.find_nearest(v.co)
        v.co = p + .079*n
    bm.to_mesh(emblem.data)
    bm.free()
    emblem.modifiers['Lining'].thickness = .118
    emblem.data.update()


def refine():
    bpy.context.view_layer.update()
    for side in ('L', 'R'):
        _gauntlet(side)
    bpy.context.view_layer.update()
