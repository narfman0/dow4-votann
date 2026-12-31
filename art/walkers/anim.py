"""anim.py -- <steeljack|steeljack_gauntlet|steeljack_disintegrator> [--only=clip,clip]: pose tables (sj_clips.py) -> baked bone keys, checks, <KITS>/out/<model>.glb.

Lengths in kit units measured from the middle of the stance on the floor; -Y is forward, +X its left. Angles in degrees:
(pitch forward, yaw to its left, roll to its right). Channels of a pose (all have a default, see BASE):
  p pelvis offset; pr cr hr turn of pelvis, chest, head
  fR fL foot: ankle x, y, height of the LOWEST sole point, pitch (toe down +), yaw; the ankle height follows, so a sole never sinks
  g right hand, s and b direction of the weapon and of its edge; h left hand, hh its turn, two = 1: left hand on the shaft
  cs 1 = g s b h are carried by the chest (numbers as if it stood straight), 0 = fixed in the world; eR eL elbow direction
  gR gL turn of a gun arm's forearm when the model has no weapon hand; air = whole body off the floor allowed
"""
import bpy, sys, os, math, importlib
import numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.environ.get("KITS", os.path.expanduser("~/.cache/votann")); sys.path[:0] = [HERE, os.path.dirname(HERE)]; ARG = sys.argv[sys.argv.index("--") + 1:]; NAME = ARG[0]
ARMS = {"steeljack": "guns", "steeljack_gauntlet": "fists", "steeljack_disintegrator": "guns"}[NAME]; SC = .04; ORG = Vector((0, 0, 0)); V = Vector; FPS = 30
bpy.ops.wm.open_mainfile(filepath=f"{D}/walkers/{NAME}.blend"); sc = bpy.context.scene; sc.render.fps = FPS; arm = bpy.data.objects["rig"]; o = bpy.data.objects[NAME]
def pod(M, P, H):
    if "dn_pod" in REST: M["dn_pod"] = (M["dn_chest"][0] @ H["E"](*P["pd"]), H["at"]("dn_chest", H["J"]["pod"]))
C = dict(guns="lr" if ARMS == "guns" else "-", padfollow=.25, weapon="dn_farm_r", base={"pd": (0, 0, 0)}, extra=pod)
J = {k: V(p) / SC for k, p in arm["J"].to_dict().items()}; REST = {b.name: b.matrix_local.copy() for b in arm.data.bones}; PAR = {b.name: b.parent.name if b.parent else None for b in arm.data.bones}; HEAD = {b: m.translation / SC for b, m in REST.items()}; ORDER = [b.name for b in arm.data.bones]
R3 = lambda a, ax: Matrix.Rotation(math.radians(a), 3, ax)
def E(p, y=0, r=0): return R3(y, "Z") @ R3(p, "X") @ R3(r, "Y")
def frame(a, b): a = a.normalized(); b = (b - a * b.dot(a)).normalized(); return Matrix((a, b, a.cross(b))).transposed()
def mix(A, B, t): return A.to_quaternion().slerp(B.to_quaternion(), t).to_matrix()
def limb(root, tgt, l1, l2, hint):
    """Two-bone reach: middle joint, end, bend axis."""
    d = tgt - root; L = min(max(d.length, abs(l1 - l2) + .1), (l1 + l2) * .998); u = d.normalized(); a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - a * a, 0)); q = (hint - u * hint.dot(u)).normalized(); return root + u * a + q * h, root + u * L, u.cross(q)
ln = lambda a, b: (J[b] - J[a]).length
# mesh by bone, for floor and collision checks
n = len(o.data.vertices); co = np.empty(n * 3); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3) / SC; own = np.array([o.vertex_groups[v.groups[0].group].name for v in o.data.vertices]); IDX = {b: np.nonzero(own == b)[0] for b in np.unique(own)}
tri = np.empty(len(o.data.polygons) * 3, int); o.data.polygons.foreach_get("vertices", tri); tri = tri.reshape(-1, 3)
SOLE = {s: co[IDX["dn_foot_" + s]] - np.array(J["ankle" + s]) for s in "lr"}; SOLE = {s: q[q[:, 2] < q[:, 2].min() + 1.5] for s, q in SOLE.items()}
def world(M, b): R, h = M[b]; return (co[IDX[b]] - np.array(HEAD[b])) @ np.array(R).T + np.array(h)
HINGE = {s: (lambda d: (V((1, 0, 0)) - d * d.x).normalized())((J["elbow" + s] - J["arm" + s]).normalized()) for s in "lr"}
S0, B0 = V((0, -1, 0)), V((0, 0, -1)); ON = V(C.get("onshaft", (0, 1, 0))); GUN = C.get("guns", False)


