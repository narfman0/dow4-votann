"""view.py -- <out.png> <pixels> <yaw/pitch/span/x,y,z>[;...] <folder or file>...: placed parts from any side, close up. yaw 0 = from the front (-Y), 90 = from its left (+X)"""
import bpy, sys, os, glob, math, json, subprocess
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; out, sz, vs = a[0], int(a[1]), a[2].split(";"); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "OBJECT"; sh.show_cavity = True; sh.cavity_type = "BOTH"; sh.show_shadows = True
sc.render.resolution_x = sc.render.resolution_y = sz; sc.view_settings.view_transform = "Standard"; c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(c); sc.camera = c; c.data.type = "ORTHO"; c.data.clip_end = 9000
P = [(.8, .62, .2, 1), (.75, .25, .2, 1), (.3, .5, .8, 1), (.35, .7, .35, 1), (.7, .4, .75, 1), (.3, .7, .7, 1), (.85, .85, .8, 1), (.5, .4, .3, 1)]; k = 0
for f in a[3:]:
    for g in (sorted(glob.glob(f + "/*.stl")) if os.path.isdir(f) else [f]):
        bpy.ops.wm.stl_import(filepath=g); o = bpy.context.object; o.color = P[k % 8]; print("PART", os.path.basename(g), "ochre red blue green violet teal white brown".split()[k % 8]); k += 1
ps = []
for i, v in enumerate(vs):
    yw, pt, sp, at = v.split("/"); yw, pt = math.radians(float(yw)), math.radians(float(pt)); d = Vector((math.sin(yw) * math.cos(pt), -math.cos(yw) * math.cos(pt), math.sin(pt))); c.data.ortho_scale = float(sp); c.location = Vector([float(x) for x in at.split(",")]) + d * 2000; c.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); p = f"{out}_{i}.png"; sc.render.filepath = p; bpy.ops.render.render(write_still=True); ps.append(p)
subprocess.run(["/usr/bin/python3", "-c", r'''
import json,sys,os
from PIL import Image
P=json.loads(sys.argv[1]); s=int(sys.argv[2]); c=int(sys.argv[4]); im=Image.new("RGB",(s*min(c,len(P)),s*((len(P)+c-1)//c)))
for i,p in enumerate(P): im.paste(Image.open(p).convert("RGB"),((i%c)*s,(i//c)*s)); os.remove(p)
im.save(sys.argv[3])''', json.dumps(ps), str(sz), out, os.environ.get("COLS", "3")], env={"PATH": "/usr/bin"})
