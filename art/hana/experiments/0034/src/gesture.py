"""Hana 003.4 · Resting arm shape. Spatial edits shared by skin, seams and nails."""
import bpy
from math import cos, sin, exp
from mathutils import Vector
from arms import WRIST, DOWN, WIDTH, BACK


def _blend(t):
    t = min(1.0, max(0.0, t))
    return t*t*(3-2*t)


def _shape(point, masked):
    side = 1 if point.x > 0 else -1
    p = Vector((abs(point.x), point.y, point.z))
    if p.z < 104:
        hand = p - WRIST
        s = DOWN.dot(hand)
        cross = WIDTH.dot(hand)
        # Relaxation increases from index to little finger. The bend starts
        # past the thumb. Nail plates follow the very same intrinsic field.
        arc = max(0, (s-8.65)/6.4)
        curl = arc**1.67 * (1.21+.13*cross)
        p -= BACK*curl + DOWN*(curl*.36)
        root = _blend((s+8.0)/11)
        p -= WIDTH*(cross*(.043*root-.13*_blend((s-8)/8)))
        # Gently narrow the carpus, leaving clearance inside the cuff.
        if not masked:
            p -= BACK*(BACK.dot(hand)*.064*exp(-((s+1.3)/4.3)**2))
    x,y,z = p
    # Rotate first at the elbow. Blend the angled sleeve cuts over a wide
    # support rather than leaving an abrupt hinge in the rolled fabric.
    along = (111-z)*.918 + (x-26)*.397
    angle = (.109-.012*side)*_blend((along+7.4)/14)
    x,z = 26 + cos(angle)*(x-26)+sin(angle)*(z-111), 111 + cos(angle)*(z-111)-sin(angle)*(x-26)
    # The hidden shoulder cap stays seated. Only a little of the outer
    # biceps turns under the mantle. The forearm then falls almost vertical.
    angle = .185*_blend((138-z)/22)
    x,z = 17 + cos(angle)*(x-17)+sin(angle)*(z-135), 135 + cos(angle)*(z-135)-sin(angle)*(x-17)
    # Slightly retract the elbow and let the palm roll forward in profile.
    y += .76*exp(-((z-112)/10.6)**2)-(.91-.19*side)*_blend((106-z)/16)
    return Vector((side*x,y,z))


def refine(masked):
    for ob in bpy.data.collections['Arms'].objects:
        if ob.type == 'MESH':
            for v in ob.data.vertices:
                v.co = _shape(v.co, masked)
            ob.data.update()
        elif ob.type == 'CURVE':
            for spline in ob.data.splines:
                for point in spline.points:
                    point.co = (*_shape(point.co.xyz, masked), point.co.w)
                for point in spline.bezier_points:
                    a,b,c = [_shape(p,masked) for p in (point.handle_left,point.co,point.handle_right)]
                    point.co,point.handle_left,point.handle_right = b,a,c
    bpy.context.view_layer.update()
