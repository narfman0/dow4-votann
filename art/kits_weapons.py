"""What an upgrade puts into the hands of a figure that is in the pack already: the same body with another arm or gun from the same kits.

Seats are computed: shoulder discs and sockets (Hearthkyn), pieces that are the same in both files (axe and hammer arm of the Champion, gun and shield
arm), the cuffs of the fists (Thunderkyn), the haft (maul). Nothing is placed by eye.
"""
import math
import numpy as np
import kits
from kits import LAY, MIR, ZONES, Zo, chain, near, ss, unit  # noqa: F401
import kits_armour as ka, kits_hearthkyn as hk, kits_heroes as kh  # noqa: E401
from kits_armour import R, by_shell, shell_weights, sleeve

KITS, MOVE, OTHER = {}, {}, {}
TURNS = lambda x, y, z: LAY + [("X", x), ("Y", y), ("Z", z)]


def way(p, pts):
    """distance from a line through pts and how far along it (0..1)"""
    q = np.array(pts, float); l = np.linalg.norm(q[1:] - q[:-1], axis=1); s = np.r_[0, np.cumsum(l)]; d = np.full(len(p), 1e9); t = np.zeros(len(p))
    for i, (a, b) in enumerate(zip(q, q[1:])):
        u = b - a; k = np.clip((p - a) @ u / (u @ u), 0, 1); e = np.linalg.norm(p - a - k[:, None] * u, axis=1); m = e < d; d[m] = e[m]; t[m] = (s[i] + k[m] * l[i]) / s[-1]
    return d, t


# ---------- Einhyr Champion with axe and gun gauntlet: the axe arm shares its sleeve, plates and cuff with the hammer arm (25 equal pieces)
AXE_ARM = dict(file=ka.EC + "Right_Arm_-_Void_Axe.stl", role="armR", turns=TURNS(1.654, 4.571, 23.739), off=(-14.933, 6.654, 21.189), tris=1.2, lowcut=ka.CHAMPION["armR"]["lowcut"],
               weights=shell_weights(dict(uarm=[3, 23, 24, 75], farm=[7, 26, 28, 30], hand=[0, 1, 2, 5, 6, 8, 22, 25, 27, 29, *R(31, 60), 66, 67]), chains={4: sleeve(ka.CHJ, "R")}))


def axe_zones(n, p, r, W, I):
    if n != "armR": return ka.ch_zones(n, p, r, W, I)
    return by_shell(p, r, "steel", {"plate": [3, 7, 22, 26, 29, 1], "suit": [4, 23], "bone": [27, 30, 66, 75, 25, 34], "glow": [6], "black": [5, 37, 32, 33, 35], "leather": [2, 60, 67, *R(43, 44), *R(46, 48), *R(50, 56), 58, 59]}).out()


KITS["einhyr_champion_axe"] = dict(ka.KITS["einhyr_champion"], parts=dict(ka.CHAMPION, armR=AXE_ARM), zones=axe_zones)
MOVE["einhyr_champion_axe"] = MOVE["einhyr_champion_hammer"] = {"moveSpeed": 3.65}

# ---------- Einhyr Champion with hammer and shield: the shield arm is one closed piece, so everything on it is told apart by place
SHJ = dict(ka.CHJ, uarmL=(6.65, .57, 23.05), farmL=(11.6, .3, 19.6), handL=(15.4, -4.4, 19.4), tipL=(16.6, -6.8, 18))
SHC, SHN, SHW = np.array((16.8, -6.3, 8.)), unit((.69, -.72, 0)), unit((.72, .69, 0))        # middle, front and width of the shield


FOOT = 20.8                                             # from the wrist down to the lower edge of the shield
def is_shield(p): x, y, z = p.T; return (z < 18.1) & ((x > 14) | (y < -3.2))
def sh_hand(p): return is_shield(p) | ((p[:, 2] < 20.3) & ((p - SHJ["farmL"]) @ unit((.68, -.73, 0)) > 5.7))


def sh_weights(W, p, r, I, side, put):
    w = chain(p, [SHJ["uarmL"], SHJ["farmL"]], 1.5); W[:] = 0; W[:, I(side("uarmL"))] = w[:, 0]; W[:, I(side("farmL"))] = w[:, 1]; put(sh_hand(p), side("handL"))


