"""vehicle.py -- <model> [--place | --fast]: a print kit of a vehicle (on wheels or hovering) -> skinned, baked, animated GLB.

--place writes the parts as they are put together to veh/tmp/<model>/<part>.stl (kit mm) and stops: look at them with grid.py.
--fast bakes 512 pictures. Settings per kit: vkits.py. A part may have "slice" (flat cuts through a fused shell, closed again) and
"copies" {name: (ops, bone)}: the same baked piece again elsewhere (wheels), turned and moved only, never mirrored. Lengths: kit units (mm); the vehicle faces -Y, its left is +X.
Run with b.sh, prints PART lines. Output: veh/<model>.glb, veh/<model>.share.npy (copied to out/ by hand when it is good).
"""
import bpy, bmesh, sys, os, math, time, shutil
import numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.environ.get("KITS", os.path.expanduser("~/.cache/votann")); OUT = f"{D}/veh"; t0 = time.time(); sys.path.insert(0, HERE)
import vkits  # noqa: E402
def log(*a): print("PART", round(time.time() - t0), *a, flush=True)
ARG = sys.argv[sys.argv.index("--") + 1:]; NAME = ARG[0]; FAST = "--fast" in ARG; C = vkits.KITS[NAME]; TEX = 512 if FAST else 2048; SC = C["sc"]; THREADS = int(os.environ.get("THREADS", "5"))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30
def sel(o): bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
def verts(me): a = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", a); return a.reshape(-1, 3)
def edges(me): e = np.empty(len(me.edges) * 2, int); me.edges.foreach_get("vertices", e); return e.reshape(-1, 2)
def shells(me):
    n = len(me.vertices); e = edges(me); lab = np.arange(n)
    while True:
        l2 = lab.copy(); np.minimum.at(l2, e[:, 0], lab[e[:, 1]]); np.minimum.at(l2, e[:, 1], lab[e[:, 0]]); l2 = l2[l2]; l2 = l2[l2]
        if (l2 == lab).all(): break
        lab = l2
    u, inv, c = np.unique(lab, return_inverse=True, return_counts=True); rank = np.empty(len(u), int); rank[np.argsort(-c, kind="stable")] = np.arange(len(u)); return rank[inv.ravel()]
def place(a, ops):
    """ops in order: ("s", k), ("m", axis), ("r", axis, degrees, about), ("ra", free axis, degrees, about), ("t", (x, y, z)); returns points and whether the winding turned"""
    turn = False
    for o in ops:
        if o[0] == "s": a = a * o[1]
        elif o[0] == "m": k = np.ones(3); k["XYZ".index(o[1])] = -1; a = a * k; turn = not turn
        elif o[0] == "r": c = np.array(o[3] if len(o) > 3 else (0, 0, 0), float); a = (a - c) @ np.array(Matrix.Rotation(math.radians(o[2]), 3, o[1])).T + c
        elif o[0] == "ra": a = (a - np.array(o[3], float)) @ np.array(Matrix.Rotation(math.radians(o[2]), 3, Vector(o[1]))).T + np.array(o[3], float)
        elif o[0] == "t": a = a + np.array(o[1], float)
    return a, turn
def halve(me, cuts, near=None):
    """keep what lies on the positive side of each plane (point, normal), in the file's own coordinates; the cut is closed. near = ((v, w), r): only within r of that line along x"""
    for co_, no_ in cuts:
        bm = bmesh.new(); bm.from_mesh(me); F = bm.faces[:] if not near else [x for x in bm.faces if math.hypot(x.calc_center_median()[1] - near[0][0], x.calc_center_median()[2] - near[0][1]) < near[1]]; g = bmesh.ops.bisect_plane(bm, geom=F + list({x for q in F for x in q.verts}) + list({x for q in F for x in q.edges}), plane_co=co_, plane_no=no_, clear_inner=True); e = [x for x in g["geom_cut"] if isinstance(x, bmesh.types.BMEdge)]
        f = bmesh.ops.triangle_fill(bm, edges=e, use_beauty=True, use_dissolve=False, normal=Vector(no_) * -1)["geom"]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]) if not f else None
        for x in f:
            if isinstance(x, bmesh.types.BMFace) and x.normal.dot(Vector(no_)) > 0: x.normal_flip()
        bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3]); bm.to_mesh(me); bm.free()