def solve(P):
    M = {"dn_root": (Matrix.Identity(3), V((0, 0, 0)))}; e = lambda k: E(*P[k]); at = lambda b, x: M[b][1] + M[b][0] @ (x - HEAD[b])
    rp = e("pr"); M["dn_pelvis"] = (rp, J["pelvis"] + V(P["p"])); M["dn_chest"] = (rp @ e("cr"), at("dn_pelvis", J["chest"])); c = M["dn_chest"][0]
    M["dn_head"] = (c @ e("hr"), at("dn_chest", J["head"]))
    for s in "lr":
        k = 1 if s == "l" else -1; f = P["f" + s.upper()]; Rf = E(f[3], f[4]); low = (SOLE[s] @ np.array(Rf).T)[:, 2].min(); an = V((f[0], f[1], f[2] - low)); hip = at("dn_pelvis", J["hip" + s]); hint = E(0, P["pr"][1] * .5 + f[4] * .5) @ V((k * P["kn"][0], -1, .1)); hint = hint.lerp(rp @ V((0, -.3, -1)), P["kd"][0])
        kn, an, ax = limb(hip, an, ln("hip" + s, "knee" + s), ln("knee" + s, "ankle" + s), hint)
        Rt = frame(kn - hip, -ax) @ frame(J["knee" + s] - J["hip" + s], V((1, 0, 0))).transposed(); Rc = frame(an - kn, -ax) @ frame(J["ankle" + s] - J["knee" + s], V((1, 0, 0))).transposed()
        M["dn_thigh_" + s] = (Rt, hip); M["dn_shin_" + s] = (Rc, kn); M["dn_knee_" + s] = (mix(Rt, Rc, .5), kn); M["dn_foot_" + s] = (Rf, an)
    # arms: the shoulder guard goes part of the way with the arm and carries the arm's own joint
    cs = P["cs"][0]; place = lambda x: at("dn_chest", V(x)).lerp(V(x), 1 - cs); way = lambda d: (c @ V(d).normalized()).lerp(V(d).normalized(), 1 - cs); g = place(P["g"]); Rw = frame(way(P["s"]), way(P["b"])) @ frame(S0, B0).transposed(); two = P["two"][0]; root = {s: at("dn_chest", J["arm" + s]) for s in "lr"}; reach = {s: (ln("arm" + s, "elbow" + s) + ln("elbow" + s, "wrist" + s)) * .99 for s in "lr"}
    def pull(x, s): d = x - root[s]; return root[s] + d * min(1, reach[s] / d.length)
    for _ in range(3):
        if not GUN:
            for _ in range(25):
                if two > .02: L = g + Rw @ ON; g += (pull(L, "l") - L) * min(1, two * 1.5)
                g = pull(g, "r")
        else: g = pull(g, "r")
        tgt = {"r": g, "l": place(P["h"]).lerp(g + Rw @ ON, two)}
        for s in "rl":
            k = 1 if s == "l" else -1
            if GUN and s in GUN:                       # a gun arm: shoulder turn and elbow turn given outright
                q = P["g" + s.upper()]; Ra = c @ E(q[0], q[1], q[2]); el = root[s] + Ra @ (J["elbow" + s] - J["arm" + s]); Rf = Ra @ Matrix.Rotation(math.radians(q[3]), 3, HINGE[s]); wr = el + Rf @ (J["wrist" + s] - J["elbow" + s])
            else:
                x, y, z = P["e" + s.upper()]; el, wr, ax = limb(root[s], tgt[s], ln("arm" + s, "elbow" + s), ln("elbow" + s, "wrist" + s), c @ V((k * x, y, z)))
                Ra = frame(el - root[s], ax) @ frame(J["elbow" + s] - J["arm" + s], V((1, 0, 0))).transposed(); Rf = frame(wr - el, ax) @ frame(J["wrist" + s] - J["elbow" + s], V((1, 0, 0))).transposed()
            pad = mix(c, Ra, C.get("padfollow", .6)); M["dn_pad_" + s] = (pad, at("dn_chest", J["pad" + s])); root[s] = at("dn_pad_" + s, J["arm" + s]); M["dn_arm_" + s] = (Ra, root[s]); M["dn_farm_" + s] = (Rf, el); M["dn_elbow_" + s] = (mix(Ra, Rf, .5), el)
            if "dn_hand_" + s in PAR: free = Rf @ E(*P["hh"]); M["dn_hand_" + s] = ((Rw if s == "r" and not GUN else mix(free, Rw, two) if two > 0 and not GUN else free), wr)
    if "extra" in C: C["extra"](M, P, dict(at=at, E=E, J=J, V=V, mix=mix))
    for b in ORDER:
        if b not in M: M[b] = (M[PAR[b]][0], at(PAR[b], HEAD[b]))
    low = min(world(M, b)[:, 2].min() for b in IDX if b != "dn_weapon"); lie = P["lie"][0]; lift = max(0, -low) * min(1, lie * 4) + min(0, -low) * max(0, lie * 2 - 1)      # down on the ground: exactly on it
    if lie > 0: M = {b: (r, h + V((0, 0, lift))) if b != "dn_root" else (r, h) for b, (r, h) in M.items()}
    return M, low
