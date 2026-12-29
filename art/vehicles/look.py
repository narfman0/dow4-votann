"""look.py (copy for vehicles; clip "aim<yaw>/<pitch>" turns turret and gun) -- <out.png> <pixels> <model.glb> <clip:where>...: one picture per clip and moment (0..1), front three-quarter; prints the lowest point.
clip "rest" = rest pose; a view letter after a second colon: F front, R its left side, B back, Q three-quarter (default)"""
import bpy, sys, os, json, math, subprocess
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; out, sz, f, shots = a[0], int(a[1]), a[2], a[3:]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=f)
arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]; ms = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("Icosphere")]
for o in bpy.data.objects:
    if o.name.startswith("Icosphere"): o.hide_render = True
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 8; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x = sc.render.resolution_y = sz
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.32, .34, .38, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .9
for d, e in (((-3, -5, 6), 4.), ((5, -2, 3), 1.6), ((0, 6, 4), 2.)):
    l = bpy.data.objects.new("l", bpy.data.lights.new("l", "SUN")); l.data.energy = e; l.rotation_euler = (-Vector(d)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(l)
bpy.ops.mesh.primitive_plane_add(size=90); fl = bpy.context.object; m = bpy.data.materials.new("f"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (.1, .1, .11, 1); fl.data.materials.append(m)
c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(c); sc.camera = c; c.data.type = "ORTHO"; H = float(os.environ.get("SPAN", "3.4")); c.data.ortho_scale = H; CZ = float(os.environ.get("CZ", "1.25"))
D = dict(F=(0, -1, .12), R=(1, 0, .12), L=(-1, 0, .12), B=(0, 1, .12), Q=(-.6, -1, .35), P=(.6, -1, .35), T=(0, -.01, 1)); ps = []
for i, s in enumerate(shots):
    t = s.split(":"); n, u, v = t[0], float(t[1]) if len(t) > 1 else 0, t[2] if len(t) > 2 else "Q"
    arm.animation_data_create()
    for pb in arm.pose.bones: pb.matrix_basis.identity()
    if n == "rest": arm.data.pose_position = "REST"
    elif n.startswith("aim"):
        arm.data.pose_position = "POSE"; arm.animation_data.action = None
        for tr in arm.animation_data.nla_tracks: tr.mute = True
        yw, pt = [float(x) for x in n[3:].split("/")]
        from mathutils import Matrix
        for bn, ax, dg in (("turret", "Z", yw), ("gun", "X", -pt)):
            if bn in arm.pose.bones:
                R = arm.data.bones[bn].matrix_local.to_3x3(); W = arm.matrix_world.to_3x3().normalized(); arm.pose.bones[bn].rotation_mode = "QUATERNION"; arm.pose.bones[bn].rotation_quaternion = ((W @ R).inverted() @ Matrix.Rotation(math.radians(dg), 3, ax) @ (W @ R)).to_quaternion()
        bpy.context.view_layer.update()
    else:
        arm.data.pose_position = "POSE"; ac = bpy.data.actions[n]; arm.animation_data.action = ac
        for tr in arm.animation_data.nla_tracks: tr.mute = True
        if len(ac.slots): arm.animation_data.action_slot = ac.slots[0]
        r = ac.frame_range; sc.frame_set(int(round(r[0] + (r[1] - r[0]) * u)))
    dg = bpy.context.evaluated_depsgraph_get(); lo = 9; mid = []
    for o in ms:
        e = o.evaluated_get(dg); me = e.to_mesh(); q = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", q); q = q.reshape(-1, 3) @ np.array(e.matrix_world.to_3x3()).T + np.array(e.matrix_world.translation); lo = min(lo, q[:, 2].min()); mid.append((np.median(q, axis=0)))
    d = Vector(D[v]).normalized(); mm = mid[0]; c.location = Vector((mm[0], mm[1], CZ)) + d * 30; c.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); p = f"{out}_{i}.png"; sc.render.filepath = p; bpy.ops.render.render(write_still=True); ps.append((p, f"{n} {u:g} low {lo:.2f}")); print("PART", n, u, "lowest", round(float(lo), 3))
subprocess.run(["/usr/bin/python3", "-c", r'''
import json,sys,os
from PIL import Image,ImageDraw
P=json.loads(sys.argv[1]); s=int(sys.argv[2]); c=int(sys.argv[4]); im=Image.new("RGB",(s*min(c,len(P)),s*((len(P)+c-1)//c)))
for i,(p,t) in enumerate(P): im.paste(Image.open(p).convert("RGB"),((i%c)*s,(i//c)*s)); ImageDraw.Draw(im).text(((i%c)*s+6,(i//c)*s+6),t,fill=(255,255,0)); os.remove(p)
im.save(sys.argv[3])''', json.dumps(ps), str(sz), out, os.environ.get("COLS", "4")], env={"PATH": "/usr/bin"})
