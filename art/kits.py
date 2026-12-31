"""Print kits -> units: which files, how they are seated, where the joints are in the sculpted pose, what is painted how.

Kit files lie on their backs: feet to -Y, front up. LAY stands a part up (front to -Y, head to +Z, the figure's left is +X); "off" then moves it
onto its neighbour (mm, sole at z 0). Seats were measured on pegs and sockets with grid.py, not placed by eye. Look at them with seat.py + grid.py.
"""
import math
import numpy as np
LAY = [("X", 90)]


def turn(axis, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return {"X": np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), "Y": np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]), "Z": np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[axis]


def place(a, part):
    """points of a part as printed -> seated"""
    for ax, deg in part.get("turns", LAY): a = a @ turn(ax, deg).T
    if part.get("mir"): a = a * np.array((-1., 1, 1))
    a = a + np.array(part.get("off", (0, 0, 0)), float)
    if "grow" in part: k, g = [np.array(v, float) for v in part["grow"]]; a = (a - g) * k + g      # larger than printed, about that seated point
    return a


# zone: dark, light (sRGB), metal, where the light one starts (pointiness), roughness
PALETTE = {
    "plate": ((44, 49, 55), (142, 152, 160), .45, .50, .42), "suit": ((104, 44, 14), (222, 124, 48), 0., .50, .74), "bone": ((128, 114, 90), (236, 224, 196), .05, .50, .50), "leather": ((44, 26, 16), (130, 84, 52), 0., .50, .68),
    "black": ((16, 16, 18), (78, 78, 82), .35, .51, .46), "steel": ((66, 70, 76), (204, 208, 212), .9, .50, .30), "skin": ((104, 58, 42), (228, 172, 138), 0., .49, .58), "hair": ((70, 30, 12), (186, 96, 40), 0., .50, .74), "glow": ((40, 150, 170), (180, 244, 255), 0., .48, .4)}
# share of the three army colours (primary plate, secondary suit, trim bone) in a zone: what the Army Painter moves
SHARE = {k: (0, 0, 0) for k in PALETTE}; SHARE.update(plate=(1, 0, 0), suit=(0, 1, 0), bone=(0, 0, 1))


class Zo:
    """Zones of a part: start with one, then set others where a test holds."""
    def __init__(s, p, base): s.n = [base]; s.z = np.zeros(len(p), int)
    def on(s, q, k):
        if k not in s.n: s.n.append(k)
        s.z[q] = s.n.index(k); return s
    def out(s): return s.n, s.z


unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
ss = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
near = lambda p, c: np.linalg.norm(p - np.array(c, float), axis=1)
both = lambda p, c: np.minimum(near(p, c), near(p, (-c[0], c[1], c[2])))
MIR = lambda j: {k: v for k, v in list(j.items()) + [(k[:-1] + "R", (-v[0], v[1], v[2])) for k, v in j.items() if k[-1] == "L"]}


def chain(p, pts, blend):
    """weights along a chain of joints: one column per segment"""
    w = np.zeros((len(p), len(pts))); w[:, 0] = 1
    for i in range(1, len(pts)):
        d = unit(np.subtract(pts[min(i + 1, len(pts) - 1)], pts[i])) + unit(np.subtract(pts[i], pts[i - 1])) if i < len(pts) - 1 else unit(np.subtract(pts[i], pts[i - 1]))
        t = ss((p - np.array(pts[i])) @ unit(d), -blend, blend); w[:, i] = w[:, i - 1] * t; w[:, i - 1] *= 1 - t
    return w


