"""Build new phase 002.3 training geometry. Run from the repository root with Blender 4.3."""
import math
from math import sin, cos, tau
from pathlib import Path
from random import Random

import bmesh
import bpy
from mathutils import Euler, Vector

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "assets/models"
rng = Random(23)
vertices, faces, colors, groups = [], [], [], {}
bone = "Core"


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    vertices.clear()
    faces.clear()
    colors.clear()
    groups.clear()


def shape(loc, points, polygons, color, rot=(0, 0, 0)):
    # Design coordinates are Godot world coordinates. GLB converts Blender Z-up back to Y-up.
    transform = Euler(rot).to_matrix()
    first = len(vertices)
    for point in points:
        x, y, z = Vector(loc) + transform @ Vector(point)
        vertices.append((x, -z, y))
    groups.setdefault(bone, []).extend(range(first, len(vertices)))
    colors.extend([color] * len(points))
    faces.extend(tuple(first + i for i in face) for face in polygons)


def box(loc, size, color, rot=(0, 0, 0)):
    x, y, z = (s / 2 for s in size)
    points = [(i*x, j*y, k*z) for j in (-1, 1) for i, k in [(-1,-1), (1,-1), (1,1), (-1,1)]]
    quads = [(i, (i+1)%4, (i+1)%4+4, i+4) for i in range(4)]
    shape(loc, points, quads + [(0,1,2,3), (4,5,6,7)], color, rot)


def lathe(loc, rings, color, n=8, rot=(0, 0, 0), aspect=1):
    points, polys = [], []
    for row, (height, radius) in enumerate(rings):
        for j in range(n):
            angle = tau*(j + 0.5)/n
            points.append((radius*cos(angle), height, radius*sin(angle)*aspect))
            if row:
                i = (row-1)*n+j
                k = (row-1)*n+(j+1)%n
                polys.append((i, k, k+n, i+n))
    polys += [tuple(range(n)), tuple(range(len(points)-n, len(points)))]
    shape(loc, points, polys, color, rot)


def mesh_object(name):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(mesh)
    bm.free()
    attr = mesh.color_attributes.new(name="Tint", type="BYTE_COLOR", domain="POINT")
    for i, code in enumerate(colors):
        attr.data[i].color_srgb = [v/255 for v in bytes.fromhex(code)] + [1]
    mesh.color_attributes.active_color = attr
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def save(name):
    bpy.ops.export_scene.gltf(filepath=str(MODELS / (name + ".glb")), export_format="GLB",
                              export_vertex_color="ACTIVE", export_yup=True,
                              export_animation_mode="ACTIONS", export_force_sampling=True)


