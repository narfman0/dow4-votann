"""fit_heroes.py -- <model> [--fast]: fit_human.py with one addition for characters and berserkers (kits_heroes.py):
"extra" = {segment: (segment it is posed like, bone it hangs on[, kit place the bone moves to])}, for fists apart from the weapon, cloak panels and hoses.

Kit parts (posed as sculpted) -> weights in the sculpted pose -> unbent onto the skeleton's rest pose -> low mesh, baked
maps, the skeleton's own clips plus the clips made here -> out/<model>.glb. Settings per kit: kits.py.
Lengths: kit units (mm); figures face -Y, their left is +X. Run with b.sh, prints PART lines.
"""
import bpy, sys, os, math, time, json
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.kdtree import KDTree
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.environ.get("KITS", os.path.expanduser("~/.cache/votann")); t0 = time.time()
sys.path.insert(0, HERE)
import kits  # noqa: E402
def log(*a): print("PART", round(time.time() - t0), *a, flush=True)
ARG = sys.argv[sys.argv.index("--") + 1:]; NAME = ARG[0]; FAST = "--fast" in ARG
C = kits.KITS[NAME]; TEX = 512 if FAST else C.get("tex", 2048); SC = C["sc"]; THREADS = int(os.environ.get("THREADS", "6"))
V3 = lambda *a: np.array(a, float); unit = lambda v: np.asarray(v, float) / max(1e-9, np.linalg.norm(v))
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
B = dict(pelvis="bip01 pelvis", spine="bip01 spine", spine1="bip01 spine1", chest="bip01 spine2", neck="bip01 neck", head="bip01 head")
for s_, c_ in (("L", "l"), ("R", "r")):
    for k_, b_ in (("thigh", "thigh"), ("calf", "calf"), ("foot", "foot"), ("toe", "toe0"), ("clav", "clavicle"), ("uarm", "upperarm"), ("farm", "forearm"), ("hand", "hand")): B[k_ + s_] = f"bip01 {c_} {b_}"
B.update(C.get("bones", {}))
# ---------- the skeleton
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=f"{D}/rigs/{C['rig']}.glb"); arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
for o in list(bpy.data.objects):
    if o.type == "MESH": bpy.data.objects.remove(o)
RJ = {b.name: np.array(arm.matrix_world @ b.head_local) for b in arm.data.bones}
# some rigs name a bone with a blank at its end
REAL = {b.strip(): b for b in RJ}; B = {k: REAL.get(b, b) for k, b in B.items()}; JR = {k: RJ[b] for k, b in B.items() if b in RJ}; MX = -1. if C.get("mirror") else 1.
# ---------- kit parts, joints (mirrored when the skeleton holds the weapon in the other hand)
flip = lambda p: np.asarray(p, float) * V3(MX, 1, 1); SW = {"L": "R", "R": "L"} if MX < 0 else {"L": "L", "R": "R"}
side = lambda k: k[:-1] + SW[k[-1]] if k[-1] in "LR" and k not in ("L", "R") else k
J = {side(k): flip(p) for k, p in C["J"].items()}
hi, P, SH, ROLE = {}, {}, {}, {}
def shells(me):
    n = len(me.vertices); e = np.empty(len(me.edges) * 2, int); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); lab = np.arange(n)
    while True:
        l2 = lab.copy(); np.minimum.at(l2, e[:, 0], lab[e[:, 1]]); np.minimum.at(l2, e[:, 1], lab[e[:, 0]]); l2 = l2[l2]; l2 = l2[l2]
        if (l2 == lab).all(): break
        lab = l2
    u, inv, c = np.unique(lab, return_inverse=True, return_counts=True); rank = np.empty(len(u), int); rank[np.argsort(-c, kind="stable")] = np.arange(len(u)); return rank[inv.ravel()]
for n, part in C["parts"].items():
    f = part["file"]; path = f"{D}/kits/{f}"
    if path.lower().endswith(".obj"): bpy.ops.wm.obj_import(filepath=path, forward_axis="Y", up_axis="Z")
    else: bpy.ops.wm.stl_import(filepath=path)
    o = bpy.context.object; o.name = "hi_" + n; o.matrix_world = Matrix.Identity(4); cap = C.get("cap", 500000)
    if len(o.data.polygons) > cap:
        m = o.modifiers.new("d", "DECIMATE"); m.ratio = cap / len(o.data.polygons); bpy.ops.object.modifier_apply(modifier="d")
    if "solid" in part: m = o.modifiers.new("v", "REMESH"); m.mode = "VOXEL"; m.voxel_size = part["solid"]; bpy.ops.object.modifier_apply(modifier="v"); m = o.modifiers.new("t", "TRIANGULATE"); bpy.ops.object.modifier_apply(modifier="t")
    a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", a); a = a.reshape(-1, 3)
    a = kits.place(a, part); SH[n] = shells(o.data)
    if part.get("mir"): o.data.flip_normals()
    if "fix" in part: a = part["fix"](a, SH[n])         # closes a gap the maker left between pieces of one part
    if "cut" in part:                                  # throw away pieces of the part (bases, pins): function (points, shell) -> keep
        import bmesh
        keep = part["cut"](a, SH[n]); bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(~keep)[0]], context="VERTS"); bm.to_mesh(o.data); bm.free(); a = a[keep]; SH[n] = shells(o.data)
    if "biggest" in part:                              # only the largest pieces: crumbs of a cut go
        import bmesh
        keep = SH[n] < part["biggest"]; bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(~keep)[0]], context="VERTS"); bm.to_mesh(o.data); bm.free(); a = a[keep]; SH[n] = shells(o.data)
    if MX < 0: o.data.flip_normals()
    hi[n] = o; P[n] = flip(a); ROLE[n] = side(part["role"])
