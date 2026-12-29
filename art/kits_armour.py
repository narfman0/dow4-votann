"""Armoured units: Hearthguard, their leader, the Champion, Thunderkyn, and what the pack says about the walkers of walkers/.

Hearthguard parts lie in one place already (one shift for all); only the right pauldron is the left one mirrored, the left arm lies 7.5 mm
too far out, and the closed helmet comes from the Champion's kit (its rim laid on the rim of the helmeted body in "Head 3.stl").
"""
import numpy as np
from kits import LAY, MIR, PALETTE, Zo, both, chain, near, on_floor, ss, unit  # noqa: F401

HG, EC, TK = "hg/", "ec/", "tk/"
HGO = (-16.05, 17.5, -3.4)                             # stands the kit up on its own feet
HEARTHGUARD = {
    "body": dict(file=HG + "Body_1.stl", role="body", off=HGO),
    "head": dict(file=EC + "Head_5_-_Helmet_Closed.stl", role="head", off=(-14.485, 2.86, 5.62)),
    "padL": dict(file=HG + "Big_Pauldron_-_Left.stl", role="padL", off=HGO),
    "padR": dict(file=HG + "Big_Pauldron_-_Left.stl", role="padR", off=(16.05, 17.5, -3.4), mir=True),
    "armR": dict(file=HG + "Right_Arm_-_Magmatropic_Atomizer.stl", role="armR", off=HGO),
    "armL": dict(file=HG + "Left_Arm_-_Seismic_Gauntlet_2.stl", role="armL", off=(-23.55, 17.5, -3.4)),
}