def spirit():
    global bone
    reset()
    ink, white, gold, accent = "182447", "fff6df", "ffba52", "13f2e0"
    bone = "Core"
    lathe((0, 0.9, 0), [(-0.62,0.04), (-0.18,0.38), (0.26,0.27)], ink)
    lathe((0, 0.9, 0), [(-0.45,0.06), (-0.08,0.4), (0.14,0.32)], accent)
    lathe((0, 1, 0), [(-0.2,0.36), (0.05,0.49), (0.16,0.37)], gold)
    lathe((0, 1.46, 0), [(-0.39,0.36), (-0.15,0.56), (0.24,0.55), (0.47,0.24)], white)
    lathe((0, 1.48, 0.28), [(-0.31,0.24), (0,0.55), (0.19,0.43)], ink, aspect=0.65)
    box((0,1.8,0.5), (0.23,0.23,0.08), gold, (0,0,0.785))
    for sign in (-1,1):
        box((sign*0.206,1.51,0.593), (0.238,0.078,0.05), accent, (0,sign*0.24,sign*0.38))
        lathe((sign*0.36,1.84,0), [(-0.18,0.24), (0.48,0.01)], ink, 4, (0,0,-sign*0.39))
        lathe((sign*0.4,1.92,0.09), [(-0.1,0.137), (0.33,0.012)], gold, 4, (0,0,-sign*0.39))
        bone = "Wing.L" if sign == 1 else "Wing.R"
        for i in range(3):
            lathe((sign*(0.64+i*0.15), 1.18+i*0.23, -0.29-i*0.09),
                  [(-0.58,0.02), (0.08,0.19), (0.44,0.01)], [accent, ink, white][i],
                  4, (-0.3,0,-sign*(0.52+0.16*i)))
        box((sign*0.71,1.16,0), (0.24,0.24,0.24), gold, (0,0,0.785))
        bone = "Core"
    model = mesh_object("Spirit")
    bpy.ops.object.armature_add(enter_editmode=True)
    rig = bpy.context.object
    rig.name = "SpiritRig"
    core = rig.data.edit_bones[0]
    core.name = "Core"
    core.head, core.tail = (0,0,0), (0,0,1)
    for name, x in [("Wing.L", 0.46), ("Wing.R", -0.46)]:
        wing = rig.data.edit_bones.new(name)
        wing.head, wing.tail, wing.parent = (x,0,1), (x*2,0,1), core
    bpy.ops.object.mode_set(mode="OBJECT")
    model.parent = rig
    model.modifiers.new("Skin", "ARMATURE").object = rig
    for name, indices in groups.items():
        model.vertex_groups.new(name=name).add(indices, 1, "REPLACE")
    rig.animation_data_create()
    for clip, frames, lift, angle in [("Idle",48,0.13,0.22), ("Move",24,0.08,0.5), ("Cast",10,0.27,0.92)]:
        action = bpy.data.actions.new(clip)
        action.use_fake_user = True
        rig.animation_data.action = action
        for frame, weight in [(0,0), (frames//2,1), (frames,0)]:
            for joint in rig.pose.bones:
                joint.rotation_mode = "XYZ"
                if joint.name == "Core":
                    joint.location = (0, lift*weight, 0)
                    joint.rotation_euler.x = -0.28 if clip == "Move" else 0.0
                else:
                    joint.rotation_euler.z = angle*weight
                joint.keyframe_insert("location", frame=frame)
                joint.keyframe_insert("rotation_euler", frame=frame)
    bpy.context.scene.frame_set(0)
    bpy.context.scene.render.fps = 24
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "art/training_spirit.blend"))
    save("training_spirit")


def tree(x, z, scale):
    bark = "573448"
    for sign in (-1,1):
        lathe((x+sign*0.42*scale, 1.55*scale, z),
              [(-1.15*scale,0.19*scale),(1.15*scale,0.08*scale)], bark, 6, (0,0,-sign*0.61))
    lathe((x,0,z), [(0,0.36*scale), (2.7*scale,0.12*scale)], bark, 7)
    for j in range(19):
        a = j*2.4
        dist = (j/19)**0.45 * scale * 1.65
        r = rng.uniform(0.72,1.19)*scale
        pos = (x+cos(a)*dist, 3.7*scale-dist*0.56 + rng.uniform(-0.3,0.3), z+sin(a)*dist)
        lathe(pos, [(-0.56*r,0.27*r),(-0.2*r,r),(0.31*r,0.87*r),(0.58*r,0.33*r)],
              rng.choice(["ff92b1","ffbed1","fc83a2","ffd0da","f66a98"]), 7,
              (rng.uniform(-0.28,0.28), a, 0.1))


def lantern(x,z):
    for h, w, d, color in [(0.19,0.72,0.38,"36485b"), (0.58,0.32,0.55,"526177"),
                            (0.9,0.69,0.16,"273348"), (1.21,0.43,0.47,"ffdf88")]:
        box((x,h,z),(w,d,w),color)
    lathe((x,1.41,z), [(0,0.67),(0.34,0.15),(0.5,0.08)],"263953",4)
    for dx in (-0.215,0.215):
        for dz in (-0.215,0.215):
            box((x+dx,1.19,z+dz),(0.05,0.54,0.05),"a54439")