def drop(me, gone):
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(gone)[0]], context="VERTS"); bm.to_mesh(me); bm.free()
# ---------- parts, put together
hi, low = {}, {}; cache = {}
for n, part in C["parts"].items():
    bpy.ops.wm.stl_import(filepath=f"{D}/kits/{part['file']}"); o = bpy.context.object; o.name = "hi_" + n; o.matrix_world = Matrix.Identity(4); me = o.data
    if "cut" in part: drop(me, ~part["cut"](verts(me), shells(me)))
    if "slice" in part: halve(me, part["slice"], part.get("near"))
    if "after" in part: drop(me, ~part["after"](verts(me)))
    a, turn = place(verts(me), part.get("ops", []))
    if turn: me.flip_normals()
    me.vertices.foreach_set("co", a.ravel()); me.update(); cap = C.get("cap", 400000)
    if len(me.polygons) > cap: sel(o); m = o.modifiers.new("d", "DECIMATE"); m.ratio = cap / len(me.polygons); bpy.ops.object.modifier_apply(modifier="d")
    hi[n] = o
def rigid(ops):
    """ops without mirror or scale as one matrix"""
    o = place(np.zeros((1, 3)), ops)[0][0]; R = np.stack([place(np.eye(3)[[i]], ops)[0][0] - o for i in range(3)], 1); assert np.linalg.det(R) > .99, "copies are turned and moved, not mirrored"; m = Matrix(R.tolist()).to_4x4(); m.translation = Vector(o.tolist()); return m
COPY = {k: (n, rigid(ops), b_) for n, part in C["parts"].items() for k, (ops, b_) in part.get("copies", {}).items()}
box = np.concatenate([verts(o.data) for o in hi.values()] + [place(verts(hi[n].data), ops)[0] for n, part in C["parts"].items() for ops, _ in part.get("copies", {}).values()]); log("placed", len(hi), "parts,", sum(len(o.data.polygons) for o in hi.values()), "faces, box", box.min(0).round(1).tolist(), box.max(0).round(1).tolist(), "metres", (np.ptp(box, 0) * SC).round(2).tolist())
if "--place" in ARG:
    d = f"{OUT}/tmp/{NAME}"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for k, (n, m, _) in COPY.items(): c = hi[n].copy(); c.data = hi[n].data.copy(); sc.collection.objects.link(c); c.data.transform(m); hi[k] = c
    for n, o in hi.items(): sel(o); bpy.ops.wm.stl_export(filepath=f"{d}/{n}.stl", export_selected_objects=True)
    sys.exit()
ORG = np.array([C["mid"][0], C["mid"][1], box[:, 2].min()], float); G = lambda p: (np.asarray(p, float) - ORG) * SC + np.array([0, 0, C["hover"]])
# ---------- low mesh: rough cut, throw away what nobody sees (mating faces, insides), final cut
bones = C["bones"]; bone = {n: p.get("bone", "hull") for n, p in C["parts"].items()}
trees = {}
def tree(n):
    """a part and everything that never moves against it"""
    own = "weights" in C["parts"][n]; key = n if own else bone[n]
    if key not in trees:
        vs, fs, k = [], [], 0
        for m_, o in hi.items():
            if m_ != n and (own or bone[m_] != key or "weights" in C["parts"][m_]): continue
            v = verts(o.data); f = np.empty(len(o.data.loops), int); o.data.loops.foreach_get("vertex_index", f); vs.append(v); fs.append(f.reshape(-1, 3) + k); k += len(v)
        trees[key] = BVHTree.FromPolygons(np.concatenate(vs).tolist(), np.concatenate(fs).tolist())
    return trees[key]
rng = np.random.default_rng(1); R_ = rng.normal(size=(60, 3)); R_ /= np.linalg.norm(R_, axis=1)[:, None]
def seen(me, tr, eps):
    out = np.zeros(len(me.polygons), bool)
    for i, f in enumerate(me.polygons):
        n = f.normal; co = [me.vertices[k].co for k in f.vertices]; c = f.center
        for p in (c, c * .4 + co[0] * .6, c * .4 + co[1] * .6, c * .4 + co[2] * .6):
            q = p + n * eps
            for r in R_:
                d = Vector(r)
                if d.dot(n) < .08: continue
                if tr.ray_cast(q, d, 1e4)[0] is None: out[i] = True; break
            if out[i]: break
    return out