def curve(keys, t, loop):
    """Monotone cubic through (frame, tuple) keys: no overshoot, so planted feet stay planted."""
    T = np.array([k[0] for k in keys], float); Y = np.array([k[1] for k in keys], float)
    if len(T) == 1: return Y[0]
    h = np.diff(T)[:, None]; d = np.diff(Y, axis=0) / h; m = np.zeros_like(Y); hm = lambda a, b: np.where(a * b > 0, 2 * a * b / np.where(a + b == 0, 1, a + b), 0)
    if len(T) > 2: m[1:-1] = hm(d[:-1], d[1:])
    if loop and len(T) > 2: m[0] = m[-1] = hm(d[-1], d[0])
    i = min(max(np.searchsorted(T, t, "right") - 1, 0), len(T) - 2); H = h[i, 0]; x = min(max((t - T[i]) / H, 0), 1); return Y[i] * (2 * x**3 - 3 * x**2 + 1) + m[i] * H * (x**3 - 2 * x**2 + x) + Y[i + 1] * (3 * x**2 - 2 * x**3) + m[i + 1] * H * (x**3 - x**2)
def walk_feet(L, stride, x, stand=.6, lift=5., yaw=0, mid=0., toe=22, heel=-10):
    """Both feet of a walk: on the ground they move back at one speed (stride per L frames), so nothing slides."""
    st = stand * L; v = stride / L; y0 = mid - v * st / 2; Yf = lambda f: y0 + v * f; out = {}
    for s, k, sh in (("R", -1, 0), ("L", 1, L / 2)):
        K = [(0, (k * x, Yf(0), 0, heel, k * yaw)), (.1 * L, (k * x, Yf(.1 * L), 0, 0, k * yaw)), (st * .78, (k * x, Yf(st * .78), 0, 0, k * yaw)), (st, (k * x, Yf(st), 0, toe, k * yaw)), (st + .4 * (L - st), (k * x, mid + v * st * .12, lift, toe * .8, k * yaw)), (st + .8 * (L - st), (k * x, y0 - v * L * .01, lift * .6, heel * .9, k * yaw))]
        # sample the loop shifted, so both feet are the same curve half a cycle apart
        loop = K + [(L, K[0][1])]; out["f" + s] = [(f, tuple(curve(loop, (f - sh) % L, True))) for f in range(L + 1)]
    return out