SHIELD_ARM = dict(file=ka.EC + "Left_Arm_-_Shield_Down.stl", role="armL", turns=TURNS(-11.502, -1.384, 8.912), off=(-7.364, 7.11, 1.604), tris=1.3, weights=sh_weights, hard=True, nocut=True)


def sh_zones(n, p, r, W, I):
    if n != "armL": return ka.ch_zones(n, p, r, W, I)
    x, y, z = p.T; s = is_shield(p); q = p - SHC; a, b = q @ SHN, np.abs(q @ SHW); f = (p - SHJ["farmL"]) @ unit((.68, -.73, 0)); Z = Zo(p, "plate")
    Z.on(~s & (f < .9) & ~((z > 21.6) & (x < 12.6)) & ~(near(p, SHJ["uarmL"]) < 1.9), "suit").on(~s & (f > 1.6) & (f < 2.9) & (z < 22), "steel").on(sh_hand(p) & ~s, "black").on(near(p, SHJ["uarmL"]) < 1.8, "steel")
    Z.on(s & (a < -.2), "steel").on(s & (a < -.2) & (z < 14.6) & (z > 4), "black").on(s & (a > .1) & (b < 2.95) & (z > 1.9) & (z < 17), "bone").on(s & (a > .1) & (b < 2.2) & (z > 2.9) & (z < 16), "suit").on(s & (a > .1) & (b < 2.6) & (z < 1.7), "bone")
    return Z.out()


def shield_arm(ctx, where, keep=.75):
    """The shield stands beside him as the maker sculpted it, whatever the borrowed clip does with that arm: the wrist gets a place before the chest (kit
    units away from the sculpted one, per clip), elbow and shoulder follow (two bones), the shield turns with the chest but leans only a little with it."""
    import bpy
    from mathutils import Matrix, Vector, Quaternion
    arm, sc, A, B, SC = ctx["arm"], ctx["sc"], ctx["A"], ctx["B"], ctx["SC"]; aw = np.array(arm.matrix_world); ai = np.linalg.inv(aw); J = {k: np.array(v, float) for k, v in SHJ.items() if k in ("uarmL", "farmL", "handL")}
    def M4(k): m = np.eye(4); m[:3, :3], m[:3, 3] = A[k]; return m
    turned = lambda a, b: np.array(Vector(a).rotation_difference(Vector(b)).to_matrix()); orth = lambda m: np.array(Matrix(m[:3, :3].tolist()).to_quaternion().to_matrix()); ch = arm.pose.bones[B["chest"]]; cr = np.linalg.inv(aw @ np.array(ch.bone.matrix_local)); told = {}
    L1, L2 = np.linalg.norm(J["farmL"] - J["uarmL"]) * SC, np.linalg.norm(J["handL"] - J["farmL"]) * SC; at = lambda m, p: m[:3, :3] @ p + m[:3, 3]
    for n in ctx["want"]:
        d = next(v for k, v in where if n.startswith(k)); a = ctx["acts"][n]; ctx["use"](a); f0, f1 = [int(round(x)) for x in a.frame_range]; P = []; far = 0
        for f in range(f0, f1 + 1): sc.frame_set(f); P.append((aw @ np.array(ch.matrix) @ cr @ M4("chest"), aw @ np.array(arm.pose.bones[B["uarmL"]].matrix)))
        for f, (C, U) in zip(range(f0, f1 + 1), P):
            RC = orth(C); fw = RC @ np.array((0, -1., 0)); yaw = np.array(Quaternion((0, 0, 1), math.atan2(fw[0], -fw[1])).to_matrix()); k = keep if not n.startswith("die") else 0
            if not n.startswith("die"): T0 = at(C, J["handL"] + np.array(d, float)); C[2, 3] += max(0., FOOT * SC + .03 - T0[2])          # its lower edge never sinks into the ground
            RS = np.array(Matrix(RC.tolist()).to_quaternion().slerp(Matrix(yaw.tolist()).to_quaternion(), k).to_matrix()); S = U[:3, 3]; T = at(C, J["handL"] + np.array(d, float)); v = T - S; l = np.linalg.norm(v); r = min(l, (L1 + L2) * .995); far = max(far, l - r); v = v / l; T = S + v * r
            x = (L1 * L1 - L2 * L2 + r * r) / (2 * r); h = math.sqrt(max(L1 * L1 - x * x, 0)); pole = RC @ np.array((.55, .45, -.7)); pole = unit(pole - v * (pole @ v)); E = S + v * x + pole * h
            for kk, R0, p0, w0 in (("uarmL", turned(RC @ unit(J["farmL"] - J["uarmL"]), unit(E - S)) @ RC, J["uarmL"], S), ("farmL", turned(RC @ unit(J["handL"] - J["farmL"]), unit(T - E)) @ RC, J["farmL"], E), ("handL", RS, J["handL"], T)):
                X = np.eye(4); X[:3, :3] = R0 * SC; X[:3, 3] = w0 - X[:3, :3] @ p0; b = arm.pose.bones[B[kk]]; m = X @ np.linalg.inv(M4(kk)) @ aw @ np.array(b.bone.matrix_local); m[:3, :3] = orth(m)
                sc.frame_set(f) if kk == "uarmL" else None; b.rotation_mode = "QUATERNION"; b.matrix = Matrix((ai @ m).tolist()); bpy.context.view_layer.update(); b.keyframe_insert("rotation_quaternion", frame=f); b.keyframe_insert("location", frame=f)
        told[n] = round(far, 2)
    ctx["log"]("shield arm, out of reach by at most", told)