for n, o in hi.items():
    e = np.empty(len(o.data.edges) * 2, int); lp = np.empty(len(o.data.loops), int); o.data.loops.foreach_get("edge_index", lp); u = np.bincount(lp, minlength=len(o.data.edges)); bad_ = float((u != 2).mean())
    if bad_ > 2e-5: log("surface of", n, "broken:", round(bad_ * 100, 3), "% of its edges,", int((u != 2).sum()))
log("loaded", sum(len(o.data.polygons) for o in hi.values()), {n: int(SH[n].max()) + 1 for n in hi})
# ---------- where the kit's joints go: legs exactly on the skeleton's, torso and arms at the kit's own lengths
pel = J["pelvis"]; hipmid = JR["pelvis"].copy(); G = lambda p: (np.asarray(p) - pel) * SC + hipmid; N = {"pelvis": hipmid}
for k in ("spine", "spine1", "chest", "neck", "head"):
    if k in J and k in JR: N[k] = G(J[k])
miss_ = [k for k in ("pelvis", "chest", "head", "handL", "handR", "footL", "footR") if B[k] not in RJ]
if miss_: sys.exit("PART the skeleton has no bone for " + str(miss_))
A = {}                                                 # segment -> (3x3, t): kit -> rest pose
simil = (np.eye(3) * SC, hipmid - pel * SC)
for k in ("pelvis", "chest", "head"): A[k] = simil
if "headrot" in C: r_ = np.array(Matrix.Rotation(math.radians(C["headrot"][1]) * (MX if C["headrot"][0] != "X" else 1), 3, C["headrot"][0])) * SC; A["head"] = (r_, G(J["neck"]) - r_ @ J["neck"])
def frame(d, ref): z = unit(d); x = unit(np.cross(ref, z)); return np.stack([x, np.cross(z, x), z], 1)
def seg(kj0, kj1, r0, r1, refk=None, refr=None, fit=True):
    dk, dr = kj1 - kj0, r1 - r0; ax = np.linalg.norm(dr) / np.linalg.norm(dk) if fit else SC
    if refk is None: R = np.array(Vector(unit(dk)).rotation_difference(Vector(unit(dr))).to_matrix())
    else: R = frame(dr, refr) @ frame(dk, refk).T
    u = unit(dk); M = R @ (np.eye(3) * SC + np.outer(u, u) * (ax - SC)); return M, r0 - M @ kj0
for s in "LR":
    th, ca, fo = J["thigh" + s], J["calf" + s], J["foot" + s]; hx = V3(C.get("hipx", 0) * (1 if s == "L" else -1), 0, 0); h, k, f = JR["thigh" + s] + hx, JR["calf" + s] + hx, JR["foot" + s] + hx
    f[2] = max(f[2], 0) if C.get("rigankle") else (J["foot" + s][2] - J["sole" + s][0][2]) * SC if "sole" + s in J and np.ndim(J["sole" + s]) == 2 else f[2]
    fwd = V3(0, -1, 0); yaw = lambda a, b: unit(V3(b[0] - a[0], b[1] - a[1], 0))
    kf = yaw(J["heel" + s], J["toe" + s]); rf = yaw(JR["foot" + s], JR["toe" + s]) if "toe" + s in JR else fwd
    # knees bend the way the feet look: feet give the reference, so there is no twist
    A["thigh" + s] = seg(th, ca, h, k, np.cross(kf, V3(0, 0, 1)), np.cross(rf, V3(0, 0, 1))); A["calf" + s] = seg(ca, fo, k, f, np.cross(kf, V3(0, 0, 1)), np.cross(rf, V3(0, 0, 1)))
    # foot: sole flat on the ground, turned like the skeleton's foot
    d = unit(J["toe" + s] - J["heel" + s]); up = unit(np.cross(np.cross(d, V3(0, 0, 1)), d)); Fk = np.stack([d, np.cross(up, d), up], 1); Fr = np.stack([rf, np.cross(V3(0, 0, 1), rf), V3(0, 0, 1)], 1); R = Fr @ Fk.T * SC
    t = f - R @ fo; t[2] = -(R @ J["heel" + s])[2]; A["foot" + s] = (R, t); N["thigh" + s], N["calf" + s], N["foot" + s] = h, k, f