def cut(o, faces):
    if len(o.data.polygons) > faces: sel(o); m = o.modifiers.new("d", "DECIMATE"); m.ratio = faces / len(o.data.polygons); m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier="d")
def area(o): return sum(p.area for p in o.data.polygons)
bud = C.get("budget", 24000); w = {n: area(o) ** .8 * C["parts"][n].get("tris", 1) for n, o in hi.items()}; tot = sum(w.values())
for n, o in hi.items():
    c = o.copy(); c.data = o.data.copy(); c.name = "low_" + n; sc.collection.objects.link(c); s = shells(c.data); v = verts(c.data); big = np.array([np.linalg.norm(np.ptp(v[s == k], axis=0)) if k < 400 else 0 for k in range(s.max() + 1)]); keep = big > C.get("small", 1.5); keep[0] = True
    if not keep.all(): drop(c.data, ~keep[s])
    cut(c, 4 * bud * w[n] / tot); before = len(c.data.polygons); vis = seen(c.data, tree(n), .12 if "eps" not in C else C["eps"])
    bm = bmesh.new(); bm.from_mesh(c.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(~vis)[0]], context="FACES"); bm.to_mesh(c.data); bm.free(); low[n] = c; c["cull"] = round(1 - len(c.data.polygons) / max(1, before), 2)
w = {n: area(o) ** .8 * C["parts"][n].get("tris", 1) for n, o in low.items()}; tot = sum(w.values())
for n, c in low.items(): cut(c, bud * w[n] / tot); c.data.materials.clear()
log("low", {n: (len(c.data.polygons), "hidden", round(c["cull"], 2)) for n, c in low.items()}, "sum", sum(len(c.data.polygons) for c in low.values()))
# ---------- sculpt: fine enough for colours per point, then to metres
L_ = C.get("fine", .7)
for n, o in hi.items():
    me = o.data
    for _ in range(9):
        bm = bmesh.new(); bm.from_mesh(me); e = [x for x in bm.edges if x.calc_length() > L_ * 1.5]
        if not e or len(bm.faces) > 900000: bm.free(); break
        bmesh.ops.subdivide_edges(bm, edges=e, cuts=1); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.to_mesh(me); bm.free()
    me.update()
log("sculpt", {n: len(o.data.polygons) for n, o in hi.items()})
Z = vkits.PALETTE; lin = lambda c: np.where(np.asarray(c) / 255 <= .04045, np.asarray(c) / 255 / 12.92, ((np.asarray(c) / 255 + .055) / 1.055) ** 2.4)
for n, o in hi.items():
    me = o.data; p = verts(me); nr = np.empty(len(p) * 3); me.vertices.foreach_get("normal", nr); nr = nr.reshape(-1, 3); names, z = C["parts"][n]["zones"](p, nr, shells(me))
    lo_, li_, me_, st, rg = (np.array([f(Z[k]) for k in names], float)[z] for f in (lambda q: lin(q[0]), lambda q: lin(q[1]), lambda q: q[2], lambda q: q[3], lambda q: q[4])); sh_ = np.array([vkits.SHARE[k] for k in names], float)[z]
    for nm, a in (("cd", lo_), ("cl", li_), ("sh", sh_)): at = me.attributes.new(nm, "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", np.concatenate([a, np.ones((len(a), 1))], 1).ravel().astype(np.float32))
    for nm, a in (("metal", me_), ("st", st), ("rough", rg)): at = me.attributes.new(nm, "FLOAT", "POINT"); at.data.foreach_set("value", a.astype(np.float32))
W = {}
for n, c in low.items():
    p = verts(c.data); f = C["parts"][n].get("weights"); W[n] = f(p) if f else {bone[n]: np.ones(len(p))}; s = sum(W[n].values()); W[n] = {b: x / s for b, x in W[n].items()}
    for b, x in W[n].items():
        g = c.vertex_groups.new(name=b); x = np.round(x, 2)
        for val in np.unique(x[x > 0]): g.add(np.nonzero(x == val)[0].tolist(), float(val), "REPLACE")