# ---------- Hearthkyn: legs, torso, head, arm pair, pack
HK = "hk/"
HKJ = MIR(dict(thighL=(3.7, .7, 13.2), calfL=(4.8, .3, 8.0), footL=(5.5, 1.9, 3.3), heelL=(4.6, 4.8, 0), toeL=(7.1, -3.3, 0)))
HKJ.update(pelvis=(0, .8, 13.2), spine=(0, .7, 15.5), spine1=(0, .6, 18), chest=(0, .6, 20.5), neck=(0, -.2, 24), head=(0, -1.4, 26),
           uarmL=(7.7, 1.4, 21.9), farmL=(7.5, -.4, 17.7), handL=(5.7, -5.6, 17.3), tipL=(4.4, -8.6, 17.1), uarmR=(-8.3, 1.4, 21.9), farmR=(-10.3, .8, 17.8), handR=(-7.7, -4.6, 18.2), tipR=(-5.6, -7.4, 18.5))


def rest_of_gun(p):
    """what the first cut leaves on the hands: underside of the handguard in the left fist, a slice of the stock over the right one"""
    x, y, z = p.T
    return (x > .5) & (y < -6.7) & ((z > 17.9) | (x < 1.9) | ((x > 7) & (y < -8.3))) | (x > -9.2) & (x < -4) & (y < -2.7) & (z > 20.2)


def rifle(p):
    """the bolter across the chest: everything in front of the wrists but the left fist (what the right fist holds goes with it anyway)"""
    x, y, z = p.T
    return (y < -4.6) & ((z > 19.4) | ((x > -4) & (x < 1.7)) | ((x >= 1.7) & (z > 17.9) & (y < -6.6 - .4 * x)))


def split_arms(part, gun, J, k=1.3):
    """a pair of arms fused with its weapon -> arms alone (each on its own bones) and the weapon alone (rigid in the right hand)"""
    cut = gun; gun = lambda p: cut(p) | rest_of_gun(p); base = {a: b for a, b in part.items() if a not in ("weights", "tris")}
    return dict(arms=dict(base, cut=lambda p, r: ~gun(p), biggest=2, weights=two_arms(J)), gun=dict(base, role="handR", cut=lambda p, r: gun(p), biggest=1, hard=True, nocut=True, tris=k))


def two_arms(J):
    def f(W, p, r, I, side, put):
        W[:] = 0; left = p[:, 0] > 0
        for s, q in (("L", left), ("R", ~left)):
            w = chain(p[q], [J["uarm" + s], J["farm" + s], J["hand" + s]], 1.1); rows = np.nonzero(q)[0]
            for k, c in zip(("uarm", "farm", "hand"), w.T): W[rows, I(side(k + s))] = c
    return f


def hk_body(n, p, r, W, I):
    x, y, z = p.T; a = np.abs(x)
    return Zo(p, "suit").on((both(p, (4.9, -2.6, 8.2)) < 2.15), "plate").on(both(p, (5.0, -3.2, 11.9)) < 2.0, "plate").on((z < 3.9) & (y < 5.6), "plate").on(z < .75, "black").on((z > 13.6) & (a < 9) & (y < -3.7), "leather").on((z > 13.6) & (a > 5.2), "leather").on((z > 13.4) & (y > 4.2), "leather").on((z > 14.8) & (z < 17.4), "leather").on((a < 1.9) & (z > 13.9) & (z < 17.6) & (y < -4.2), "bone").out()


def hk_torso(n, p, r, W, I):
    x, y, z = p.T; a = np.abs(x)
    return Zo(p, "plate").on(z < 17.7, "suit").on((a < 3.1) & (y < .6) & (z > 23.4) & (near(p, (0, -1, 25.6)) < 3.5), "black").on((z > 28.1) & (y > 0), "bone").on((a < 1.1) & (z > 21.6) & (z < 24.2) & (y < -4.6), "bone").on((y > 3.6) & (z < 21.2) & (a > 3.2), "steel").out()


def hk_helmet(n, p, r, W, I):
    x, y, z = p.T; a = np.abs(x)
    return Zo(p, "plate").on((y < -2.6) & (a < 2.25) & (z > 24.6) & (z < 27.6), "skin").on((a > 2.9) & (near(np.c_[a, y, z], (3.3, -.6, 27.2)) < 1.2), "bone").on((z < 24.75) & (y < -1.4), "bone").out()


