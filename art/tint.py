"""tint.py -- <model> <out.png> <pixels> <views> [part,part] [zones|weights] [xmin,ymin,zmin,xmax,ymax,zmax]: paint zones or bone shares of a kit as sculpted, before any fit (about 15 s).
Bone colours: chest grey, pelvis dark, head yellow, upper arm red, forearm green, hand blue (left lighter), thigh orange, calf cyan, foot violet, everything else white."""
import bpy, sys, os, json, subprocess, math
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); D = os.environ.get("KITS", os.path.expanduser("~/.cache/votann"))
import kits  # noqa: E402
A = sys.argv[sys.argv.index("--") + 1:]; name, out, sz, vw = A[0], A[1], int(A[2]), A[3].split(","); only = A[4].split(",") if len(A) > 4 and A[4] != "all" else None; what = A[5] if len(A) > 5 else "weights"; box = [float(x) for x in A[6].split(",")] if len(A) > 6 else None
C = kits.KITS[name]; SEG = sorted([k + s for k in ("thigh", "calf", "foot", "uarm", "farm", "hand", "pad") for s in "LR"] + ["pelvis", "chest", "head"] + list(C.get("extra", {}))); I = SEG.index
COL = dict(pelvis=(.12, .12, .16), chest=(.5, .5, .5), head=(.95, .85, .1), uarm=(.8, .1, .1), farm=(.1, .7, .15), hand=(.15, .25, .95), thigh=(.95, .5, .1), calf=(.1, .8, .85), foot=(.6, .2, .8), pad=(.9, .3, .7)); hues = [(1, 1, 1), (.2, .1, .6), (.4, .9, .6), (.7, .9, .2), (.4, .2, .1), (1, .6, .8), (0, .4, .4), (.6, .6, 1)]
cs = np.array([np.array(COL[k.rstrip("LR")] if k.rstrip("LR") in COL else hues[i % 8]) * (.65 if k[-1] == "R" else 1) for i, k in enumerate(SEG)])
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "VERTEX"; sc.render.resolution_x = sc.render.resolution_y = sz; sc.view_settings.view_transform = "Standard"; B = []
def shells(n, e):
    lab = np.arange(n)
    while True:
        l2 = lab.copy(); np.minimum.at(l2, e[:, 0], lab[e[:, 1]]); np.minimum.at(l2, e[:, 1], lab[e[:, 0]]); l2 = l2[l2]; l2 = l2[l2]
        if (l2 == lab).all(): break
        lab = l2
    u, inv, c = np.unique(lab, return_inverse=True, return_counts=True); rank = np.empty(len(u), int); rank[np.argsort(-c, kind="stable")] = np.arange(len(u)); return rank[inv.ravel()]
def edges(o): e = np.empty(len(o.data.edges) * 2, int); o.data.edges.foreach_get("vertices", e); return e.reshape(-1, 2)
for n, part in C["parts"].items():
    if only and n not in only: continue
    bpy.ops.wm.stl_import(filepath=f"{D}/kits/{part['file']}"); o = bpy.context.object; o.matrix_world = Matrix.Identity(4); cap = C.get("cap", 500000)
    if len(o.data.polygons) > cap: m = o.modifiers.new("d", "DECIMATE"); m.ratio = cap / len(o.data.polygons); bpy.ops.object.modifier_apply(modifier="d")
    if "solid" in part: m = o.modifiers.new("v", "REMESH"); m.mode = "VOXEL"; m.voxel_size = part["solid"]; bpy.ops.object.modifier_apply(modifier="v"); m = o.modifiers.new("t", "TRIANGULATE"); bpy.ops.object.modifier_apply(modifier="t")
    a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", a); a = kits.place(a.reshape(-1, 3), part); r = shells(len(a), edges(o))
    if part.get("mir"): o.data.flip_normals()
    if "fix" in part: a = part["fix"](a, r)
    if "cut" in part or "biggest" in part:
        import bmesh
        keep = part["cut"](a, r) if "cut" in part else np.ones(len(a), bool); bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(~keep)[0]], context="VERTS"); bm.to_mesh(o.data); bm.free(); a = a[keep]; r = shells(len(a), edges(o))
    o.data.vertices.foreach_set("co", a.ravel()); o.data.update(); C["edges"] = edges(o); W = np.zeros((len(a), len(SEG))); W[:, I("chest")] = 1; role = part["role"]
    def put(q, b): W[q] = 0; W[q, I(b)] = 1
    if role in SEG: put(slice(None), role)
    if "weights" in part: part["weights"](W, a, r, I, lambda k: k, put)
    if what == "zones":
        k, z = C["zones"](n, a, r, W, I); P = {**kits.PALETTE, **C.get("paints", {})}; c = np.array([np.array(P[q][1]) / 255 for q in k])[z] ** 2.2
    else: c = W @ cs / np.maximum(W.sum(1), 1e-9)[:, None]
    at = o.data.color_attributes.new("c", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", np.c_[c, np.ones(len(c))].ravel().astype(np.float32)); o.data.color_attributes.active_color = at; B += [a.min(0), a.max(0)]
B = np.array(B); lo, hi = (np.array(box[:3]), np.array(box[3:])) if box else (B.min(0), B.max(0)); mid = (lo + hi) / 2; S = (hi - lo).max() * 1.03; c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(c); sc.camera = c; c.data.type = "ORTHO"; c.data.ortho_scale = S; c.data.clip_end = 9000; ps = []
V = dict(F=(0, -1, 0), B=(0, 1, 0), R=(1, 0, 0), L=(-1, 0, 0), T=(0, -.001, 1), U=(0, -.3, -1), Q=(-.7, -1, .3), P=(.7, -1, .3), X=(-.7, 1, .3), Y=(.7, 1, .3))
for i, v in enumerate(vw): d = Vector(V[v]).normalized(); c.location = Vector(mid) + d * 1000; c.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); p = f"{out}_{i}.png"; sc.render.filepath = p; bpy.ops.render.render(write_still=True); ps.append(p)
subprocess.run(["/usr/bin/python3", "-c", "import sys,os\nfrom PIL import Image\nP=[Image.open(p).convert('RGB') for p in sys.argv[2:]]; w=P[0].width; c=min(4,len(P)); im=Image.new('RGB',(w*c,w*((len(P)+c-1)//c)))\nfor i,p in enumerate(P): im.paste(p,((i%c)*w,(i//c)*w))\nim.save(sys.argv[1]); [os.remove(p) for p in sys.argv[2:]]", out] + ps, env={"PATH": "/usr/bin"}); print("PART ok")