def shell_weights(table, soft=(), chains=None, small=600):
    """Armour plates move whole: table = {segment without side: shell numbers}; "soft" shells keep the weights fit_human found; chains = {shell: function
    (points) -> [(segment, weight), ...]}; every other piece (rivets) goes with the plate it sits on. The side comes from where the piece lies."""
    chains = chains or {}; seg = {k: b for b, l in table.items() for k in l}
    def f(W, p, r, I, side, put):
        from mathutils.kdtree import KDTree
        W0 = W.copy(); n = int(r.max()) + 1; done = np.zeros(len(p), bool); name = lambda b, q: side(b + ("L" if p[q, 0].mean() > 0 else "R")) if b in ("thigh", "calf", "foot", "uarm", "farm", "hand", "pad") else side(b)
        for k in range(n):
            q = r == k
            if k in chains:
                W[q] = 0
                for b, w in chains[k](p[q]): W[q, I(name(b, q))] += w
            elif k in soft: W[q] = W0[q]
            elif k in seg: put(q, name(seg[k], q))
            else: continue
            done |= q
        ix = np.nonzero(done)[0][::3]; kd = KDTree(len(ix)); [kd.insert(p[i], j) for j, i in enumerate(ix)]; kd.balance()
        for k in np.unique(r[~done]):
            q = np.nonzero(r == k)[0]; near_ = [ix[kd.find(p[i])[1]] for i in q[::max(1, len(q) // 24)]]; w = W[near_].mean(0); b = np.zeros_like(w); b[w.argmax()] = 1; W[q] = b
    return f


def by_shell(p, r, base, table):
    """paint by piece: table = {colour: shell numbers}"""
    z = Zo(p, base)
    for k, l in table.items(): z.on(np.isin(r, list(l)), k)
    return z


def lie_down(ctx, back, eps=.015):
    """Deaths of figures with long heavy arms: trunk and legs are lifted onto the ground, the arms are turned up at the shoulder until they lie on it
    (lifting the whole man by what his gun sinks would leave him hanging in the air)."""
    import bpy, math
    from mathutils import Quaternion, Vector
    arm, sc, body, B = ctx["arm"], ctx["sc"], ctx["body"], ctx["B"]; root = arm.pose.bones["bip01"]; aw = arm.matrix_world; A3 = np.array(aw.to_3x3()); up = np.linalg.solve(A3, np.array((0, 0, 1.))); told = {}
    gn = {g.index: g.name for g in body.vertex_groups}; LIMB = ("uarmL", "uarmR", "thighL", "thighR"); far = {s: {b.name for b in [arm.data.bones[B[s]]] + list(arm.data.bones[B[s]].children_recursive)} for s in LIMB}
    own = {s: np.array([sum(g.weight for g in v.groups if gn[g.group] in far[s]) > .95 for v in body.data.vertices]) for s in LIMB}; arms = np.array([sum(g.weight for g in v.groups if gn[g.group] in far["uarmL"] | far["uarmR"]) > .02 for v in body.data.vertices]); legs = own["thighL"] | own["thighR"]
    def verts():
        e = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); q = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", q); q = q.reshape(-1, 3) @ np.array(e.matrix_world.to_3x3()).T + np.array(e.matrix_world.translation); e.to_mesh_clear(); return q
    def soft(w, pad): w = np.pad(w, pad, mode="edge"); w = np.max([w[k:len(w) - 2 * pad + k] for k in range(2 * pad + 1)], axis=0); return np.convolve(np.pad(w, pad, mode="edge"), np.ones(2 * pad + 1) / (2 * pad + 1), "valid")
    for n in [n for n in ctx["want"] if n.startswith("die") and n in ctx["acts"]]:
        a = ctx["acts"][n]; ctx["use"](a); f0, f1 = [int(round(x)) for x in a.frame_range]; F = range(f0, f1 + 1); low = []
        if n in back:                                   # he ends propped on one wide shoulder: turn him flat on his back while he falls
            sc.frame_set(f1); P = {k: aw @ arm.pose.bones[B[k]].matrix for k in ("pelvis", "chest", "neck")}; U = (P["neck"].translation - P["pelvis"].translation).normalized(); front = (P["chest"].to_3x3() @ (aw @ arm.data.bones[B["chest"]].matrix_local).to_3x3().inverted() @ Vector((0, -1, 0))).normalized()
            flat = Vector((U.x, U.y, 0)).normalized(); q1 = U.rotation_difference(flat); g = q1 @ front; Z = Vector((0, 0, 1)); g = (g - flat * g.dot(flat)).normalized(); q2 = Quaternion(flat, math.atan2(g.cross(Z).dot(flat), g.dot(Z))); q = q2 @ q1; M = []
            for f in F: sc.frame_set(f); M.append((aw @ root.matrix, aw @ arm.pose.bones[B["pelvis"]].matrix.translation))
            for f, (m, c) in zip(F, M): sc.frame_set(f); x = Quaternion().slerp(q, float(ss((f - f0) / (f1 - f0), *back[n]))); o = (x.to_matrix() @ m.to_3x3()).to_4x4(); o.translation = c + x @ (m.translation - c); root.rotation_mode = "QUATERNION"; root.matrix = aw.inverted() @ o; bpy.context.view_layer.update(); root.keyframe_insert("location", frame=f); root.keyframe_insert("rotation_quaternion", frame=f)
            for k in ("thighL", "thighR", "calfL", "calfR", "uarmL", "uarmR", "farmL", "farmR"):          # and let him stretch out
                pb = arm.pose.bones[B[k]]; K = []
                for f in F: sc.frame_set(f); K.append(pb.matrix_basis.to_quaternion())
                pb.rotation_mode = "QUATERNION"
                for f, x in zip(F, K): pb.rotation_quaternion = x.slerp(Quaternion(), .85 * float(ss((f - f0) / (f1 - f0), *back[n]))); pb.keyframe_insert("rotation_quaternion", frame=f)
        for f in F: sc.frame_set(f); low.append(np.percentile(verts()[~(arms | legs) if n in back else ~arms][:, 2], .15))
        w = soft(np.maximum(-np.array(low) - eps, 0), 3); M = []
        for f in F: sc.frame_set(f); M.append(root.matrix.copy())
        for f, m, h in zip(F, M, w): sc.frame_set(f); m = m.copy(); m.translation = [m.translation[i] + up[i] * h for i in range(3)]; root.matrix = m; bpy.context.view_layer.update(); root.keyframe_insert("location", frame=f)
        told[n] = [round(float(w.max()), 2)]
        for s in LIMB if n in back else LIMB[:2]:
            if not own[s].any(): continue                # arms that are stiff with the trunk
            pb = arm.pose.bones[B[s]]; V = []; hang = s[:-1] == "thigh"
            for f in F:
                sc.frame_set(f); q = verts()[own[s]]; S = np.array(aw @ pb.matrix.translation); C = np.array(aw @ arm.pose.bones[B["chest"]].matrix.translation); d = q.mean(0) - S; o = S - C; h = np.array((d[0], d[1], 0)) + (0 if hang else .5) * np.array((o[0], o[1], 0)) / max(1e-6, np.hypot(o[0], o[1])) * np.linalg.norm(d); h /= max(1e-6, np.linalg.norm(h)); k = np.cross(h, (0, 0, 1.)); r = q - S; t = 0.
                lowest = lambda t: np.percentile((r @ np.array(Quaternion(k, t).to_matrix()).T)[:, 2] + S[2], .6)
                while t < 1.9 and lowest(t) < -eps: t += .03
                if n in back and t == 0:                # nothing under him: down until it lies
                    while t > -.9 and lowest(t - .03) > -eps: t -= .03
                    t *= float(ss((f - f0) / (f1 - f0), *back[n]))
                V.append(k * t)
            V = np.array(V); t = np.linalg.norm(V, axis=1); g = soft(t, 1 if n in back else 4); D = np.stack([np.convolve(np.pad(V[:, i], 6, mode="edge"), np.ones(13) / 13, "valid") for i in range(3)], 1); D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-6); told[n].append(round(float(g.max()), 2)); K = []
            if g.max() < .02: continue
            for f, k, x in zip(F, D, g): sc.frame_set(f); m = (aw @ pb.matrix); o = (Quaternion(Vector(k), float(x)).to_matrix() @ m.to_3x3()).to_4x4(); o.translation = m.translation; K.append(aw.inverted() @ o)
            for f, m in zip(F, K): sc.frame_set(f); pb.rotation_mode = "QUATERNION"; pb.matrix = m; bpy.context.view_layer.update(); pb.keyframe_insert("rotation_quaternion", frame=f)
    ctx["log"]("deaths: lift, arms (and legs) turned (rad)", told)


def stand(ctx, eps=.012):
    """on_floor of kits.py, but only legs and trunk count: a blade or fist that dips into the ground in a swing must not lift the man off his feet"""
    class Body:                                        # what on_floor asks of the figure, without the arms
        def __init__(s, o): s.o = o; g = {g.index: g.name for g in o.vertex_groups}; a = {b.name for k in "LR" for b in [ctx["arm"].data.bones[ctx["B"]["uarm" + k]]] + list(ctx["arm"].data.bones[ctx["B"]["uarm" + k]].children_recursive)}; s.i = [v.index for v in o.data.vertices if sum(x.weight for x in v.groups if g[x.group] in a) < .02]
        def evaluated_get(s, d): s.e = s.o.evaluated_get(d); s.matrix_world = s.e.matrix_world; return s
        def to_mesh(s): s.m = s.e.to_mesh(); s.vertices = s; return s
        def __len__(s): return len(s.i)
        def foreach_get(s, k, q): a = np.empty(len(s.m.vertices) * 3, np.float32); s.m.vertices.foreach_get(k, a); q[:] = a.reshape(-1, 3)[s.i].ravel()
        def to_mesh_clear(s): s.e.to_mesh_clear()
    on_floor(dict(ctx, body=Body(ctx["body"])), eps)


def floor(c, back={"die_1": (.3, .6)}): stand(dict(c, want=[w for w in c["want"] if not w.startswith("die")])); lie_down(c, back)


def short_blade(a, r):
    """the blade is as long as his leg and would drag on the ground: a quarter shorter"""
    a = a.copy(); u = unit((8.1, -12.1, -4.5)); q = np.isin(r, (13, 21, 28, 34, 35, 40, 45, 46)); t = np.maximum((a - np.array((16.5, -5.5, 20.4))) @ u, 0); a[q] -= (.28 * t[q])[:, None] * u; return a


# ---------- Hearthguard
R = lambda a, b: range(a, b + 1)
HGJ = MIR(dict(thighL=(4.2, .2, 14.4), calfL=(6.2, 0, 9.35), footL=(7.7, 2., 3.4), heelL=(7.7, 4.6, 0), toeL=(7.7, -4.8, 0)))
HGJ.update(pelvis=(0, .3, 14.4), spine=(0, .3, 16), chest=(0, .4, 19.5), neck=(0, .2, 24), head=(0, -.6, 26), soleL=((7.7, 0, 0), (7.7, -4, 0)), soleR=((-7.7, 0, 0), (-7.7, -4, 0)),
           uarmL=(6.7, .5, 23.), farmL=(9.6, .1, 19.6), handL=(14, -5.5, 19.6), tipL=(16.5, -8.5, 18.5), uarmR=(-6.7, .5, 23.), farmR=(-9.7, .2, 19.6), handR=(-12.1, -6.8, 19.2), tipR=(-13, -11, 19.4))


def leg_hose(p): t = ss(p[:, 2], 7.6, 3.6); return [("calf", 1 - t), ("foot", t)]
def hose(a, b): return lambda p: (lambda t: [("farm", 1 - t), ("chest", t)])(np.maximum(ss(p[:, 1], a, b), ss(p[:, 2], 14, 17) * (p[:, 1] > 4)))
def sleeve(J, s): return lambda p: (lambda w: [("uarm", w[:, 0]), ("farm", w[:, 1])])(chain(p, [J["uarm" + s], J["farm" + s]], 1.6))


HG_BODY = shell_weights(dict(foot=[14, 15, 35, 36, 51, 52, 23, 24, 31, 32, 41, 42, 63, 64, 67, 68, 79, 80], calf=[8, 9, 39, 40, 29, 30, 46, 47, 65, 66, 75, 76], thigh=[3, 4, 18, 19, 77, 78], pelvis=[6, 83, 84, 85, 86, 111, 112],
                             chest=[0, 5, 7, 10, 11, 12, 13, 16, 17, 22, 25, 26, 27, 28, 33, 34, *R(43, 45), 37, 38, *R(48, 50), *R(53, 62), *R(69, 74), 81, 82, *R(99, 110), *R(113, 115)]), soft=(1, 2), chains={20: leg_hose, 21: leg_hose})
HG_ARMR = shell_weights(dict(uarm=[1, 8, 11, 52], farm=[2, 4, 5, 6, 7, 9, 10, 12, 13, 14, 18]), chains={0: hose(-3, 5), 3: sleeve(HGJ, "R")})
HG_ARML = shell_weights(dict(uarm=[0, 6, 7, 21], farm=[3, 4, 5, 8, 9, 10, 11, 12, 13, 14, 15, 17, 30]), chains={2: hose(0, 6.5), 1: sleeve(HGJ, "L")})


def closed_helmet(p):
    x, y, z = p.T; rim = -.5 * y + .866 * z; f = y < -2.6
    return Zo(p, "plate").on(rim < 23.8, "bone").on(f & (np.abs(x) < 2.05) & (z > 26.78) & (z < 27.86), "glow").on((near(p, (-1.25, -3.3, 28.2)) < .42), "glow").on(f & (z < 26.1) & (np.min([np.abs(x + .6), np.abs(x - .04), np.abs(x - .6)], 0) < .17) & (z > 24.8), "black")


def hg_zones(n, p, r, W, I):
    x, y, z = p.T
    if n == "body":
        q = by_shell(p, r, "steel", {"suit": [0, 1, 2, 5, 18, 19, 7, 10], "black": [14, 15, 20, 21, 59, 60, 61, 62, *R(43, 45), *R(48, 50)], "bone": [27, 16, 17, 12, 13, 39, 40, 85, 75, 76],
                                     "plate": [3, 4, 6, 8, 9, 11, *R(23, 26), *R(28, 32), 33, 34, 35, 36, 37, 38, 46, 47, *R(51, 58), 83, 84]})
        rib = np.min([np.abs(np.abs(x) - .56), np.abs(z - 21.2), np.abs(z - 22.33)], 0) < .16
        return q.on((r == 22) & (y < -5.75) & (np.hypot(x, z - 21.8) < 1.42) & ~rib, "glow").out()
    if n[:3] == "pad": return by_shell(p, r, "steel", {"suit": [3], "plate": [0, 1, 2]}).out()
    if n == "armR": return by_shell(p, r, "black", {"suit": [3, 8], "plate": [1, 13, 4, 14, 2], "steel": [18, 15, 22, 36, 19, 20, *R(54, 59), 66, 68, *R(79, 84)], "bone": [52, 31, 32], "glow": [9]}).out()
    if n == "crest": return Zo(p, "bone").on((y > 10.8) & (z < 33.4 - .5 * (y - 10.8)) & (z < 31.6), "suit").on((z < 34.6) & (y < 11) & (z + 1.1 * y < 42.6), "black").on((z > 34.8) & (y < 4.2), "steel").on(near(p, (0, 10.6, 33.3)) < 2.2, "steel").out()
    if n == "launcher": return Zo(p, "plate").on(z + .3 * y > 35.4, "black").on((z < 28.6) & (y < 13), "black").on(y < 8.6, "steel").on(y > 15.2, "bone").out()
    if n == "sword": return by_shell(p, r, "steel", {"suit": [1, 5], "plate": [0, 8, 3, 6], "black": [2, 4, 9, 11, 14, 35], "bone": [27, 15, 33], "glow": [13, 17, 18, 19, 20]}).out()
    if n == "armL": return by_shell(p, r, "steel", {"suit": [1, 6], "plate": [0, 8, 3, 5, 30], "black": [2, 9, 11, 14, 4], "bone": [21, 13, 26], "glow": [17]}).out()
    return closed_helmet(p).out()


for k, f in (("body", HG_BODY), ("armR", HG_ARMR), ("armL", HG_ARML)): HEARTHGUARD[k]["weights"] = f
TERM = ["idle_01", "idle_02", "idle_04", "run_1", "run_2", "melee_006", "melee_007", "melee_008", "fire_stormbolter", "die_02", "die_1"]
TERM_MAP = {"idle": ["idle_01", "idle_02", "idle_04"], "move": ["run_2"], "melee": ["melee_006", "melee_007", "melee_008"], "fire": ["fire_stormbolter"], "die": ["die_02", "die_1"], "height": None}
# the rig shoots with its left arm and strikes with its right, the kit the other way round: mirrored
TERMINATOR = dict(rig="terminator", mirror=True, sc=.085, hipx=.13, bones={"chest": "bip01 spine1", "spine1": "-"}, padbone={"L": "bone_shoulderpad_l", "R": "bone_shoulderpad_r"}, padrot=.3, cap=2500000, small=1.3, tear=.05,
                  legr=(3.6, 3.8, 3.8), footr=5, hipb=2., kneeb=2., swing=0, waist=(15.6, 17.4), clips=TERM, clipmake=floor, map=TERM_MAP)
KITS = {"hearthguard": dict(TERMINATOR, budget=26000, size=.95, parts=HEARTHGUARD, J=HGJ, zones=hg_zones)}
CREST = dict(file=HG + "Crest.stl", role="chest", off=HGO, tris=.8)
# what stands up behind the shoulders lets nobody lie on his back: these two fall forward only
FORWARD = dict(clips=TERM[:-1], map=dict(TERM_MAP, die=["die_02"]))
SWORD = dict(file=HG + "Left_Arm_-_Plasma_Sword_Gauntlet_2.stl", role="armL", off=(-26.858, 7.366, 35.176), fix=short_blade, weights=shell_weights(dict(uarm=[0, 5, 7, 27], farm=[3, 4, 6, 8, 9, 10, 11, 12, 13, 14, 15, 16, 34, 35]), chains={2: hose(0, 6.5), 1: sleeve(HGJ, "L")}))
KITS["hearthguard_hesyr"] = dict(KITS["hearthguard"], **FORWARD, budget=29000, parts=dict({k: v for k, v in HEARTHGUARD.items() if k != "armL"}, crest=CREST, sword=SWORD))
KITS["hearthguard_heavy"] = dict(KITS["hearthguard"], **FORWARD, budget=29000, parts=dict(HEARTHGUARD, launcher=dict(file=HG + "Grenade_Launcher.stl", role="chest", off=HGO, tris=.6)))
MOVE = {"hearthguard": {"moveSpeed": 3.3}, "hearthguard_hesyr": {"moveSpeed": 3.3}, "hearthguard_heavy": {"moveSpeed": 3.3}}

# ---------- Einhyr Champion: his trunk is the Hearthguard's to a fiftieth of a millimetre, only sculpted turned and with one foot on a rock. So he
# stands on the Hearthguard's straight body and brings his own tanks, crest, pauldron and arms along: turns and shifts from matching pieces of both kits
TRUNK = LAY + [("X", -15.797), ("Y", 6.701), ("Z", 16.208)]; SHAFT, FACE, BARREL = (.211, -.755, .62), (.197, -.589, -.784), np.array((.576, -.775, -.26))
CHJ = dict(HGJ, farmL=(10.4, 1.2, 20.4), handL=tuple(np.array((10.4, 1.2, 20.4)) + 7.5 * BARREL), tipL=tuple(np.array((10.4, 1.2, 20.4)) + 11.5 * BARREL), farmR=(-9.8, .4, 20.), handR=(-12.4, -5.6, 19.7), tipR=(-13.2, -9.4, 19.4))


def far_back(p, r):
    """of the Champion's body only what stands out behind: tanks, their hoses and screws"""
    return np.isin(r, [k for k in range(int(r.max()) + 1) if p[r == k][:, 1].max() > 10 and p[r == k][:, 2].min() > 16])


CH_ARMR = shell_weights(dict(uarm=[0, 6, 7, 41], farm=[2, 9, 13, 19], hand=[3, 4, 5, 8, 10, 11, 12, 14, 15, 16, 17, 18, *R(20, 40), *R(42, 62)]), chains={1: sleeve(CHJ, "R")})
CH_ARML = shell_weights(dict(uarm=[1, 4, 5, 16], farm=[2, 3, *R(6, 15), *R(17, 47)]), chains={0: sleeve(CHJ, "L")})
PADR = dict(file=EC + "Big_Pauldron_-_Right.stl", turns=LAY + [("X", -.664), ("Y", 12.514), ("Z", 20.596)], off=(-33.015, 15.07, -.577), role="padR", tris=1.1)


def mirrored(p, turns, off):
    """a part seated on his right -> the same on his left (kits.place mirrors before it shifts)"""
    return dict(p, turns=turns, mir=True, off=(-off[0], off[1], off[2]), role=p["role"][:-1] + "L")


CHAMPION = dict({k: HEARTHGUARD[k] for k in ("body", "head")}, padR=PADR, padL=mirrored(PADR, PADR["turns"], PADR["off"]),
    tanks=dict(file=EC + "Body_-_Headless.stl", role="chest", turns=TRUNK, off=(-4.087, 13.84, 11.331), cut=far_back, tris=.8), crest=dict(file=EC + "Crest_-_Ram.stl", role="chest", turns=TRUNK, off=(-3.55, 17.55, 25.9), tris=.9),
    armR=dict(file=EC + "Right_Arm_-_Titanic_Hammer.stl", role="armR", turns=LAY + [("X", 1.654), ("Y", 4.571), ("Z", 23.739)], off=(-16.099, 6.606, 21.103), weights=CH_ARMR, tris=1.2, lowcut=lambda p: ~((p[:, 2] < 15.6) & (p[:, 1] > -2.7))),     # without the wrist strap, a stiff loop in the air
    armL=dict(file=EC + "Left_Arm_-_Gridur_Style_Multi_Handcannon.stl", role="armL", turns=LAY + [("X", -10.92), ("Y", -1.287), ("Z", 9.443)], off=(13.242, 4.555, 17.483), weights=CH_ARML, tris=1.1))


def ch_zones(n, p, r, W, I):
    x, y, z = p.T
    if n == "body": k, q = hg_zones(n, p, r, W, I); q = q.copy(); q[np.isin(r, (29, 30, 83, 84, 41, 42))] = k.index("bone"); return k, q
    if n[:3] == "pad": return by_shell(p, r, "bone", {"suit": [1], "plate": [0, 2, 3], "black": [4, 5, 6, 7, 8]}).out()
    if n == "tanks": return Zo(p, "plate").on((y > 14.6) & (z > 22), "bone").on((y > 16.2) & (z > 22), "steel").on((z < 23.4), "black").on((y < 10.2), "black").out()
    if n == "crest": return by_shell(p, r, "steel", {"plate": [0], "suit": [3], "bone": [5, 1, 10, 11, 21, 22, 23], "black": [6, 14, 7, 8]}).out()
    if n == "armR": return by_shell(p, r, "black", {"plate": [0, 9, 2, 3, 4, 5, 18], "suit": [1, 6], "bone": [41, 19, 10, 11, 29, 12], "glow": [22], "steel": [13, 14, 15, 16, 17, 20, 23, 24, 31, 37, 40, 44, 47, 64, 81], "leather": [8, 42, 45, *R(48, 61)]}).out()
    if n == "armL": return by_shell(p, r, "steel", {"plate": [1, 21, 3, 13, 14, 17, 18, 22, 23, 12, 2], "suit": [0, 4], "bone": [16, 15, 11], "black": [6, 7, *R(98, 107)], "glow": [50, 51, 54, 56, 60, 52, 55, 57, 64, 65, 66, 101]}).out()
    return closed_helmet(p).out()


KITS["einhyr_champion"] = dict(dict(TERMINATOR, **FORWARD), mirror=False, budget=30000, size=1.05, parts=CHAMPION, J=CHJ, zones=ch_zones,
    hold={"R": dict(tip=SHAFT, edge=FACE, rtip=(0, -.97, -.25), redge=(0, .25, -.97), bone="gk_hallebarde", line=((0, 0, 0), (0, 0, 1)), grip=(0, 0, 0), keep=lambda p: p[:, 0] > 999)})
MOVE["einhyr_champion"] = {"moveSpeed": 3.65}

# ---------- Thunderkyn: the man and his exo-frame are one piece with both arms down to the wrist rings; the gun brings the two fists, whose cuffs fit
# those rings (19.6 mm apart on both), the pad has two rings for the two posts on his left arm. Seats from the planes and middles of these.
# He holds the gun across his body with both hands and stands on stilts: everything above the belt is stiff, as sculpted, so no hand ever leaves the gun;
# to shoot he turns his left side to the enemy.
TKJ = MIR(dict(thighL=(5.3, -3, 20.3), calfL=(7.4, -3.7, 15.2), footL=(9.3, -3.8, 3.3), heelL=(9.3, 2.3, 0), toeL=(9.5, -10.8, 0)))
TKJ.update(pelvis=(0, -2.6, 20.3), spine=(0, -2.6, 22.5), spine1=(0, -2.4, 24), chest=(0, -2.2, 26), neck=(0, -4.2, 32), head=(0, -4.8, 33.5), soleL=((9.3, 0, 0), (9.3, -9, 0)), soleR=((-9.3, 0, 0), (-9.3, -9, 0)),
           uarmL=(6.6, -1, 30.8), farmL=(10., -3.5, 26.8), handL=(10.6, -12.2, 25), tipL=(10.6, -16, 24), uarmR=(-6.4, -1, 30.6), farmR=(-9.6, -3.4, 26.4), handR=(-9, -11.5, 24.2), tipR=(-9, -15, 23))
TKG = (5.06, -11.02, 17.36)                            # shift of the gun
MUZZLE = np.array((.992, -.039, -.117))                    # where it points, seated


def tk_knees(JR, J):
    out = {}
    for s in "LR":
        h, f = JR["thigh" + s], JR["foot" + s]; a, b = (np.linalg.norm(np.subtract(J[x + s], J[y + s])) for x, y in (("calf", "thigh"), ("foot", "calf"))); out["calf" + s] = h + (f - h) * a / (a + b) + np.array((0, -.035, 0))
    return out


def tk_body(W, p, r, I, side, put):
    x, y, z = p.T; a = np.abs(x); W[:] = 0; up = np.maximum(ss(z, 22.8, 25), ((y < -6.6) & (z > 21.6) & (a > 6)) * 1.); W[:, I("chest")] = up
    leg = (1 - up) * ss(z, 21.6, 17.4) * np.maximum(ss(a, .6, 2.4), ss(z, 13, 11)); leg = np.maximum(leg, (1 - up) * ((a > 7) & (z < 22.8)) * ss(a, 7, 7.6)); W[:, I("pelvis")] = 1 - up - leg
    for s in "LR":
        q = (x > 0) == (s == "L"); foot = ss(z, 4.7, 3.7); t = ss((p - np.array(TKJ["calf" + s])) @ unit(np.subtract(TKJ["foot" + s], TKJ["calf" + s]) / 11.9 + np.subtract(TKJ["calf" + s], TKJ["thigh" + s]) / 5.6), -1.1, 1.1)
        for k, w in (("foot", foot), ("calf", (1 - foot) * t), ("thigh", (1 - foot) * (1 - t))): W[q, I(side(k + s))] = (leg * w)[q]


def tk_zones(n, p, r, W, I):
    x, y, z = p.T; a = np.abs(x)
    if n == "head": return Zo(p, "hair").on((y < -5.4) & (z > 33.2), "skin").on((z > 35.2) | ((y > -5.2) & (z > 33.4)), "leather").on((y < -7.6) & (z > 33.5) & (z < 36), "steel").on((a > 2.6) & (z > 33.6) & (z < 36), "steel").on((y < -9.2) & (np.min([near(p, c) for c in ((-1.7, -9.6, 33.9), (1.1, -9.6, 33.9), (.6, -9.6, 35.6))], 0) < .7), "glow").out()
    if n == "pad": return Zo(p, "plate").on(np.isin(r, (1, 14, 4)), "bone").on(np.isin(r, (2, 3)), "black").on(np.isin(r, R(5, 13)), "steel").out()
    if n == "gun":
        g = p - np.array(TKG); x, y, z = g.T; h = (z > 4.6) & (((x > 2.8) & (x < 7.6) & (y > -5.4)) | (x < -11.4) & (y > -6)); q = Zo(p, "black").on((x < -2) & (z > -4) & (y < -2), "plate").on((x > -3.6) & (x < 10.2) & (np.hypot(y + 5.4, z - .8) < 3.1), "steel").on((x > 2.2) & (x < 8.6) & (y < -7.6) & (np.abs(z - 1.6) < 1.7), "glow").on(x > 10.6, "plate").on((x > 13.8), "steel")
        return q.on((y < -7) & (z < -2.4) & (x < 1.6), "bone").on((np.hypot(x + 11.2, z + .2) < 1.7) & (y < -5.4), "steel").on(h, "leather").on(h & (y > -2.9), "suit").on((z > 4.6) & (x > -13.4) & (x < -7) & (y < -3), "black").out()
    q = Zo(p, "plate").on((z > 23.4) & (z < 31.6) & (a < 6) & (y < 1.6), "suit").on((z > 8.6) & (z < 21.6) & (a < 8.7) & (y > -9.4) & (y < 1.4), "suit").on((a > 5.6) & (z > 25.8) & (z < 34) & (y > -7.4) & (y < 2.2), "suit")
    q.on((a < 6.4) & (z > 20.9) & (z < 23.9) & (y < 2), "leather").on((a < 2.1) & (z > 20.9) & (z < 23.9) & (y < -7.6), "bone").on((y > 1.2) & (z < 24.6) & (z > 11.5) & (a < 7), "black").on((a < 1.7) & (z > 27.6) & (z < 31) & (y < -7), "steel")
    q.on((np.hypot(a - (6.4 - .32 * np.clip(31 - z, 0, 9)), 0) < 1.15) & (y < -7.2 + .55 * np.clip(z - 31, 0, 6)) & (z > 25), "bone").on((z > 25.4) & (z < 27.8) & (a < 5) & (y < -8.8), "bone").on((a > 4.6) & (a < 7) & (z > 32.5) & (y < 2.4), "bone")          # the cage
    q.on((both(p, (7., -7.4, 15.8)) < 2.7) & (y < -5.6), "plate").on((x > 5) & (y < -5.8) & (z > 9.6) & (z < 17.6), "plate").on((a > 8.7) & (z > 9) & (z < 24) & (y < 0), "steel").on((a > 8.7) & (z > 9) & (np.min([np.hypot(y + 2.5, z - 20.5), np.hypot(y + 3.4, z - 15.7)], 0) < 1.9), "plate")
    q.on((z < 10.6) & (z > 8.4) & (y < -3.4) & (a < 9.6), "leather").on((z < 8.6) & (z > 3.2), "steel").on((z < 8.7) & (z > 5.9) & (y < -5.2), "plate").on((z < 8.7) & (z > 5.6) & (y > -1.4), "black").on(z < 1.1, "black")
    q.on((y < -5) & (a > 6.2) & (z > 21.8) & (z < 29.5), "plate").on((y < -11.) & (a > 6.2) & (z > 21.8) & (z < 29.5), "bone").on((a > 7.6) & (y > -5.2) & (y < 0) & (z > 29) & (a + .62 * z > 28.9), "steel")
    return q.on((y > 6) & (z < 29) & (z > 23.5), "steel").on((y > 9.2) & (z > 24) & (z < 27.4) & (a < 1.6), "glow").on((np.hypot(y - 3.6, z - 35.6) < 1.7) & (a > 5), "steel").out()


def side_on(c):
    """the shooting clip: the whole man turned until the gun he carries across his body points ahead (half in the hips and feet, half in the waist)"""
    import bpy, math
    from mathutils import Matrix, Quaternion, Vector
    arm, sc, B = c["arm"], c["sc"], c["B"]; aw = arm.matrix_world; n = "idle_firing_psycannon"; c["use"](c["acts"][n]); f0, f1 = [int(round(x)) for x in c["acts"][n].frame_range]; root, ch, hd = (arm.pose.bones[b] for b in ("bip01", B["chest"], B["head"])); rest = {b.name: (aw @ arm.data.bones[b.name].matrix_local).to_3x3() for b in (root, ch, hd)}; Z = Vector((0, 0, 1)); told = []
    def spin(pb, q): m = aw @ pb.matrix; o = (q.to_matrix() @ m.to_3x3()).to_4x4(); o.translation = m.translation; pb.rotation_mode = "QUATERNION"; pb.matrix = aw.inverted() @ o; bpy.context.view_layer.update()
    P = []
    for f in range(f0, f1 + 1): sc.frame_set(f); P.append({b.name: b.matrix.copy() for b in (root, ch, hd)})
    for i, f in enumerate(range(f0, f1 + 1)):
        sc.frame_set(f); kick = 2.2 * max(0, 1 - (i % 8) / 4) if i < f1 - f0 else 2.2 * max(0, 1 - 0)
        g = (aw @ ch.matrix).to_3x3() @ rest[ch.name].inverted() @ Vector(MUZZLE); yaw = math.atan2(g.x, -g.y); told.append(math.degrees(yaw)); spin(root, Quaternion(Z, -yaw * .6))                                    # -Y is ahead
        for _ in range(3): g = (aw @ ch.matrix).to_3x3() @ rest[ch.name].inverted() @ Vector(MUZZLE); spin(ch, g.normalized().rotation_difference(Vector((0, -1, .02 + math.tan(math.radians(kick))))))
        h = (aw @ hd.matrix).to_3x3() @ rest[hd.name].inverted(); t = Quaternion().slerp(h.to_quaternion().inverted(), .85); spin(hd, t)
        for b in (root, ch, hd): b.keyframe_insert("rotation_quaternion", frame=f)
        root.keyframe_insert("location", frame=f)
    c["log"]("gun pointed away from the enemy by (degrees), now ahead", [round(x) for x in told[::8]])


def gun_blows(c):
    """the rig strikes with a free arm, these arms are stiff: the blow is a swing of the whole trunk, once with the barrel, once with the butt"""
    import bpy, math
    from mathutils import Quaternion, Vector
    arm, sc, B, acts = c["arm"], c["sc"], c["B"], c["acts"]; aw = arm.matrix_world; src = acts["melee_attack_2"]; f0, f1 = [int(round(x)) for x in src.frame_range]; ch, hd, sp = (arm.pose.bones[B[k]] for k in ("chest", "head", "spine"))
    for n, K in (("melee_barrel", ((0, 0, 0), (.24, 34, -4), (.4, -52, 16), (.54, -58, 18), (1, 0, 0))), ("melee_butt", ((0, 0, 0), (.24, -36, -5), (.4, 48, 14), (.54, 55, 16), (1, 0, 0)))):
        a = src.copy(); a.name = n; acts[n] = a; c["use"](a); k = np.array(K, float); P = []
        for f in range(f0, f1 + 1):
            t = (f - f0) / (f1 - f0); i = min(int(np.searchsorted(k[:, 0], t, "right")) - 1, len(k) - 2); u = float(ss(t, k[i, 0], k[i + 1, 0])); y, p = k[i, 1:] * (1 - u) + k[i + 1, 1:] * u; sc.frame_set(f)
            for pb, w in ((sp, .4), (ch, .6), (hd, -.7)):
                q = Quaternion((0, 0, 1), math.radians(y * w)) @ Quaternion((1, 0, 0), math.radians(p * w)); m = aw @ pb.matrix; o = (q.to_matrix() @ m.to_3x3()).to_4x4(); o.translation = m.translation; pb.rotation_mode = "QUATERNION"; pb.matrix = aw.inverted() @ o; bpy.context.view_layer.update()
            P.append((f, [(b, b.rotation_quaternion.copy()) for b in (sp, ch, hd)]))
        for f, l in P:
            for b, q in l: b.rotation_quaternion = q; b.keyframe_insert("rotation_quaternion", frame=f)


THUNDERKYN = {"body": dict(file=TK + "Body_1.stl", role="body", off=(0, 12, 19), weights=tk_body), "head": dict(file=TK + "Head_1_-_Goggles_Down.stl", role="head", off=(-.22, -2.54, 34.05), tris=1.2),
              "gun": dict(file=TK + "Weapon_1.stl", role="chest", off=TKG, tris=1.), "pad": dict(file=TK + "Shoulder_Pad.stl", role="chest", off=(-19.98, 14.48, -2.32), tris=.6)}
PC = ["idle_1_psycannon", "idle_2_psycannon", "run_1_psycannon", "melee_barrel", "melee_butt", "idle_firing_psycannon", "die_1", "die_2"]
KITS["thunderkyn"] = dict(rig="purgation", sc=.054, hipx=.13, joints=tk_knees, budget=27000, size=1.22, cap=900000, parts=THUNDERKYN, J=TKJ, zones=tk_zones, waist=(22.8, 25), swing=0, legr=(4, 4, 4), small=.5, tear=.06, clips=PC,
    clipmake=lambda c: (side_on(c), gun_blows(c), floor(c, {})), map=dict(idle=PC[:2], move=[PC[2]], melee=PC[3:5], fire=[PC[5]], die=PC[6:], height=None))
MOVE["thunderkyn"] = {"moveSpeed": 4.}

# ---------- the walkers of walkers/ (own skeleton and clips); both are one body with other arms
_walker = dict(idle=["idle_1", "idle_2", "idle_3"], move=["walk_1"], melee=["melee_1", "melee_2", "melee_3", "melee_4"], fire=["fire_1"], die=["die_1", "die_2"], aim=[{"yaw": "dn_chest"}], lift=None, _note=None)       # the game turns only the hull to a target; the legs stay
OTHER = {"steeljack": dict(size=1, map=_walker), "steeljack_gauntlet": dict(size=1, map=_walker)}
for _k in OTHER: MOVE[_k] = {"move": ["walk_1"], "moveSpeed": 1.6, "run": ["walk_2"], "runSpeed": 3.}