for s in "LR":
    a0, a1, a2 = J["uarm" + s], J["farm" + s], J["hand" + s]; r0 = G(a0); L1, L2 = np.linalg.norm(a1 - a0) * SC, np.linalg.norm(a2 - a1) * SC; d1, d2 = unit(JR["farm" + s] - JR["uarm" + s]), unit(JR["hand" + s] - JR["farm" + s])
    r1 = r0 + d1 * L1; r2 = r1 + d2 * L2; pk, pr = np.cross(a1 - a0, a2 - a1), np.cross(d1, d2)
    if np.linalg.norm(unit(a1 - a0) - unit(a2 - a1)) < .25: pk = None
    A["uarm" + s] = seg(a0, a1, r0, r1, pk, pr); A["farm" + s] = seg(a1, a2, r1, r2, pk, pr); N["uarm" + s], N["farm" + s], N["hand" + s] = r0, r1, r2
    if "clav" + s in JR: N["clav" + s] = JR["clav" + s] + (r0 - JR["uarm" + s])
    q = Matrix((A["uarm" + s][0] / SC).tolist()).to_quaternion(); pr_ = C.get("padrot", .5); q = Quaternion().slerp(q, pr_); M = np.array(q.to_matrix()) * SC; A["pad" + s] = (M, r0 - M @ a0)
    A["hand" + s] = (A["farm" + s][0], A["farm" + s][1])
    H = C.get("hold", {}).get(SW[s]) if MX < 0 else C.get("hold", {}).get(s)
    if H:                                              # a hand and what it holds: kit's (tip, edge) onto the skeleton's (tip, edge)
        kt, ke, rt, re_ = flip(H["tip"]), flip(H["edge"]), V3(*H["rtip"]), V3(*H["redge"]); R = frame(rt, re_) @ frame(kt, ke).T * SC
        if MX < 0 and H.get("hand"): pass
        A["hand" + s] = (R, r2 - R @ a2)
log("scale", SC, "leg stretch", {s: [round(float(np.linalg.norm(A[k + s][0] @ unit(J[b] - J[a])) / SC), 2) for k, a, b in (("thigh", "thigh" + s, "calf" + s), ("calf", "calf" + s, "foot" + s))] for s in "LR"}, "neck", N["neck"].round(2).tolist())
EXTRA = C.get("extra", {})
for k_, (src_, b_, *at_) in EXTRA.items():
    A[k_] = A[src_]; b_ = REAL.get(b_, b_)
    if at_: B[k_] = b_; N[k_] = A[src_][0] @ flip(at_[0]) + A[src_][1]          # the bone is moved to a place of the kit
# ---------- weights in the sculpted pose
SEG = sorted(A); I = SEG.index
def dseg(p, a, b): t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); return np.linalg.norm(p - a - t[:, None] * (b - a), axis=1), t
def along(p, pts, blend):
    w = np.zeros((len(p), len(pts))); w[:, 0] = 1
    for i in range(len(pts) - 1):
        d = pts[i + 1] - pts[i]
        if i: d = unit(d) + unit(pts[i] - pts[i - 1])
        t = ss((p - pts[i]) @ unit(d), -blend[i], blend[i])[:, None]; far = w[:, i:i + 1].copy(); w[:, i + 1:i + 2] = far * t; w[:, i:i + 1] = far * (1 - t)
    return w