ANK = {s: tuple(J["ankle" + s]) for s in "lr"}; WR = {s: tuple(J["wrist" + s]) for s in "lr"}; Z5 = (0, 0, 0)
BASE = dict(p=Z5, pr=Z5, cr=Z5, hr=Z5, fR=(ANK["r"][0], ANK["r"][1], 0, 0, 0), fL=(ANK["l"][0], ANK["l"][1], 0, 0, 0), g=WR["r"], s=(0, -1, 0), b=(0, 0, -1), h=WR["l"], hh=Z5, two=(0,), cs=(0,), eR=(.35, .6, -.7), eL=(.35, .6, -.7), gR=(0, 0, 0, 0), gL=(0, 0, 0, 0), kn=(.12,), kd=(0,), lie=(0,)); BASE.update(C.get("base", {}))
CL = importlib.import_module("sj_clips"); CLIPS = CL.make(dict(ARMS=ARMS, BASE=BASE, walk_feet=walk_feet, ANK=ANK, WR=WR, J=J)); only = [a[7:].split(",") for a in ARG if a.startswith("--only=")]; CLIPS = {k: v for k, v in CLIPS.items() if not only or k in only[0]}
WPN = C.get("weapon", "dn_weapon"); arm.animation_data_create(); BODY = [b for b in IDX if b in C.get("solid", ("dn_chest", "dn_pelvis", "dn_thigh_l", "dn_thigh_r", "dn_shin_l", "dn_shin_r", "dn_head"))]; tb = own[tri[:, 0]]
def bvh(M, bs):
    v, f, k = [], [], 0
    for b in bs: q = world(M, b); mp = np.full(n, -1); mp[IDX[b]] = np.arange(len(q)); f.append(mp[tri[tb == b]] + k); v.append(q); k += len(q)
    return BVHTree.FromPolygons(np.concatenate(v).tolist(), np.concatenate(f).tolist())
for nme, (length, ch, loop) in CLIPS.items():
    bad = set(ch) - set(BASE); assert not bad, bad; a = bpy.data.actions.new(nme); arm.animation_data.action = a; last = {}; lows, wl, hit, miss, slide = [], [], [], [], {}
    for fr in range(length + 1):
        P = {k: tuple(curve(ch[k], fr, loop)) if k in ch else BASE[k] for k in BASE}; M, low = solve(P); pose = {b: Matrix.Translation(h * SC) @ (r @ REST[b].to_3x3()).to_4x4() for b, (r, h) in M.items()}; lows.append(low)
        for b in ORDER:
            pb = arm.pose.bones[b]; p = PAR[b]; m = ((pose[p] @ REST[p].inverted() @ REST[b]) if p else REST[b]).inverted() @ pose[b]; pb.rotation_mode = "QUATERNION"; q = m.to_quaternion()
            if b in last and q.dot(last[b]) < 0: q.negate()
            last[b] = q.copy(); pb.location = m.to_translation(); pb.rotation_quaternion = q; pb.keyframe_insert("location", frame=fr); pb.keyframe_insert("rotation_quaternion", frame=fr)
        if WPN in IDX: wl.append(world(M, WPN)[:, 2].min())
        for s in "RL":                                      # did the foot get where it was sent?
            f = P["f" + s]; miss.append((M["dn_foot_" + s.lower()][1] - V((f[0], f[1], M["dn_foot_" + s.lower()][1].z))).length)
        if fr % 4 == 0 and WPN in IDX: B_ = bvh(M, BODY); hit.append(len(bvh(M, [WPN]).overlap(B_)))
    a.use_fake_user = True; t = arm.animation_data.nla_tracks.new(); t.name = nme; t.strips.new(nme, 0, a); arm.animation_data.action = None; f1 = lambda x: [int(round(v)) for v in x[::4]]
    print("PART", nme, length, "frames | lowest body", round(min(lows), 1), "| weapon lowest", f1(wl), "| weapon through body", hit, "| foot off target max", round(max(miss), 1), flush=True)
    if not loop and nme.startswith("die"): print("PART   end: lowest point of each bone", {b[3:]: round(float(world(M, b)[:, 2].min()), 1) for b in IDX})
if True:
    out = f"{D}/out/{NAME}.glb"; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); arm.select_set(True); bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_animation_mode="NLA_TRACKS", export_yup=True, export_force_sampling=True, export_optimize_animation_size=False)
    q = co * SC; print("PART glb", os.path.getsize(out) // 1024, "KB", len(o.data.polygons), "tris", len(arm.data.bones), "bones, rest box", q.min(0).round(2).tolist(), q.max(0).round(2).tolist())