GUARD = (("idle", (0, -.5, 2.2)), ("run", (-.5, -1, 3.6)), ("melee", (-2.2, -2.2, 3.4)), ("fire", (-2.2, -2.2, 3.4)), ("die", (0, -.5, 2.2)))
KITS["einhyr_champion_hammer"] = dict(ka.KITS["einhyr_champion"], parts=dict(ka.CHAMPION, armL=SHIELD_ARM), J=SHJ, zones=sh_zones, budget=31000, clipmake=lambda c: (shield_arm(c, GUARD), ka.floor(c)))

# ---------- Theyn, on foot and with jump pack: concussion gauntlet, stiff from the elbow on; its hose runs to the pack
FIST = np.array((8.87, 8.08, 19.37)); FA = unit((0, -.89, -.45)); FCUFF = np.array((0, -.35, 19.6))
HOSE = [(11.4, -.9, 16), (12.1, 1.2, 14), (12.3, 3, 13.9), (12.1, 5, 15.2), (11.2, 6.3, 17.3), (10, 6.8, 19.5), (8.3, 6.8, 22.5), (6.8, 6.8, 24.4), (4.8, 6.8, 24.6)]


def fist_parts(p):
    d, t = way(p, HOSE); hose = (d < 1.0) & (p[:, 1] > -.5) & (t > .06) | (near(p, (5.4, 6.8, 24.6)) < 1.9); return hose, t, (p - FCUFF) @ FA


def fist_weights(W, p, r, I, side, put):
    hose, t, s = fist_parts(p); g = np.where(hose, 0, ss(s, -.55, .15)); W[:] = 0; W[:, I(side("farmL"))] = g; W[:, I(side("uarmL"))] = 1 - g
    k = ss(t[hose], .08, .92); W[hose] = 0; W[hose, I(side("farmL"))] = 1 - k; W[hose, I("chest")] = k


def fist_zones(n, p, r, W, I):
    x, y, z = p.T; hose, t, s = fist_parts(p); port = np.min([np.hypot(x - a, z - b) for a, b in ((9.1, 17.7), (10.0, 16.3), (10.8, 15.0))], 0)
    return Zo(p, "plate").on(s < -.2, "suit").on((s < -.2) & (z > 20.8) & (y < 4.2), "plate").on((s > 0) & (s < 2.2) & (z < 20.6), "steel").on(s > 6.6, "steel").on((s > 7) & (port < .62) & (y < -6.4), "glow").on((s > 7.4) & (port > 1.15) & (x < 9.6), "black").on(hose, "black").on(near(p, (5.4, 6.8, 24.6)) < 1.9, "steel").out()