def weigh(n, p, r):
    W = np.zeros((len(p), len(SEG))); role = ROLE[n]; own = C["parts"][n].get("weights")
    def put(q, b): W[q] = 0; W[q, I(b)] = 1
    if role in ("body", "fused"):
        x, y, z = p.T; hz = J["pelvis"][2]; w0, w1 = C.get("waist", (hz + 1.5, hz + 6)); t = ss(z, w0, w1); W[:, I("chest")] = t; W[:, I("pelvis")] = 1 - t
        if "neckz" in C: h_ = ss(z, *C["neckz"]) * (C["headzone"](p * V3(MX, 1, 1)) if "headzone" in C else 1); W *= (1 - h_)[:, None]; W[:, I("head")] = h_
        cx = (J["thighL"][0] + J["thighR"][0]) / 2; got = []
        for s in "LR":
            th, ca, fo = J["thigh" + s], J["calf" + s], J["foot" + s]; rt, rk, ra = C.get("legr", (4.3, 4.8, 4.8)); d1, t1 = dseg(p, th, ca); d2, t2 = dseg(p, ca, fo); toe = J["toe" + s]; d3, _ = dseg(p, fo * V3(1, 1, .4), toe)
            inn = np.maximum.reduce([ss(d1 - (rt + (rk - rt) * t1), .7, -.7), ss(d2 - (rk + (ra - rk) * t2), .7, -.7), ss(d3 - C.get("footr", 4.6), .7, -.7)])
            mid = ss((x - cx) * (1 if th[0] > cx else -1), -.4, .8); inn = inn * mid * ss(z, hz + 1.5, hz - 2.5)
            if "cloth" in C: inn = inn * (1 - C["cloth"](p * V3(MX, 1, 1), s, J))
            ch = along(p, [th, ca, fo, toe], [C.get("hipb", 3.), 1.3, .9, 1.]); soft = along(p, [th, ca, fo, toe], [C.get("hipb", 3.), C.get("kneeb", 3.6), .9, 1.])
            fr = ss((p - ca) @ unit(toe - J["heel" + s]), 1.5, 3.5)[:, None]; ch = ch * (1 - fr) + soft * fr; got.append((s, inn, ch))
        tot = sum(g[1] for g in got); k = np.maximum(tot, 1)
        for s, inn, ch in got:
            inn = inn / k; W *= (1 - inn)[:, None]; W[:, I("pelvis")] += inn * ch[:, 0] * .5; W[:, I("thigh" + s)] += inn * (ch[:, 0] * .5 + ch[:, 1]); W[:, I("calf" + s)] += inn * ch[:, 2]; W[:, I("foot" + s)] += inn * ch[:, 3]
        # what hangs between and around the legs swings a little with the thighs
        free = (1 - np.minimum(tot, 1)) * ss(z, hz - 1, hz - 9) * C.get("swing", .55); f = ss(x, cx - 5, cx + 5); W *= (1 - free)[:, None]; lt = "L" if J["thighL"][0] > J["thighR"][0] else "R"; W[:, I("thigh" + lt)] += free * f; W[:, I("thigh" + ("R" if lt == "L" else "L"))] += free * (1 - f)
    if role[:-1] == "arm" or role == "fused": pass
    for s in (role[-1] if role[:-1] == "arm" else "LR" if role == "fused" else ""):
        body_ = W.copy(); W[:] = 0; a0, a1, a2 = J["uarm" + s], J["farm" + s], J["hand" + s]; a3 = J.get("tip" + s, a2 + unit(a2 - a1) * 4); w = along(p, [a0, a1, a2, a3], [1., 1.1, .7, 1.]); up = w[:, 0] + w[:, 1]; d, t = dseg(p, a0, a1)
        pad = ss(d, C.get("padr", 3.) - .6, C.get("padr", 3.) + .6) * up; dd = (p - a0) @ unit(a1 - a0); pad = np.maximum(pad, ss(dd, .5, -1.5) * up)
        W[:, I("pad" + s)] = pad; W[:, I("uarm" + s)] = up - pad; W[:, I("farm" + s)] = w[:, 2]; W[:, I("hand" + s)] = w[:, 3]
        H = C.get("hold", {}).get(side("x" + s)[-1])
        if H:                                          # the weapon through the fist belongs to the hand wherever it is
            a, b = flip(H["line"][0]), flip(H["line"][1]); u = unit(b - a); g = flip(H["grip"]); q = (p - g) @ u; r_ = np.linalg.norm(p - a - ((p - a) @ u)[:, None] * u, axis=1); wp = (r_ < H.get("r", 9)) & (np.abs(q) > H.get("fist", 2.6)) | (r_ < H.get("core", 1.6)); wp &= ~((pad > .3) & (np.linalg.norm(p - a0, axis=1) < C.get("padsize", 11)))
            if "keep" in H: wp &= H["keep"](p * V3(MX, 1, 1))
            e = EDGE[n]; e = e[wp[e[:, 0]] & wp[e[:, 1]]]; lab = np.arange(len(p))         # only what hangs together with the shaft
            while True:
                l2 = lab.copy(); np.minimum.at(l2, e[:, 0], lab[e[:, 1]]); np.minimum.at(l2, e[:, 1], lab[e[:, 0]]); l2 = l2[l2]; l2 = l2[l2]
                if (l2 == lab).all(): break
                lab = l2
            if not H.get("loose"): wp &= np.isin(lab, np.unique(lab[wp & (r_ < H.get("core", 1.6))]))
            put(wp, "hand" + s)
        if role == "fused":                            # arms that are one piece with the body: near the arm's bones = arm
            ru, rf = C.get("armr", (3.2, 2.8)); du, tu = dseg(p, a0, a1); df, tf = dseg(p, a1, a3); m = np.maximum(ss(du - ru - (rf - ru) * tu, .5, -.5) * ss(dd, C.get("armin", -.5), C.get("armin", -.5) + 1.6), ss(df - rf, .5, -.5))
            if "armzone" in C: m = m * C["armzone"](p * V3(MX, 1, 1), side("x" + s)[-1])
            if H: m = np.where(wp, 1, m)
            W[:] = W * m[:, None] + body_ * (1 - m)[:, None]
    if role[:-1] == "arm" or role == "body" or role == "fused": pass
    elif role == "head": put(slice(None), "head")
    elif role in ("legL", "legR"):                     # a lower leg of its own
        s = role[-1]; ca, fo, toe = J["calf" + s], J["foot" + s], J["toe" + s]; w = along(p, [ca, fo, toe], [1, .9, 1]); W[:, I("calf" + s)] = w[:, 0]; W[:, I("foot" + s)] = w[:, 1] + w[:, 2]
    elif role == "chest": put(slice(None), "chest")
    else: put(slice(None), role)
    C["edges"] = EDGE[n]                               # for weights that follow the surface
    if own: own(W, p * V3(MX, 1, 1), r, I, lambda k: side(k), put)
    return W / np.maximum(W.sum(1, keepdims=True), 1e-9)
W, EDGE = {}, {}
for n, o in hi.items():
    e = np.empty(len(o.data.edges) * 2, int); o.data.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); EDGE[n] = e; w = weigh(n, P[n], SH[n]); deg = np.bincount(e.ravel(), minlength=len(w))[:, None] + 1
    hard = C["parts"][n].get("hard")
    for _ in range(0 if hard else 10): s = w.copy(); np.add.at(s, e[:, 0], w[e[:, 1]]); np.add.at(s, e[:, 1], w[e[:, 0]]); w = s / deg
    W[n] = w
for s_ in "LR":                                        # soles on the floor: the lowest points of each foot at height 0
    f_ = I("foot" + s_); q = np.concatenate([(P[n][W[n][:, f_] > .9] @ A["foot" + s_][0].T + A["foot" + s_][1])[:, 2] for n in hi if ROLE[n] in ("body", "fused", "legL", "legR")] or [np.zeros(1)])
    if len(q) > 9: A["foot" + s_][1][2] -= np.percentile(q, .5)
