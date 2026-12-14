"""Faceted brush marks drawn in the UV grid of Hana's existing shoulder cloth.

The small vector paths follow warp/weft units, not pixels in a particular view.
Clip to the existing triangles so all angles see the same ink on the cloth.
"""
from math import floor, ceil
import bpy
from mathutils import Vector
from kit import mat, mesh


def _clip(poly, edge):
    """Half-plane clip of a convex stroke segment in the fabric pattern."""
    output = []
    for a,b in zip(poly[-1:]+poly,poly):
        fa,fb = edge(*a),edge(*b)
        if (fa<0) != (fb<0):
            t = fa/(fa-fb)
            output.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
        if fb >= 0:
            output.append(b)
    return output


class Brush:
    def __init__(self, name, inks, hood=False):
        self.source = bpy.data.objects[name]
        data = self.source.data
        data.calc_loop_triangles()
        self.inks = inks
        self.points, self.faces, self.slots = [], [], []
        self.cells = {}
        self.height = .022 if hood else -.093
        # Separate pigment layers by tenths of a millimetre to prevent z-fighting.
        self.layers = [[v.co.copy()+(self.height+gap)*v.normal for v in data.vertices]
                       for gap in ((0,.012,.023) if hood else (0,-.013,-.025))]
        # The hood's outer grid is 61 × 25 with a welded last row. Stay clear
        # of that seam, the internal shell and the return at the lower brim.
        for tri in data.loop_triangles:
            abc = tuple(tri.vertices)
            if hood and max(abc)>=61*24:
                continue
            uv = [(k%61,k//61) if hood else divmod(k,11) for k in abc]
            x0,y0 = uv[0]
            dx1,dy1 = uv[1][0]-x0,uv[1][1]-y0
            dx2,dy2 = uv[2][0]-x0,uv[2][1]-y0
            det = dx1*dy2-dx2*dy1
            key = (min(x for x,y in uv),min(y for x,y in uv))
            def bary(x,y,x0=x0,y0=y0,dx1=dx1,dy1=dy1,dx2=dx2,dy2=dy2,det=det):
                x,y = x-x0,y-y0
                b,c = (x*dy2-y*dx2)/det,(y*dx1-x*dy1)/det
                return (1-b-c,b,c)
            self.cells.setdefault(key,[]).append((abc,bary))

    def mark(self, pigment, *knots):
        """Each knot gives the horizontal grid line, centre and full width."""
        table = {}
        for (x,y,w),(u,v,r) in zip(knots,knots[1:]):
            outline = [(x,y-w/2),(u,v-r/2),(u,v+r/2),(x,y+w/2)]
            for i in range(floor(x),ceil(u)):
                for j in range(floor(min(y-w/2,v-r/2)),ceil(max(y+w/2,v+r/2))):
                    for abc,bary in self.cells.get((i,j),[]):
                        piece = outline
                        for k in range(3):
                            piece = _clip(piece,lambda a,b:bary(a,b)[k])
                        if len(piece)<3:
                            continue
                        polygon = {}
                        for a,b in piece:
                            key = (round(a,5),round(b,5))
                            if key not in table:
                                weight = bary(a,b)
                                polygon[key] = sum((self.layers[pigment][k]*s for k,s in zip(abc,weight)),Vector())
                            else:
                                polygon[key] = self.points[table[key]]
                        if len(polygon)<3:
                            continue
                        q = list(polygon.values())
                        if any((q[n]-q[0]).cross(q[n+1]-q[0]).length<2e-7 for n in range(1,len(q)-1)):
                            continue
                        for key,pt in polygon.items():
                            if key not in table:
                                table[key]=len(self.points)
                                self.points.append(pt)
                        indices = tuple(table[key] for key in polygon)
                        self.faces.append(indices[::-1] if self.height<0 else indices)
                        self.slots.append(pigment)

    def finish(self):
        ob = mesh('Fold • brush / '+self.source.name,self.points,self.faces,self.inks,smooth=False)
        ob.data.polygons.foreach_set('material_index',self.slots)
        ob.visible_shadow=False
        for col in list(ob.users_collection):
            col.objects.unlink(ob)
        self.source.users_collection[0].objects.link(ob)
        ob.parent=self.source


def _shawl(inks):
    # The compressed shadows converge on the bronze ring, breaking up into
    # narrow tapered crease strokes as the tension eases towards the arm.
    b=Brush('Shawl • neck',inks)
    b.mark(0,(10,5,0),(15,3.9,.56),(19,4.3,.47),(24,5.2,1.3),(30,5.8,1.32),
           (32,6.1,.42),(34.4,6.25,.69),(38,7.8,0))
    b.mark(0,(11,5.65,0),(15,5.88,.42),(19.6,6.88,1.7),(21,7.04,.55),
           (27,7.38,.35),(34,7.2,.71),(37.9,7.96,0))
    b.mark(0,(19,1.25,0),(23,2.1,.9),(24,2.71,.38),(29.5,4.42,0))
    b.mark(1,(13,5.5,0),(17,6.09,.135),(20,6.62,.082),(23.5,7.09,0))
    b.mark(1,(25,4.45,0),(31,5.44,.23),(33,5.76,.18),(36.8,7.1,0))
    b.mark(1,(18.5,9.32,0),(22,9.85,.18),(29,9.89,.09),(35,9.93,0))
    b.mark(2,(7,3,0),(14,2.32,.43),(19,2.43,.29),(20,2.45,0))
    b.mark(2,(14,6.25,0),(18,7.84,.39),(24,8.74,0))
    b.mark(2,(19,3.44,0),(20.1,3.61,.14),(22.5,4.1,0))
    b.mark(2,(27.4,8.2,0),(29,8.2,.18),(33,8.17,0))
    b.finish()

    b=Brush('Shawl • middle',inks)
    b.mark(0,(10,5.3,0),(15,5.91,1.72),(20,6.4,1.9),(26,6.7,2.37),
           (29.8,6.89,1.11),(33,7.56,1.37),(39,9.34,0))
    b.mark(1,(10,5.78,0),(20,6.73,.16),(27,7.25,.23),(33,7.72,0))
    b.mark(0,(11,8.81,0),(17,8.37,.96),(21,8.59,.18),(29,8.48,0))
    b.mark(2,(9,7.44,0),(12,7.49,.27),(19,7.39,0))
    b.mark(2,(14,9.51,0),(20,9.18,.23),(25,9.18,.17),(31,9.55,0))
    b.finish()
    b=Brush('Shawl • lower',inks)
    b.mark(0,(10,6.3,0),(20,6.24,1.22),(27,6.9,.29),(37,7.46,0))
    b.mark(1,(12,6.42,0),(17,6.54,.16),(24.3,6.71,0))
    b.finish()
    b=Brush('Shawl • diagonal tail',inks)
    b.mark(0,(4,2.2,0),(10,3.9,1.46),(18,4.61,.97),(21.1,4.33,.56),(33,2.36,0))
    b.mark(1,(13,3.96,0),(21,4.16,.21),(28,3.5,0))
    b.mark(2,(13,1.52,0),(18,1.57,.33),(23,1.38,0))
    b.finish()


def _gathers(inks,masked):
    for i in range(3):
        name=('Battle mantle' if masked else 'Shawl')+' • gathered pleat'
        b=Brush(name+(f'.{i:03}' if i else ''),inks)
        if i==0:
            b.mark(0,(4,8.8,0),(12,7.44,.28),(18,7.36,.95),(26,7.97,.58),(31,9,0))
            b.mark(1,(8,7.91,0),(16,7.44,.19),(19,7.23,0))
            b.mark(2,(9,8.63,0),(13,8.28,.11),(15,8.31,0))
        elif i==1:
            b.mark(0,(4,8.18,0),(10,6.94,.55),(16,6.7,.91),(23.1,6.1,.72),(31.7,4.34,0))
            b.mark(1,(7,7.41,0),(14,6.77,.18),(22,6.34,0))
            b.mark(0,(15,9.4,0),(20,8.38,.27),(24,8.11,.49),(28,8.62,0))
            b.mark(2,(10,7.72,0),(14,7.5,.18),(18,7.49,0))
            b.mark(2,(25,7.3,0),(27,7.63,.16),(29,7.6,0))
        else:
            b.mark(0,(4,6.73,0),(11,5.44,.48),(18,4.73,1.6),(22.4,4.41,.81),
                   (24.1,4.33,1.22),(26.9,4.81,.72),(31,5.14,0))
            b.mark(1,(6,6.3,0),(12,5.64,.17),(18,5.03,0))
            b.mark(0,(5,8.73,0),(14,7.54,.44),(21,7.2,.39),(26,6.6,0))
            b.mark(2,(10,6.41,0),(15,6.14,.23),(23,5.69,0))
            b.mark(2,(20,8.71,0),(23,8.73,.18),(26,9.01,0))
        b.finish()


def _hood(inks):
    b=Brush('Cowl | bias-cut outer and lining',inks,True)
    # One heavier bank across the turned-away side of the hood. The other
    # side catches shorter dry highlights where the bias creases pinch.
    b.mark(0,(7,9.86,0),(10,8.03,.75),(13,6.06,.83),(17,4.44,.5),(20,1.15,0))
    b.mark(0,(14,10.51,0),(18,8.63,1.27),(21,6.94,.98),(24,4.15,0))
    b.mark(0,(17,12.4,0),(21.1,10.41,.88),(23,8.97,.43),(27.42,4.21,0))
    b.mark(1,(21,7.53,0),(24,4.84,.15),(27,1.21,0))
    b.mark(2,(19,4.57,0),(20.6,4.35,.23),(23,2.34,0))
    b.mark(2,(22,10.4,0),(24,7.5,.4),(25,7.21,.15),(27.5,5.4,0))
    b.mark(0,(34.3,3.41,0),(36,5.61,.32),(40,7.45,.84),(42,7.83,.57),(49,11.3,0))
    b.mark(0,(36.3,.64,0),(38.4,2.49,.68),(41,3.77,.49),(43,4.36,0))
    b.mark(0,(40,1.6,0),(44,2.07,.37),(48,3.47,.86),(53,4.64,1.28),(57,6.23,0))
    b.mark(1,(36,5.09,0),(40,7.55,.16),(43,8.14,0))
    b.mark(1,(43,2.45,0),(47,2.92,.18),(51,4.56,0))
    b.mark(2,(32,4.81,0),(34,5.63,.27),(36.42,7.35,0))
    b.mark(2,(42,4.91,0),(44,5.23,.24),(49,8.94,0))
    b.finish()


def _tuck():
    # Underturn the upper edge of the broad shawl into the stand collar.
    # This closes the daylight slit visible in the old three-quarter view.
    neck=bpy.data.objects['Shawl • neck']
    pts,quads=[],[]
    for i in range(27):
        start=neck.data.vertices[i*11].co.copy()
        end=Vector((start.x*.46,start.y*.72,137.35))
        pts.extend([start,start.lerp(end,.22)+Vector((0,0,.26)),
                    start.lerp(end,.67)+Vector((0,0,.52)),end])
        if i:
            for k in range(3):
                a=(i-1)*4+k
                quads.append((a,a+1,a+5,a+4))
    ob=mesh('Mantle • folded lining',pts,quads,bpy.data.materials['Mantle • deep plum'])
    for col in list(ob.users_collection):
        col.objects.unlink(ob)
    neck.users_collection[0].objects.link(ob)
    ob.parent=neck


def refine(masked):
    inks=[mat('Fold • '+name,rgb,glow=1) for name,rgb in
          [('shadow','2F1E39'),('ink','150E22'),('light','795977')]]
    if masked:
        # Turn the lower ends of the leather tabs back into the cloth.
        # The studs are seated on the raised face of the fastening.
        for suffix in ('','.001'):
            tab=bpy.data.objects['Mantle • leather tab'+suffix]
            for v in tab.data.vertices:
                v.co.y=(-11.43,-12.25,-11.89,-10.88,-8.21)[v.index%5]
            tab.data.update()
            bpy.data.objects['Mantle • bronze rivet'+suffix].location.y=-12.39
        _hood(inks)
    else:
        _tuck()
        _shawl(inks)
    _gathers(inks,masked)