STEAM = dict(file=hk.HV + "Left_Arm_-_Steam_Fist.stl", role="armL", off=tuple(FIST), tris=1.7, weights=fist_weights, hard=True, nocut=True)
FJ = dict(hk.JW, uarmL=(7.7, 1.4, 21.9), farmL=(8.9, .7, 18.9), handL=(8.6, -4.6, 16.2), tipL=(8.3, -9, 14.2))
for _n, _b in (("theyn_gauntlet", "theyn"), ("salvager_jump_gauntlet", "salvager_jump")):
    _k = hk.KITS[_b]; KITS[_n] = dict(_k, parts=dict({k: v for k, v in _k["parts"].items() if k != "axe"}, fist=STEAM), J=FJ, hold={"R": hk.HOLD["R"]}, budget=_k["budget"] + 1000, zones=lambda n, p, r, W, I, z=_k["zones"]: fist_zones(n, p, r, W, I) if n == "fist" else z(n, p, r, W, I))
    MOVE[_n] = hk.MOVE[_b]


# ---------- Hearthkyn Warriors: rapid-fire bolter, ion blaster, and the one with the missile launcher
def launcher(p):
    """everything before the wrists but the fists: the left one sits inside the guard under the tubes"""
    l, _ = way(p, [(7.4, -3.6, 17.2), (5.9, -6.4, 17), (3.2, -7.8, 17.3)]); q, _ = way(p, [(-7.9, -4.2, 18.2), (-5.6, -6.6, 18.2), (-3.4, -7.4, 18.1)]); return (p[:, 1] < -4.6) & (((l > 1.55) | (p[:, 2] > 18.4)) & (q > 1.4) | (p[:, 2] > 19.6))


def launcher_zones(n, p, r, W, I):
    x, y, z = p.T; u = z + .055 * x                       # the tubes point a little down
    return Zo(p, "black").on((x > .4) & (u > 18.4) & (u < 24.2), "plate").on((x > .4) & (x < 2) & (u > 18), "bone").on((x > 9.6) & (x < 10.9) & (u > 17.6), "bone").on(x > 11.1, "suit").on((x > 7) & (u < 17.7), "steel").on((x < -1.4) & (z > 19.4) & (z < 23), "plate").on((x > 11.1) & (u < 17.9), "steel").out()


def x_rapid(q, x, y, z, m): q.on((x < -2.2) & (z > 18.4), "plate").on((x > .2) & (x < 7) & (z > 19.6) & (z < 22.7), "steel").on((x > -1.5) & (z > 22.7), "bone").on((z < 17.7) & (x < 0), "suit").on(x > 9.2, "steel")
def x_ion(q, x, y, z, m): q.on((x < -2) & (z > 18.4), "plate").on((x > 1.4) & (x < 8.2) & (z > 21.2) & (z < 23.2), "glow").on((x > 4.2) & (x < 7.4) & (z > 19.4) & (z < 21.2), "glow").on((z < 17.8) & (x > -2.2) & (x < 2.2) & (z > 14.4), "glow").on((z < 14.4) & (x < 3), "steel").on(x > 9.6, "glow")


KITS["hearthkyn_rapid"] = hk.make(dict(kits.HEARTHKYN, **hk.pair("Both_Arms_-_Ceyx_Repeating_Rifle.stl", (12.87, 4.7, 19.30), hk.G_CEY)), dict(gun=hk.weapon(x_rapid)), J=hk.J2, budget=20000)
KITS["hearthkyn_ion"] = hk.make(dict(kits.HEARTHKYN, **hk.pair("Both_Arms_-_Nucleic_Blaster.stl", (-.36, 4.7, 18.81), hk.G_BLA)), dict(gun=hk.weapon(x_ion)), J=hk.J2, budget=20000)
GROW = np.array((1.08, 1.25, 1.25)), np.array((-6., -6.5, 17.6))         # the launcher is made larger about the right fist: as printed it is hard to tell from the bolter in the game
def small(p): return (p - GROW[1]) / GROW[0] + GROW[1]