ZONE = {n: C["zones"](n, P[n] * V3(MX, 1, 1), SH[n], W[n], lambda k: I(side(k))) for n in hi}
if "butt" in C:                                        # the shaft behind the fist is longer than the skeleton's: shorten it
    for s0, (g, u, far, k) in C["butt"].items():
        g, u = flip(g), unit(flip(u))
        for n in hi:
            q = (P[n] - g) @ u; m = (q > far) & (W[n][:, I("hand" + SW[s0])] > .5); P[n][m] -= ((q[m] - far) * (1 - k))[:, None] * u
P0 = {n: P[n] * V3(MX, 1, 1) for n in hi}
for n, o in hi.items():
    v = P[n]; q = sum(W[n][:, i:i + 1] * (v @ A[k][0].T + A[k][1]) for i, k in enumerate(SEG)); P[n] = q; o.data.vertices.foreach_set("co", q.ravel()); o.data.update(); o.data.shade_smooth()
box = np.concatenate([p[::20] for p in P.values()]); log("box", box.min(0).round(2).tolist(), box.max(0).round(2).tolist())
# ---------- the skeleton's joints go along; everything below a moved joint keeps its place to it
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="EDIT"); inv = arm.matrix_world.inverted(); eb = arm.data.edit_bones; new = {B[k]: p for k, p in N.items() if B.get(k) in RJ}
for e in eb: e.use_connect = False
old = {e.name: (e.head.copy(), e.tail.copy()) for e in eb}
def delta(b):
    if b is None: return Vector((0, 0, 0))
    if b.name in new: return inv @ Vector(new[b.name]) - old[b.name][0]
    return delta(b.parent)
shift = {e.name: delta(e) for e in eb}
for e in eb: e.head, e.tail = old[e.name][0] + shift[e.name], old[e.name][1] + shift[e.name]
bpy.ops.object.mode_set(mode="OBJECT")
BONE = {k: REAL.get(EXTRA[k][1], EXTRA[k][1]) if k in EXTRA else B.get(k) for k in SEG}
for s in "LR":
    BONE["pad" + s] = C.get("padbone", {}).get(s, B["uarm" + s]); H = C.get("hold", {}).get(side("x" + s)[-1]); BONE["hand" + s] = H.get("bone", B["hand" + s]) if H else B["hand" + s]
# ---------- colours
Z = kits.PALETTE; ZN = list(Z); lin = lambda c: np.where(np.asarray(c) / 255 <= .04045, np.asarray(c) / 255 / 12.92, ((np.asarray(c) / 255 + .055) / 1.055) ** 2.4)
for n, o in hi.items():
    z = np.array([ZN.index(k) for k in ZN])[0:0]; names, z = ZONE[n]; me = o.data
    lo_, li_, me_, st, rg = (np.array([f(Z[k]) for k in names], float)[z] for f in (lambda q: lin(q[0]), lambda q: lin(q[1]), lambda q: q[2], lambda q: q[3], lambda q: q[4]))
    sh_ = np.array([kits.SHARE[k] for k in names], float)[z]
    for nm, a in (("cd", lo_), ("cl", li_), ("sh", sh_)): at = me.attributes.new(nm, "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", np.concatenate([a, np.ones((len(a), 1))], 1).ravel().astype(np.float32))
    for nm, a in (("metal", me_), ("st", st), ("rough", rg)): at = me.attributes.new(nm, "FLOAT", "POINT"); at.data.foreach_set("value", a.astype(np.float32))
def mat(kind):
    m = bpy.data.materials.new(kind); m.use_nodes = True; Nn, L = m.node_tree.nodes, m.node_tree.links; Nn.clear(); out = Nn.new("ShaderNodeOutputMaterial"); em = Nn.new("ShaderNodeEmission"); L.new(em.outputs[0], out.inputs[0])
    At = lambda nm: (lambda a: (setattr(a, "attribute_name", nm), a)[1])(Nn.new("ShaderNodeAttribute"))
    if kind == "share": L.new(At("sh").outputs["Color"], em.inputs[0]); return m
    if kind == "mr":
        c = Nn.new("ShaderNodeCombineColor"); L.new(At("metal").outputs["Fac"], c.inputs[0]); L.new(At("rough").outputs["Fac"], c.inputs[1]); L.new(c.outputs[0], em.inputs[0]); return m
    g = Nn.new("ShaderNodeNewGeometry"); s = Nn.new("ShaderNodeMath"); s.operation = "SUBTRACT"; L.new(g.outputs["Pointiness"], s.inputs[0]); L.new(At("st").outputs["Fac"], s.inputs[1])
    mr = Nn.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -.07; mr.inputs["From Max"].default_value = .07; L.new(s.outputs[0], mr.inputs["Value"])
    mx = Nn.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(mr.outputs[0], mx.inputs[0]); L.new(At("cd").outputs["Color"], mx.inputs[6]); L.new(At("cl").outputs["Color"], mx.inputs[7])
    v = Nn.new("ShaderNodeMix"); v.data_type = "RGBA"; v.blend_type = "MULTIPLY"; v.inputs[0].default_value = .3; nz = Nn.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9; nz.inputs["Detail"].default_value = 4; r = Nn.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = .3; r.inputs["From Max"].default_value = .7; r.inputs["To Min"].default_value = .55
    L.new(g.outputs["Position"], nz.inputs["Vector"]); L.new(nz.outputs[0], r.inputs["Value"]); L.new(mx.outputs[2], v.inputs[6]); L.new(r.outputs[0], v.inputs[7]); L.new(v.outputs[2], em.inputs[0]); return m