for o in list(hi.values()) + list(low.values()): o.data.vertices.foreach_set("co", G(verts(o.data)).ravel()); o.data.update(); o.data.shade_smooth()
# ---------- colours
def mat(kind):
    m = bpy.data.materials.new(kind); m.use_nodes = True; Nn, L = m.node_tree.nodes, m.node_tree.links; Nn.clear(); out = Nn.new("ShaderNodeOutputMaterial"); em = Nn.new("ShaderNodeEmission"); L.new(em.outputs[0], out.inputs[0])
    At = lambda nm: (lambda a: (setattr(a, "attribute_name", nm), a)[1])(Nn.new("ShaderNodeAttribute"))
    if kind == "share": L.new(At("sh").outputs["Color"], em.inputs[0]); return m
    if kind == "mr": c = Nn.new("ShaderNodeCombineColor"); L.new(At("metal").outputs["Fac"], c.inputs[0]); L.new(At("rough").outputs["Fac"], c.inputs[1]); L.new(c.outputs[0], em.inputs[0]); return m
    g = Nn.new("ShaderNodeNewGeometry"); s = Nn.new("ShaderNodeMath"); s.operation = "SUBTRACT"; L.new(g.outputs["Pointiness"], s.inputs[0]); L.new(At("st").outputs["Fac"], s.inputs[1]); k = C.get("wear", .07)
    mr = Nn.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -k; mr.inputs["From Max"].default_value = k; L.new(s.outputs[0], mr.inputs["Value"])
    mx = Nn.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(mr.outputs[0], mx.inputs[0]); L.new(At("cd").outputs["Color"], mx.inputs[6]); L.new(At("cl").outputs["Color"], mx.inputs[7])
    v = Nn.new("ShaderNodeMix"); v.data_type = "RGBA"; v.blend_type = "MULTIPLY"; v.inputs[0].default_value = .3; nz = Nn.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = C.get("noise", 5); nz.inputs["Detail"].default_value = 5; r = Nn.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = .3; r.inputs["From Max"].default_value = .7; r.inputs["To Min"].default_value = .55
    L.new(g.outputs["Position"], nz.inputs["Vector"]); L.new(nz.outputs[0], r.inputs["Value"]); L.new(mx.outputs[2], v.inputs[6]); L.new(r.outputs[0], v.inputs[7]); L.new(v.outputs[2], em.inputs[0]); return m