_arms = kits.split_arms(dict(file=hk.HV + "Both_Arms_-_Missile_Launcher.stl", role="chest", off=(.47, 4.66, 19.87)), launcher, hk.J2); _cut = _arms["gun"]["cut"]
_arms["gun"].update(grow=GROW, cut=lambda p, r: _cut(small(p), r))
KITS["hearthkyn_missile"] = hk.make(dict(kits.HEARTHKYN, **_arms), dict(gun=lambda n, p, r, W, I: launcher_zones(n, small(p), r, W, I)), J=hk.J2, budget=21000)
for _n in ("rapid", "ion", "missile"): MOVE["hearthkyn_" + _n] = {"moveSpeed": 5.05}

# ---------- Beserk leader: the fists stay the ones of the axe, the haft of the maul lies on the haft of the axe
MAUL = dict(kh.BESERK["axe"], file=kh.BE + "Hammer_-_Pose_2.stl", turns=TURNS(1.759, .481, -44.046), off=(-2.399, 1.447, 23.841), cut=lambda p, r: ~np.isin(r, (0, 2)))


def maul_zones(n, p, r, W, I):
    if n != "axe": return kh._be[n](n, p, r, W, I)
    e, u = kh.BLADES(p); return Zo(p, "leather").on(u < -7.2, "plate").on((u > 3) & (u < 8.4), "black").on(u > 8.4, "plate").on((u > 9) & (np.abs(e) < 1.5), "bone").on((u > 8.4) & (np.abs(e) > 5), "steel").on((u > 8.4) & (np.abs(e) > 5.9), "glow").out()


def _trunk(W, p, r, I, side, put): kh.KITS["beserk"]["edges"] = KITS["beserk_maul"]["edges"]; kh.BESERK["torso"]["weights"](W, p, r, I, side, put)      # bare() looks its edges up by name


KITS["beserk_maul"] = dict(kh.KITS["beserk"], parts=dict(kh.BESERK, torso=dict(kh.BESERK["torso"], weights=_trunk), axe=MAUL), zones=maul_zones); MOVE["beserk_maul"] = {"moveSpeed": 5.5}


# ---------- Thunderkyn with the clawed graviton cannon (the third of the kit's guns: the longest and highest one)
def w3_zones(n, p, r, W, I):
    if n != "gun": return ka.tk_zones(n, p, r, W, I)
    x, y, z = p.T; d = np.hypot(y + 16.6, z - 20.3 + .139 * x); h = (z > 21.96) & (((x > 7.86) & (x < 12.66) & (y > -16.4)) | ((x < -6.3) & (y > -17)))
    q = Zo(p, "plate").on((x > -2) & (x < 2.9) & (z > 18) & (z < 22.6), "steel").on((np.abs(x - .5) < .75) & (np.abs(z - 20.1) < 1.35), "glow").on((x > 6.4) & (x < 14) & (d < 2.55), "black").on((x > 8.2) & (z < 15.6), "black").on((x > 15.6) & (z < 15.8), "steel").on((x > 15.6) & (z > 15.8), "bone").on((x > 15.6) & (d < 1.75), "steel").on((x > 16.6) & (d < 1.5), "glow")
    return q.on((x > -.2) & (z < 12.9), "bone").on((x < -2.4) & (z < 15.2), "black").on((x < -1) & (z > 22.4), "black").on(h, "leather").on(h & (y > -13.9), "suit").out()


W3 = dict(ka.THUNDERKYN["gun"], file=ka.TK + "Weapon_3.stl", turns=TURNS(-54.938, 23.568, 15.675), off=(-36.04, -20.559, 17.732))
KITS["thunderkyn_heavy"] = dict(ka.KITS["thunderkyn"], parts=dict(ka.THUNDERKYN, gun=W3), zones=w3_zones); MOVE["thunderkyn_heavy"] = {"moveSpeed": 4.}

# ---------- vehicles of vehicles/ and walkers/: the same clips and sizes as with the first weapon
import kits_vehicles as kv  # noqa: E402
OTHER["hekaton_rail"] = dict(kv.OTHER["hekaton"]); OTHER["steeljack_disintegrator"] = dict(ka.OTHER["steeljack"]); MOVE["steeljack_disintegrator"] = ka.MOVE["steeljack"]
if "hekaton" in kv.MOVE: MOVE["hekaton_rail"] = kv.MOVE["hekaton"]