MAT = {k: mat(k) for k in ("base", "mr", "share")}
for o in hi.values(): o.data.materials.clear(); o.data.materials.append(MAT["base"])
# ---------- low mesh
import bmesh
low, bud = [], C.get("budget", 18000); area = {n: sum(p.area for p in o.data.polygons) ** .8 * C["parts"][n].get("tris", 1) for n, o in hi.items()}; tot = sum(area.values())
for n, o in hi.items():
    c = o.copy(); c.data = o.data.copy(); c.name = "low_" + n; sc.collection.objects.link(c); r = SH[n]; big = np.array([np.linalg.norm(np.ptp(P[n][r == k], axis=0)) if k < 400 else 0 for k in range(r.max() + 1)]); keep = big > C.get("small", 1.6) * SC; keep[0] = True
    lo_, hi_ = P0[n].min(0) - .01, P0[n].max(0) + .01; bm = bmesh.new(); bm.from_mesh(c.data); dl = bm.verts.layers.deform.verify(); u_ = (P0[n] - lo_) / (hi_ - lo_)
    for k_ in ("qx", "qy", "qz"): c.vertex_groups.new(name=k_)
    for v_, (x_, y_, z_) in zip(bm.verts, u_.tolist()): d_ = v_[dl]; d_[0], d_[1], d_[2] = x_, y_, z_
    bm.to_mesh(c.data); bm.free()
    if not keep.all():
        bm = bmesh.new(); bm.from_mesh(c.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[x for x in bm.verts if not keep[r[x.index]]], context="VERTS"); bm.to_mesh(c.data); bm.free()
    bpy.ops.object.select_all(action="DESELECT"); c.select_set(True); bpy.context.view_layer.objects.active = c
    vx = C["parts"][n].get("voxel", C.get("voxel", 0))
    if vx:                                             # surfaces with holes and doubled faces fall apart when thinned: rebuild them closed first
        m = c.modifiers.new("v", "REMESH"); m.mode = "VOXEL"; m.voxel_size = vx; m.adaptivity = 0; bpy.ops.object.modifier_apply(modifier="v")
    m = c.modifiers.new("d", "DECIMATE"); m.ratio = min(1, bud * area[n] / tot / (len(c.data.polygons) * (2 if vx else 1))); m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier="d"); c.data.materials.clear()
    for a in ("cd", "cl", "sh", "metal", "st", "rough"):
        if a in c.data.attributes: c.data.attributes.remove(c.data.attributes[a])
    st = max(1, len(P[n]) // 400000); q = (P0[n] * SC)[::st]; kd = KDTree(len(q)); [kd.insert(a, i) for i, a in enumerate(q)]; kd.balance(); pr = P[n][::st]
    qg = [c.vertex_groups[k_].index for k_ in ("qx", "qy", "qz")] if not vx else None
    def own_(v):                                       # the point it came from: near it as sculpted (kept in three vertex groups through the thinning) and as posed
        if qg: g_ = {g.group: g.weight for g in v.groups}; w_ = Vector([(g_.get(k_, 0) * (hi_[i_] - lo_[i_]) + lo_[i_]) * SC for i_, k_ in enumerate(qg)])
        else: w_ = v.co
        return min(kd.find_n(w_, 10), key=lambda t: t[2] + (np.linalg.norm(pr[t[1]] - np.array(v.co)) if qg else 0))[1]
    ix = np.array([own_(v) for v in c.data.vertices]) * st
    for k_ in ("qx", "qy", "qz"):
        if k_ in c.vertex_groups: c.vertex_groups.remove(c.vertex_groups[k_])
    lw = W[n][ix]
    # faces that bridge parts which move apart (weapon hand to shoulder, chest or leg) would hang as threads: cut them
    dom = lw.argmax(1); nm_ = np.array([("H" + k[-1]) if k[:4] == "hand" else ("F" + k[-1]) if k[:4] == "farm" else "O" for k in SEG])[dom]
    fv = np.empty(len(c.data.polygons) * 3, int); c.data.polygons.foreach_get("vertices", fv); fv = nm_[fv.reshape(-1, 3)]
    bad = np.array([any(x[0] == "H" for x in f) and any(x == "O" or (x[0] in "HF" and x[1] != [y for y in f if y[0] == "H"][0][1]) for x in f) for f in fv])
    f1 = np.empty(len(c.data.polygons) * 3, int); c.data.polygons.foreach_get("vertices", f1); f1 = f1.reshape(-1, 3); co_ = np.array([v.co for v in c.data.vertices]); kc = P0[n][ix] * SC
    for i_, j_ in ((0, 1), (1, 2), (2, 0)): bad |= np.linalg.norm(co_[f1[:, i_]] - co_[f1[:, j_]], axis=1) > 2.2 * np.linalg.norm(kc[f1[:, i_]] - kc[f1[:, j_]], axis=1) + C["parts"][n].get("tear", C.get("tear", .06))
    if "lowcut" in C["parts"][n]: k_ = C["parts"][n]["lowcut"](P0[n][ix]); f0 = np.empty(len(c.data.polygons) * 3, int); c.data.polygons.foreach_get("vertices", f0); bad |= ~k_[f0.reshape(-1, 3)].all(1)
    if bad.any() and not C["parts"][n].get("nocut"):
        bm = bmesh.new(); bm.from_mesh(c.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(bad)[0]], context="FACES_ONLY"); bm.to_mesh(c.data); bm.free(); log("cut", int(bad.sum()), "bridging faces of", n)
    comb = {}
    for i, k in enumerate(SEG): comb[BONE[k]] = comb.get(BONE[k], 0) + lw[:, i]
    bn = list(comb); M = np.stack([comb[b] for b in bn], 1); top = np.argsort(-M, 1)[:, :4]; kk = np.zeros_like(M); np.put_along_axis(kk, top, np.take_along_axis(M, top, 1), 1); M = kk / kk.sum(1, keepdims=True)
    for i, b in enumerate(bn):
        if M[:, i].max() < .02: continue
        g = c.vertex_groups.new(name=b); w = np.round(M[:, i], 2)
        for val in np.unique(w[w > 0]): g.add(np.nonzero(w == val)[0].tolist(), float(val), "REPLACE")
    low.append(c)