MAT = {k: mat(k) for k in ("base", "mr", "share")}
for o in hi.values(): o.data.materials.clear(); o.data.materials.append(MAT["base"])
# ---------- uv, bake
for c in low.values(): sel(c); m = c.modifiers.new("n", "WEIGHTED_NORMAL"); m.keep_sharp = False; m.weight = 60; bpy.ops.object.modifier_apply(modifier="n")
bpy.ops.object.select_all(action="DESELECT")
for c in low.values(): c.select_set(True)
bpy.context.view_layer.objects.active = list(low.values())[0]; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.0012, margin_method="ADD"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.0012, shape_method="AABB"); bpy.ops.object.mode_set(mode="OBJECT")
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.render.threads_mode = "FIXED"; sc.render.threads = THREADS
M = bpy.data.materials.new(NAME); M.use_nodes = True; nt = M.node_tree; SZ = {"base": TEX, "normal": TEX, "mr": TEX // 2, "ao": TEX // 2, "share": TEX // 2}; img = {k: bpy.data.images.new(k, SZ[k], SZ[k], alpha=False, float_buffer=k == "base") for k in SZ}
for k in img: img[k].colorspace_settings.name = "Non-Color"
node = nt.nodes.new("ShaderNodeTexImage")
for c in low.values(): c.data.materials.append(M)
nt.nodes.active = node; b = sc.render.bake; b.use_selected_to_active = True; b.margin = max(3, TEX // 300); b.use_clear = False; ex = C.get("cage", .6) * SC
for k, typ, smp in (("base", "EMIT", 4), ("mr", "EMIT", 1), ("share", "EMIT", 1), ("normal", "NORMAL", 4), ("ao", "AO", 24)):
    node.image = img[k]; sc.cycles.samples = smp
    for o in hi.values(): o.data.materials[0] = MAT.get(k, MAT["base"])
    for n, c in low.items():
        for x in low.values(): x.hide_render = x is not c
        for m_, h in hi.items(): h.hide_render = m_ != n and (k != "ao" or bone[m_] != bone[n] and not C.get("aoall"))
        bpy.ops.object.select_all(action="DESELECT"); hi[n].select_set(True); c.select_set(True); bpy.context.view_layer.objects.active = c; b.cage_extrusion = ex; b.max_ray_distance = ex * 3; bpy.ops.object.bake(type=typ)
    log("baked", k)
def px(i): a = np.array(i.pixels[:], dtype=np.float32).reshape(i.size[1], i.size[0], 4); k = TEX // i.size[0]; return a if k == 1 else a.repeat(k, 0).repeat(k, 1)
srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055)
ao = px(img["ao"])[..., 0]; base = px(img["base"]); cov = base[..., :3].max(2) > .0005; miss = float((ao[cov] < .02).mean()); base[..., :3] = srgb(np.clip(base[..., :3], 0, 1)) * (.35 + .65 * ao)[..., None]; mr = px(img["mr"])
ib = bpy.data.images.new("basecolor", TEX, TEX, alpha=False); base[..., 3] = 1; ib.pixels = base.ravel()
orm = np.ones((TEX, TEX, 4), np.float32); orm[..., 0] = ao; orm[..., 1] = np.clip(mr[..., 1], .1, 1); orm[..., 2] = mr[..., 0]; io = bpy.data.images.new("orm", TEX, TEX, alpha=False); io.colorspace_settings.name = "Non-Color"; io.pixels = orm.ravel()
log("colour 5/50/95", np.percentile(base[..., :3].mean(2)[cov] * 255, (5, 50, 95)).round().tolist(), "uv used", round(float(cov.mean()), 2), "black occlusion", round(miss, 3))
np.save(f"{OUT}/{NAME}.share.npy", (np.clip(px(img["share"])[::-1, :, :3], 0, 1) * 255 + .5).astype(np.uint8))
Nn, L = nt.nodes, nt.links; bs = [x for x in Nn if x.type == "BSDF_PRINCIPLED"][0]
def tex(i): t = Nn.new("ShaderNodeTexImage"); t.image = i; i.pack(); return t
L.new(tex(ib).outputs[0], bs.inputs["Base Color"]); nm = Nn.new("ShaderNodeNormalMap"); L.new(tex(img["normal"]).outputs[0], nm.inputs["Color"]); L.new(nm.outputs[0], bs.inputs["Normal"]); s = Nn.new("ShaderNodeSeparateColor"); L.new(tex(io).outputs[0], s.inputs[0]); L.new(s.outputs[1], bs.inputs["Roughness"]); L.new(s.outputs[2], bs.inputs["Metallic"])
g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree"); g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat"); gn = Nn.new("ShaderNodeGroup"); gn.node_tree = g; L.new(s.outputs[0], gn.inputs[0]); Nn.remove(node)
for h in list(hi.values()): m_ = h.data; bpy.data.objects.remove(h); bpy.data.meshes.remove(m_)
TG = Matrix.Translation(Vector((np.array([0, 0, C["hover"]]) - ORG * SC).tolist())) @ Matrix.Diagonal((SC, SC, SC, 1))
for k, (n, m, b_) in COPY.items():
    c = low[n].copy(); c.data = low[n].data.copy(); c.name = "low_" + k; sc.collection.objects.link(c); c.data.transform(TG @ m @ TG.inverted()); c.vertex_groups.clear(); c.vertex_groups.new(name=b_).add(list(range(len(c.data.vertices))), 1., "REPLACE"); low[k] = c; W[k] = {b_: np.ones(len(c.data.vertices))}
# ---------- skeleton: every bone looks along the vehicle's nose (-Y), so left/right is a turn about the vertical
arm = bpy.data.objects.new("rig", bpy.data.armatures.new("rig")); sc.collection.objects.link(arm); sel(arm); bpy.ops.object.mode_set(mode="EDIT"); BN = list(bones); HEAD = {}
for k, (par, at) in bones.items():
    e = arm.data.edit_bones.new(k); HEAD[k] = np.zeros(3) if k == "root" else G(at); e.head = HEAD[k]; e.tail = Vector(HEAD[k]) + Vector((0, -.4, 0)); e.roll = 0; e.align_roll(Vector((0, 0, 1)))
    if par: e.parent = arm.data.edit_bones[par]