def courtyard():
    reset()
    # Stone walkway, edge bands, moss and hand-laid brass insets.
    box((0,-0.64,0),(33.5,1,14.4),"3c6269")
    for x in range(-8,9):
        for z in range(-3,4):
            tint = rng.choice(["a8c8c4","a1c4c1","afd0c8","b5d2ca","b3cfca"])
            box((2*x,-0.095,2*z),(1.978,0.18,1.978),tint)
    for s in [-1,1]:
        box((0,-0.12,7.6*s),(34,0.28,2.4),"5d9f7a")
        box((0,0.012,6.56*s),(34,0.045,0.51),"506e78")
        for r in [6.25,6.71]:
            box((0,0.045,r*s),(34,0.045,0.065),"e9cb83")
        for x in range(-16,17,2):
            box((x,0,7.91*s),(1.95,0.54,0.72),"496476")
            box((x,0.28,7.91*s),(1.94,0.13,0.78),"77939a")
            if x % 4 == 0:
                box((x,0.45,8*s),(0.44,1.15,0.5),"475272")
                box((x,1.04,8*s),(0.58,0.13,0.6),"edba6f")
        for x in [-13,-4,4,13]:
            lantern(x, 7.08*s)
        for x in [-15.5,-8,8,15.5]:
            tree(x,8.4*s,rng.uniform(0.78,1.24))
        for _ in range(180):
            x,z = rng.uniform(-16.8,16.8),s*rng.uniform(6.88,8.33)
            r = rng.uniform(0.12,0.45)
            lathe((x,0,z), [(0,r),(r*1.34,r*0.75),(r*2,0.02)],
                  rng.choice(["357869","489879","8cc06e","afd676"]), 5, (0,x,r-0.3))
        for x in [-16,16]:
            tree(x,4*s,1)
    # Shrine at the far side, with a central plaque and upswept eaves.
    for x in (-2.35,2.35):
        lathe((x,0,-8.4), [(0,0.32),(4.7,0.23)],"d64b39",10)
        for h in (0.5,3.55,4.43):
            lathe((x,h,-8.4), [(-0.2,0.34),(0.2,0.34)],"213146",10)
    box((0,3.6,-8.4),(6.7,0.26,0.38),"d44b37")
    box((0,4.47,-8.4),(7.4,0.39,0.51),"df5438")
    box((0,4.8,-8.4),(7.6,0.32,0.7),"20344b")
    for s in (-1,1):
        box((4*s,4.95,-8.4),(1.1,0.32,0.71),"20344b",(0,0,s*0.36))
    box((0,4.08,-8.05),(0.83,1.13,0.19),"e6b35c")
    box((0,4.08,-7.94),(0.65,0.94,0.05),"242f44")
    box((0,4.08,-7.9),(0.33,0.33,0.05),"ffda87",(0,0,0.785))
    # Centre medallion and engraved compass.
    for h,r,c in [(0.012,3.85,"5b818a"), (0.024,3.7,"efcf92"), (0.036,3.64,"719497"),
                  (0.047,3.08,"91b4af"), (0.058,2.98,"779e9f"),(0.07,2.9,"9fc4bb")]:
        lathe((0,0,0),[(h-0.01,r),(h,r)],c,48)
    for j in range(8):
        a = j*tau/8
        for r,w,l,c in [(3.36,0.32,0.32,"ebc987"), (1.63,0.47,1.6,"779e9f")]:
            box((sin(a)*r,0.082,cos(a)*r),(w,0.012,l),c,(0,a+0.785,0))
    box((0,0.096,0),(1.52,0.02,1.52),"e8cb91",(0,0.785,0))
    box((0,0.11,0),(1.22,0.02,1.22),"456978",(0,0.785,0))
    for _ in range(500):
        x,z = rng.uniform(-16,16),rng.uniform(-6.3,6.3)
        if abs(z) < 3 or rng.random() < 0.4:
            continue
        box((x,0.065,z),(0.085,0.012,0.16),rng.choice(["ffc3cd","ffe4da","fa94b7"]),(0,x,0))
    mesh_object("Courtyard")
    save("courtyard")


spirit()
courtyard()