log("low", {c.name[4:]: len(c.data.polygons) for c in low})
# ---------- uv, bake
bpy.ops.object.select_all(action="DESELECT")
for c in low: c.select_set(True)
bpy.context.view_layer.objects.active = low[0]; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.0015, margin_method="ADD"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.0015, shape_method="AABB"); bpy.ops.object.mode_set(mode="OBJECT")
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.render.threads_mode = "FIXED"; sc.render.threads = THREADS
M = bpy.data.materials.new(NAME); M.use_nodes = True; nt = M.node_tree; SZ = {"base": TEX, "normal": TEX, "mr": TEX // 2, "ao": TEX // 2, "share": TEX // 2}; img = {k: bpy.data.images.new(k, SZ[k], SZ[k], alpha=False) for k in SZ}
for k in ("normal", "ao", "mr", "share"): img[k].colorspace_settings.name = "Non-Color"
node = nt.nodes.new("ShaderNodeTexImage")
for c in low: c.data.materials.append(M); c.data.shade_smooth()
nt.nodes.active = node; b = sc.render.bake; b.use_selected_to_active = True; b.margin = max(3, TEX // 300); b.use_clear = False; arm.hide_render = True
for k, typ, smp in (("base", "EMIT", 4), ("mr", "EMIT", 1), ("share", "EMIT", 1), ("normal", "NORMAL", 4), ("ao", "AO", 24)):
    node.image = img[k]; sc.cycles.samples = smp
    for o in hi.values(): o.data.materials[0] = MAT.get(k, MAT["base"])
    for c in low:
        for x in low: x.hide_render = x is not c
        for m_, h in hi.items(): h.hide_render = m_ != c.name[4:] and (k != "ao" or C["parts"][c.name[4:]].get("alone", False) or C["parts"][m_].get("alone", False))
        bpy.ops.object.select_all(action="DESELECT"); hi[c.name[4:]].select_set(True); c.select_set(True); bpy.context.view_layer.objects.active = c; b.cage_extrusion = .025; b.max_ray_distance = .07; bpy.ops.object.bake(type=typ)
def px(i): a = np.array(i.pixels[:], dtype=np.float32).reshape(i.size[1], i.size[0], 4); k = TEX // i.size[0]; return a if k == 1 else a.repeat(k, 0).repeat(k, 1)
ao = px(img["ao"])[..., 0]; base = px(img["base"]); base[..., :3] *= (.35 + .65 * ao)[..., None]; img["base"].pixels = base.ravel(); mr = px(img["mr"])
orm = np.ones((TEX, TEX, 4), np.float32); orm[..., 0] = ao; orm[..., 1] = np.clip(mr[..., 1], .1, 1); orm[..., 2] = mr[..., 0]; io = bpy.data.images.new("orm", TEX, TEX, alpha=False); io.colorspace_settings.name = "Non-Color"; io.pixels = orm.ravel()
srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055)
cov = base[..., :3].max(2) > .0005; log("baked; colour 5/50/95", np.percentile(base[..., :3].mean(2)[cov] * 255, (5, 50, 95)).round().tolist(), "uv used", round(float(cov.mean()), 2))
os.makedirs(f"{D}/out", exist_ok=True); np.save(f"{D}/out/{NAME}.share.npy", (np.clip(px(img["share"])[::-1, :, :3], 0, 1) * 255 + .5).astype(np.uint8))
Nn, L = nt.nodes, nt.links; bs = [x for x in Nn if x.type == "BSDF_PRINCIPLED"][0]
def tex(i): t = Nn.new("ShaderNodeTexImage"); t.image = i; i.pack(); return t
L.new(tex(img["base"]).outputs[0], bs.inputs["Base Color"]); nm = Nn.new("ShaderNodeNormalMap"); L.new(tex(img["normal"]).outputs[0], nm.inputs["Color"]); L.new(nm.outputs[0], bs.inputs["Normal"]); s = Nn.new("ShaderNodeSeparateColor"); L.new(tex(io).outputs[0], s.inputs[0]); L.new(s.outputs[1], bs.inputs["Roughness"]); L.new(s.outputs[2], bs.inputs["Metallic"])
g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree"); g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat"); gn = Nn.new("ShaderNodeGroup"); gn.node_tree = g; L.new(s.outputs[0], gn.inputs[0]); Nn.remove(node)
for h in list(hi.values()): m_ = h.data; bpy.data.objects.remove(h); bpy.data.meshes.remove(m_)
bpy.ops.object.select_all(action="DESELECT")
for c in low: c.select_set(True); c.hide_render = False
bpy.context.view_layer.objects.active = low[0]; bpy.ops.object.join(); body = bpy.context.object; body.name = NAME; body.parent = arm; body.modifiers.new("a", "ARMATURE").object = arm; arm.hide_render = False
# ---------- clips: the ones the unit plays, and a firing pose out of the sculpted pose
acts = {a.name: a for a in bpy.data.actions}; want = C["clips"]
def rotq(k): return Matrix((A[k][0] / np.cbrt(np.linalg.det(A[k][0]))).tolist()).to_quaternion()
def use(a):
    arm.animation_data_create(); arm.animation_data.action = a
    if a and hasattr(a, "slots") and len(a.slots): arm.animation_data.action_slot = [s for s in a.slots if s.target_id_type in ("OBJECT", "UNSPECIFIED")][0]