bpy.ops.object.mode_set(mode="OBJECT"); REST = {k: arm.data.bones[k].matrix_local.to_3x3() for k in BN}
Vp = np.concatenate([verts(c.data) for c in low.values()]); Wp = np.concatenate([np.stack([W[n].get(k, np.zeros(len(c.data.vertices))) for k in BN], 1) for n, c in low.items()])
bpy.ops.object.select_all(action="DESELECT")
for c in low.values(): c.select_set(True); c.hide_render = False
bpy.context.view_layer.objects.active = list(low.values())[0]; bpy.ops.object.join(); body = bpy.context.object; body.name = NAME; body.data.name = NAME; body.parent = arm; body.modifiers.new("a", "ARMATURE").object = arm
def solve(pose):
    """lowest point of the skin in a pose {bone: (shift xyz, turn xyz degrees)}, in model axes"""
    T = {}
    for k in BN:
        lo, ro = pose.get(k, ((0, 0, 0), (0, 0, 0))); R = np.array(Euler([math.radians(x) for x in ro], "XYZ").to_matrix()); m = (R, HEAD[k] + np.array(lo, float) - R @ HEAD[k]); par = bones[k][0]
        T[k] = m if not par else (T[par][0] @ m[0], T[par][0] @ m[1] + T[par][1])
    return float(sum(Wp[:, i] * ((Vp @ T[k][0].T)[:, 2] + T[k][1][2]) for i, k in enumerate(BN)).min())
arm.animation_data_create(); acts = []
for k in BN: arm.pose.bones[k].rotation_mode = "QUATERNION"
for nm_, (sec, fn, kind) in C["clips"].items():
    nf = int(round(sec * 30)); a = bpy.data.actions.new(nm_); a.use_fake_user = True; arm.animation_data.action = a; lows = []; prev = {}
    for i in range(nf + 1):
        pose = {k: [list(v[0]), list(v[1])] for k, v in fn(i / nf, C).items()}
        if kind == "fall":                             # never deeper in the ground than `sink`
            z = solve(pose); sink = C.get("sink", .04)
            if z < -sink: pose["hull"][0][2] += -sink - z
            if kind == "fall" and "rest" in C and i / nf > C["rest"][0]: z = solve(pose); pose["hull"][0][2] -= max(0., z + sink) * min(1., (i / nf - C["rest"][0]) / C["rest"][1])      # nor above it at the end
        lows.append(solve(pose))
        for k in BN:
            lo, ro = pose.get(k, ((0, 0, 0), (0, 0, 0))); q = (REST[k].inverted() @ Euler([math.radians(x) for x in ro], "XYZ").to_matrix() @ REST[k]).to_quaternion()
            if k in prev and prev[k].dot(q) < 0: q.negate()
            prev[k] = q; pb = arm.pose.bones[k]; pb.location = REST[k].inverted() @ Vector(lo); pb.rotation_quaternion = q; pb.keyframe_insert("location", frame=i); pb.keyframe_insert("rotation_quaternion", frame=i)
    acts.append(a); log("clip", nm_, nf + 1, "frames, lowest point", round(min(lows), 2), "to", round(max(lows), 2), "last", round(lows[-1], 2))
arm.animation_data.action = None
for a in acts:
    tr = arm.animation_data.nla_tracks.new(); tr.name = a.name; st_ = tr.strips.new(a.name, 0, a)
    if len(a.slots): st_.action_slot = a.slots[0]
for k in BN: arm.pose.bones[k].location = (0, 0, 0); arm.pose.bones[k].rotation_quaternion = (1, 0, 0, 0)
bpy.ops.object.select_all(action="DESELECT"); body.select_set(True); arm.select_set(True)
bpy.ops.export_scene.gltf(filepath=f"{OUT}/{NAME}.glb", use_selection=True, export_animations=True, export_animation_mode="ACTIONS", export_yup=True, export_force_sampling=True)
co = Vp; log("done", len(body.data.polygons), "tris", BN, "box", co.min(0).round(2).tolist(), co.max(0).round(2).tolist(), "height", round(float(np.ptp(co[:, 2])), 2), "joints", {k: [round(float(x), 2) for x in v] for k, v in HEAD.items()}, os.path.getsize(f"{OUT}/{NAME}.glb") // 1024, "KB")