def hk_arms(n, p, r, W, I):
    x, y, z = p.T; h = np.maximum(W[:, I("handL")], W[:, I("handR")]) > .5
    return Zo(p, "suit").on((z > 20.6) & (y > -2.2), "plate").on((near(p, (8.4, -1.6, 17.4)) < 1.75) | (near(p, (-11.0, .2, 17.7)) < 1.75), "plate").on(h, "leather").out()


def hk_gun(n, p, r, W, I):
    x, y, z = p.T; return Zo(p, "black").on((z > 20.4) & (z < 22.6) & (y < -8.6 + .28 * -x) & (x > -.6) & (x < 5.8), "bone").on(x > 6.4, "steel").on(z < 19.6, "plate").out()


def hk_pack(n, p, r, W, I):
    x, y, z = p.T; a = np.abs(x)
    return Zo(p, "plate").on(z < 22.6, "black").on((z < 21.8) & (a > 3.4), "steel").on((a > 4.7) & (z > 22), "steel").on((y > 11.6) & (a < 2.2) & (z > 23) & (z < 26), "bone").out()


def left_hand(ctx):
    """In every clip the left fist keeps the grip it has in the sculpt: its place on the gun is known, the arm is bent to reach it (two bones)."""
    from mathutils import Matrix, Vector, Quaternion
    arm, acts, B, sc, A = ctx["arm"], ctx["acts"], ctx["B"], ctx["sc"], ctx["A"]; aw = arm.matrix_world
    def M4(k): m = Matrix(A[k][0].tolist()).to_4x4(); m.translation = Vector(A[k][1].tolist()); return m
    rel = aw.inverted() @ M4("handR") @ M4("handL").inverted() @ aw; rb = {k: arm.data.bones[B[k]] for k in ("uarmL", "farmL", "handL", "handR")}; worst = {}
    for n, a in acts.items():
        if n not in ctx["want"]: continue
        ctx["use"](a); f0, f1 = [int(round(x)) for x in a.frame_range]; keys = []; die = n.startswith("die"); grip = []
        for f in range(f0, f1 + 1):                                     # frames where the grip is out of reach: the hand lets go, softly
            sc.frame_set(f); q = {k: arm.pose.bones[B[k]].matrix.copy() for k in rb}; g = (q["handR"] @ rb["handR"].matrix_local.inverted() @ rel @ rb["handL"].matrix_local).translation; l = (q["farmL"].translation - q["uarmL"].translation).length + (q["handL"].translation - q["farmL"].translation).length
            grip.append(1 - ss(np.float64((g - q["uarmL"].translation).length - l), .06, .22))
        grip = np.array(grip); grip = np.min([np.r_[grip[k:], [grip[-1]] * k] for k in range(4)] + [np.r_[[grip[0]] * k, grip[:len(grip) - k]] for k in range(1, 4)], axis=0); grip = np.convolve(np.pad(grip, 3, mode="edge"), np.ones(7) / 7, "valid"); worst[n] = f"{(grip > .9).mean():.0%}"
        for f in range(f0, f1 + 1):
            sc.frame_set(f); P = {k: arm.pose.bones[B[k]].matrix.copy() for k in rb}
            on = float(grip[f - f0]) * (1. if not die else max(0., 1 - (f - f0) / 6))            # a dying man lets go
            D = P["handR"] @ rb["handR"].matrix_local.inverted() @ rel; goal = D @ rb["handL"].matrix_local
            S = P["uarmL"].translation; E = P["farmL"].translation; H = P["handL"].translation; L1, L2 = (E - S).length, (H - E).length
            T = H.lerp(goal.translation, on); d = T - S; full = d.length; reach = min(full, (L1 + L2) * .995); d = d.normalized(); T = S + d * reach
            x = (L1 * L1 - L2 * L2 + reach * reach) / (2 * reach); h = math.sqrt(max(L1 * L1 - x * x, 0))
            pole = E - S - d * (E - S).dot(d); down = Vector((0, 0, -1)); down = aw.to_3x3().inverted() @ down; down -= d * down.dot(d); pole = (pole.normalized() + down.normalized() * .6 * on).normalized(); pole = (pole - d * pole.dot(d)).normalized()
            E2 = S + d * x + pole * h
            def aim(m, old, new, at): q = old.rotation_difference(new); o = (q.to_matrix() @ m.to_3x3()).to_4x4(); o.translation = at; return o
            U = aim(P["uarmL"], E - S, E2 - S, S); F = aim(P["farmL"], H - E, T - E2, E2); q = P["handL"].to_quaternion().slerp(goal.to_quaternion(), on); G = q.to_matrix().to_4x4(); G.translation = T
            keys.append((f, U, F, G))
        for f, U, F, G in keys:
            sc.frame_set(f); 
            for k, m in (("uarmL", U), ("farmL", F), ("handL", G)): pb = arm.pose.bones[B[k]]; pb.rotation_mode = "QUATERNION"; pb.matrix = m; ctx["arm"].update_tag(); import bpy; bpy.context.view_layer.update(); pb.keyframe_insert("rotation_quaternion", frame=f); pb.keyframe_insert("location", frame=f)
    ctx["log"]("left hand on the gun, share of each clip:", worst)