if "aimclip" in C:
    nm_, src, len_, kick, hold = C["aimclip"]; use(acts[src]); f0 = int(acts[src].frame_range[0]); fps = sc.render.fps; n_ = int(len_ * fps); bones = [B["uarmL"], B["farmL"], B["handL"], B["uarmR"], B["farmR"], B["handR"]]; keysB = [p.name for p in arm.pose.bones]; frames = []
    seg_of = {B[k + s]: k + s for k in ("uarm", "farm", "hand") for s in "LR"}
    for i in range(n_ + 1):
        sc.frame_set(f0 + 0); bpy.context.view_layer.update(); mats = {p.name: p.matrix.copy() for p in arm.pose.bones}; chest = mats[B["chest"]] @ arm.data.bones[B["chest"]].matrix_local.inverted(); ph = (i % kick) / kick; back = .035 * max(0, 1 - ph * 3); res = {}
        aw = arm.matrix_world.to_quaternion(); turn = Quaternion((0, 0, 1), math.radians(C.get("aimturn", 0)))
        for b_ in [x.name for x in arm.data.bones]:                       # parents first
            bo = arm.data.bones[b_]; par = bo.parent
            if b_ in seg_of:
                k = seg_of[b_]; q = (aw.inverted() @ turn @ rotq(k).inverted() @ aw); R = (chest.to_quaternion() if hold else Quaternion()) @ q @ bo.matrix_local.to_quaternion(); head = (res[par.name] @ par.matrix_local.inverted() @ bo.matrix_local).translation; m = R.to_matrix().to_4x4(); m.translation = head + (Vector((0, back, 0)) if False else Vector((0, 0, 0))); res[b_] = m
            else: res[b_] = (res[par.name] @ par.matrix_local.inverted() @ bo.matrix_local @ (bo.matrix_local.inverted() @ par.matrix_local @ mats[par.name].inverted() @ mats[b_])) if par else mats[b_]
        frames.append((res, back))
    a = bpy.data.actions.new(nm_); arm.animation_data.action = a
    for i, (res, back) in enumerate(frames):
        for b_ in [x.name for x in arm.data.bones]:
            bo = arm.data.bones[b_]; par = bo.parent; pb = arm.pose.bones[b_]; pb.rotation_mode = "QUATERNION"; rel = (bo.matrix_local.inverted() @ (par.matrix_local if par else Matrix()) @ (res[par.name].inverted() if par else Matrix()) @ res[b_]); pb.location = rel.translation + (bo.matrix_local.to_quaternion().inverted() @ (arm.matrix_world.to_quaternion().inverted() @ Vector((0, back, 0))) if b_ in (B["uarmR"], B["uarmL"]) else Vector((0, 0, 0))); pb.rotation_quaternion = rel.to_quaternion(); pb.scale = (1, 1, 1)
            pb.keyframe_insert("location", frame=i); pb.keyframe_insert("rotation_quaternion", frame=i)
    acts[nm_] = a
if "clipfrom" in C:                                   # a clip made for another model on the same skeleton
    for m_, n_ in C["clipfrom"]:
        with bpy.data.libraries.load(f"{D}/out/{m_}.blend") as (src_, dst_): dst_.actions = [n_]
        acts[n_] = dst_.actions[0]
if "clipmake" in C: C["clipmake"](dict(arm=arm, acts=acts, B=B, sc=sc, use=use, N=N, SC=SC, A=A, want=want, log=log, body=body))
for n_, a in list(acts.items()):
    if n_ not in want: bpy.data.actions.remove(a)
miss = [w for w in want if w not in acts]
if miss: log("MISSING clips", miss)
for tr in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(tr)
arm.animation_data.action = None                     # the exporter writes the clips that sit on tracks
for n_ in want:
    if n_ not in acts: continue
    ac = acts[n_]; ac.use_fake_user = True; tr = arm.animation_data.nla_tracks.new(); tr.name = n_; st_ = tr.strips.new(n_, int(ac.frame_range[0]), ac)
    if len(ac.slots): st_.action_slot = ac.slots[0]
bpy.ops.outliner.orphans_purge(do_recursive=False)
bpy.ops.object.select_all(action="DESELECT"); body.select_set(True); arm.select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=f"{D}/out/{NAME}.blend", compress=True)
bpy.ops.export_scene.gltf(filepath=f"{D}/out/{NAME}.glb", use_selection=True, export_animations=True, export_animation_mode="ACTIONS", export_yup=True, export_force_sampling=True)
log("done", len(body.data.polygons), "tris", len(arm.data.bones), "bones", os.path.getsize(f"{D}/out/{NAME}.glb") // 1024, "KB")
