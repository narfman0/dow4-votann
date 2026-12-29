"""shnum.py -- <model> <part> <out.png> <pixels> <views F,R,B,L,T>: a seated kit part, every connected piece in its own colour with its number
(the number fit_human.py gives it when the kit's "cap" is above the part's face count). FLOOR=<pixels> hides numbers of smaller pieces."""
import bpy, sys, os, json, subprocess, colorsys
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); D = os.environ.get("KITS", os.path.expanduser("~/.cache/votann"))
import kits  # noqa: E402
a = sys.argv[sys.argv.index("--") + 1:]; part = kits.KITS[a[0]]["parts"][a[1]]; out, sz, vw = a[2], int(a[3]), a[4].split(",")
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading; sh.color_type = "VERTEX"; sc.render.resolution_x = sc.render.resolution_y = sz; sc.world = bpy.data.worlds.new("w"); sc.world.color = (0, 0, 0); sc.render.dither_intensity = 0
bpy.ops.wm.stl_import(filepath=f"{D}/kits/{part['file']}"); o = bpy.context.object; o.matrix_world = Matrix.Identity(4); me = o.data; n = len(me.vertices)
p = np.empty(n * 3); me.vertices.foreach_get("co", p); p = kits.place(p.reshape(-1, 3), part); me.vertices.foreach_set("co", p.ravel()); e = np.empty(len(me.edges) * 2, int); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); lab = np.arange(n)
if part.get("mir"): me.flip_normals()
while True:
    l2 = lab.copy(); np.minimum.at(l2, e[:, 0], lab[e[:, 1]]); np.minimum.at(l2, e[:, 1], lab[e[:, 0]]); l2 = l2[l2]; l2 = l2[l2]
    if (l2 == lab).all(): break
    lab = l2
u, inv, c = np.unique(lab, return_inverse=True, return_counts=True); rk = np.empty(len(u), int); rk[np.argsort(-c, kind="stable")] = np.arange(len(u)); r = rk[inv.ravel()]
C = np.array([colorsys.hsv_to_rgb((q * .381966) % 1, (.7, .4, .55)[q % 3], (.95, .6, .8)[(q // 3) % 3]) for q in range(997)])[r % 997]; I = np.stack([((r + 1) % 256) / 255, ((r + 1) // 256) / 255, np.ones(n)], 1)
for nm, X in (("c", C), ("i", I)): at = me.color_attributes.new(nm, "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", np.concatenate([X, np.ones((n, 1))], 1).astype(np.float32).ravel())
lo, hi = p.min(0), p.max(0); mid = Vector((lo + hi) / 2); cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.clip_end = 5000; cam.data.ortho_scale = float((hi - lo).max()) * 1.04
V = dict(F=(0, -1, 0), B=(0, 1, 0), R=(1, 0, 0), L=(-1, 0, 0), T=(0, -.01, 1), U=(0, -.01, -1)); fs = []
for v in vw:
    d = Vector(V[v]).normalized(); cam.location = mid + d * 1000; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    for w in "ci":
        me.color_attributes.active_color = me.color_attributes[w]; sh.light = "STUDIO" if w == "c" else "FLAT"; sh.show_cavity = w == "c"; sc.view_settings.view_transform = "Standard" if w == "c" else "Raw"; sc.display.render_aa = "8" if w == "c" else "OFF"; sc.render.filepath = f"{out}_{v}{w}.png"; bpy.ops.render.render(write_still=True)
    fs.append(v)
for k in range(min(len(u), int(os.environ.get("COLS", "0")))): q = p[r == k]; print("PART", k, len(q), q.min(0).round(1).tolist(), q.max(0).round(1).tolist())
subprocess.run(["/usr/bin/python3", "-c", '''import sys,json,os
import numpy as np
from PIL import Image,ImageDraw,ImageFont
L=json.loads(sys.argv[1]); out=sys.argv[2]; F=ImageFont.load_default(14); O=[]
for v in L:
    a=Image.open(f"{out}_{v}c.png").convert("RGB"); b=np.array(Image.open(f"{out}_{v}i.png").convert("RGB")).astype(int); d=ImageDraw.Draw(a); id=np.where(b[...,2]>200,b[...,0]+256*b[...,1]-1,-1); u,c=np.unique(id,return_counts=True)
    for k,q in sorted(zip(u,c),key=lambda x:x[1]):
        if k<0 or q<int(sys.argv[3]): continue
        ys,xs=np.nonzero(id==k); my,mx=np.median(ys),np.median(xs); j=np.argmin((ys-my)**2+(xs-mx)**2); d.text((xs[j],ys[j]),str(k),fill="white",font=F,anchor="mm",stroke_width=2,stroke_fill="black")
    O.append(a); os.remove(f"{out}_{v}c.png"); os.remove(f"{out}_{v}i.png")
im=Image.new("RGB",(sum(x.width for x in O),O[0].height)); x=0
for a in O: im.paste(a,(x,0)); x+=a.width
im.save(out)''', json.dumps(fs), out, os.environ.get("STEP", "250")], env={"PATH": "/usr/bin"})