def on_floor(ctx, eps=.012):
    """Kin are thicker than the rig's man: lift the whole figure, frame by frame, by what sinks into the ground (loops stay loops)."""
    import bpy
    arm, sc, body = ctx["arm"], ctx["sc"], ctx["body"]; root = [b for b in arm.pose.bones if b.parent is None and b.name == "bip01"][0]; aw = np.array(arm.matrix_world.to_3x3()); up = np.linalg.solve(aw, np.array((0, 0, 1.))); told = {}
    for n in ctx["want"]:
        if n not in ctx["acts"]: continue
        a = ctx["acts"][n]; ctx["use"](a); f0, f1 = [int(round(x)) for x in a.frame_range]; low = []
        for f in range(f0, f1 + 1):
            sc.frame_set(f); e = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); q = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", q); q = q.reshape(-1, 3) @ np.array(e.matrix_world.to_3x3()).T[:, 2] + e.matrix_world.translation.z; low.append(np.percentile(q, .15)); e.to_mesh_clear()
        need = np.maximum(-np.array(low) - eps, 0); told[n] = round(float(need.max()), 2)
        if need.max() < .01: continue
        die = n.startswith("die"); pad = 3; w = np.pad(need, pad, mode="edge" if die else "wrap"); w = np.max([w[k:len(w) - 2 * pad + k] for k in range(2 * pad + 1)], axis=0); w = np.convolve(np.pad(w, pad, mode="edge" if die else "wrap"), np.ones(2 * pad + 1) / (2 * pad + 1), "valid")
        if not die: w[-1] = w[0]
        M = []
        for f in range(f0, f1 + 1): sc.frame_set(f); M.append(root.matrix.copy())
        for f, m, h in zip(range(f0, f1 + 1), M, w):
            sc.frame_set(f); m = m.copy(); m.translation = [m.translation[i] + up[i] * h for i in range(3)]; root.matrix = m; bpy.context.view_layer.update(); root.keyframe_insert("location", frame=f)
    ctx["log"]("lifted onto the floor by up to", told)


def on_feet(ctx):
    """on_floor; while he stands only legs and trunk count: a long barrel that dips in a swing must not lift him off his feet"""
    class NoArms:
        def __init__(s, o):
            g = {g.index: g.name for g in o.vertex_groups}; bones = ctx["arm"].data.bones; s.o = o
            a = {b.name for k in ("uarmL", "uarmR") for b in [bones[ctx["B"][k]]] + list(bones[ctx["B"][k]].children_recursive)}; s.i = [v.index for v in o.data.vertices if sum(x.weight for x in v.groups if g[x.group] in a) < .02]
        def evaluated_get(s, d): s.e = s.o.evaluated_get(d); s.matrix_world = s.e.matrix_world; return s
        def to_mesh(s): s.m = s.e.to_mesh(); s.vertices = s; return s
        def __len__(s): return len(s.i)
        def foreach_get(s, k, q): a = np.empty(len(s.m.vertices) * 3, np.float32); s.m.vertices.foreach_get(k, a); q[:] = a.reshape(-1, 3)[s.i].ravel()
        def to_mesh_clear(s): s.e.to_mesh_clear()
    die = lambda n: n.startswith("die"); on_floor(dict(ctx, body=NoArms(ctx["body"]), want=[n for n in ctx["want"] if not die(n)])); on_floor(dict(ctx, want=[n for n in ctx["want"] if die(n)]))


def close_plate(a, r): a = a.copy(); a[np.isin(r, (1, 3, 4, 5)), 1] -= .12; return a


HEARTHKYN = {
    "body": dict(file=HK + "Legs_-_Pose_1.stl", role="body", off=(0, 7, 9.4)),
    "torso": dict(file=HK + "Upper_Body.stl", role="chest", off=(0, 5.7, 22.9), weights=lambda W, p, r, I, side, put: (W.__setitem__(slice(None), 0), W.__setitem__((slice(None), I("chest")), ss(p[:, 2], 16.4, 19.6)), W.__setitem__((slice(None), I("pelvis")), 1 - ss(p[:, 2], 16.4, 19.6)))),
    "head": dict(file=HK + "Head_6_-_Helmeted.stl", role="head", off=(-14, 15.35, -2.65), tris=1.7),
    **split_arms(dict(file=HK + "Both_Arms_-_Bolter.stl", role="chest", off=(4, 4.7, 19.6)), rifle, HKJ),
    "pack": dict(file=HK + "Backpack.stl", role="chest", off=(-22.95, 16, -3), fix=close_plate, tris=.8),
}
ZONES = {"body": hk_body, "torso": hk_torso, "head": hk_helmet, "arms": hk_arms, "gun": hk_gun, "pack": hk_pack}
ST_CLIPS = ["idle_1", "idle_2", "idle_3", "run_2", "run_3", "melee_1", "melee_2", "melee_3", "idle_fire_hellgun", "die_1", "die_2", "die_3"]
KITS = {
    "hearthkyn": dict(rig="storm_trooper", sc=.084, hipx=.10, budget=19000, size=.86, parts=HEARTHKYN, J=HKJ,
        hold={"R": dict(tip=(.96, -.28, 0), edge=(0, 0, 1), rtip=(-.32, -.719, -.617), redge=(-.045, -.639, .768), line=((0, 0, 0), (0, 0, 1)), grip=(0, 0, 0), keep=lambda p: p[:, 0] > 999)},
        waist=(40, 41), legr=(4.0, 3.5, 3.4), footr=4.4, hipb=2.2, kneeb=2.2, swing=.3, tear=.05, small=.6,
        zones=lambda n, p, r, W, I: ZONES[n](n, p, r, W, I), clips=ST_CLIPS, clipmake=lambda c: (left_hand(c), on_feet(c)), map={"height": None, "die": ["die_1", "die_3"]}),
}
# ground speed of the move clips, measured by footspeed.py (feet do not slide at it)
MOVE = {"hearthkyn": {"moveSpeed": 5.05}}
OTHER = {}

# every other group of models has its own table file kits_<group>.py (dicts KITS, MOVE, OTHER; it may use the names above with "from kits import ...")
import glob, importlib, os, sys  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.modules.setdefault("kits", sys.modules[__name__])
for _f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kits_*.py"))):
    _m = importlib.import_module(os.path.basename(_f)[:-3]); KITS.update(getattr(_m, "KITS", {})); MOVE.update(getattr(_m, "MOVE", {})); OTHER.update(getattr(_m, "OTHER", {}))
