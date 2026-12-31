"""Steeljack: our own design of a walking Ironkin machine, 4.2 m tall. Short thick legs under broad greaves, a hull like an anvil with a furnace behind
bars in the breast, a small sensor head sunk between the shoulders, a reactor with two chimneys on the back. The plates are made here (shapes.py);
borrowed from the print kits: the Champion's pauldron, and as arms the Sagitaur's autocannon or the Hearthguard's gauntlet, much enlarged.
No part follows Games Workshop's miniature of the same name.

body(arms) -> pieces and joints; arms = "guns", "beam" (the disintegrator in place of the autocannon) or "fists". Metres, on the ground, facing -Y, its left +X."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
from shapes import *  # noqa: E402,F403
import kits, kits_armour as ka  # noqa: E402
SC = .04                                                # one unit of the clip tables in metres
JOINT = dict(pelvis=(0, 0, 1.98), chest=(0, 0, 2.28), head=(0, -.52, 3.62), pod=(-.62, -.25, 3.8), hipl=(.6, 0, 1.96), kneel=(.68, -.1, 1.3), anklel=(.72, .06, .46), arml=(1.36, .02, 3.14), elbowl=(1.52, .08, 2.52), padl=(1.2, .02, 3.18))
SEAT = lambda part: (lambda v: kits.place(v, part))
PADS = ka.CHAMPION["padL"]; CANNON = dict(file="sj/Weapon_-_Automatic_Cannon.stl", turns=[]); FIST = dict(ka.HEARTHGUARD["armL"]); SIDE = dict(file="sj/Side_Weapon_1.stl", turns=[])
UARM = (0, 1, 2, 6, 7, 8, 21)                          # of the gauntlet arm: what lies above the elbow, and its hose


def mat4(rows, scale, src, dst):
    """rows = images of the source axes' coordinates; the point src goes to dst"""
    A = np.eye(4); A[:3, :3] = np.array(rows, float) * scale; A[:3, 3] = np.array(dst, float) - A[:3, :3] @ np.array(src, float); return A


def cannon_paint(p, s):                                 # p in the print's own mm: barrels along +z, mount below at y 0
    x, y, z = p.T; r = np.hypot(x - 10.4, y - 8.2); n = ["black", "steel", "plate", "bone", "glow"]; c = np.zeros(len(p), int); c[(z > 19) | (y < 1.4)] = 1; c[(z < 17.6) & (y > 1.4) & (x > 5.2) & (y < 11.6)] = 2; c[(z > 26.4) & (z < 36)] = 0; c[(z > 18.6) & (z < 20.4)] = 3; c[(y > 10.4) & (z < 9.6 + .8 * (y - 10.4)) & (x > 5.6)] = 2; c[x < 5.4] = 0; c[(y > 12.8) & (z < 12) & (x > 5.6) & (y - z > 8.6)] = 3
    c[(z > 13.2) & (z < 17.2) & (r > 3.5) & (y > 5) & (np.abs(y - 8.4) < 1.5)] = 4; return n, c


def fist_paint(p, s):
    n = ["steel", "plate", "black", "bone", "glow"]; c = np.zeros(len(p), int)
    for k, l in ((1, (3, 5, 30)), (2, (9, 11, 14, 4, 10)), (3, (13, 26, 15)), (4, (17,)), (0, (12,))): c[np.isin(s, l)] = k
    return n, c


def pad_paint(p, s):
    n = ["bone", "suit", "plate", "black"]; c = np.zeros(len(p), int); c[s == 1] = 1; c[np.isin(s, (0, 2, 3))] = 2; c[np.isin(s, (4, 5, 6, 7, 8))] = 3; return n, c


def side_paint(p, s): x, y, z = p.T; c = np.zeros(len(p), int); c[x < -53.4] = 1; c[(x < -55.2)] = 2; c[(x > -50.4) & (y > 10.2) & (y < 12.4)] = 3; return ["plate", "steel", "glow", "black"], c


BEAMK = .155                                            # its size on the walker: metres per print mm (the Hearthguard carry it at .085)
unit_ = lambda v: np.asarray(v, float) / np.linalg.norm(v)
BEAM = dict(ka.HEARTHGUARD["armR"])                     # the Hearthguard's disintegrator without the arm that holds it
def of_gun(p, r): return [k for k in range(int(r.max()) + 1) if kits.place(p[r == k], BEAM).mean(0)[1] < -6.2 and k not in (0, 10)]
def beam_paint(p, s):
    n = ["black", "plate", "steel", "bone", "glow", "suit"]; c = np.zeros(len(p), int)
    for k, l in ((1, (2,)), (2, (19, 20, 22, 46, 49, 51, 39, 7)), (3, (31, 32)), (4, (9, 15)), (5, (36, 60, 61))): c[np.isin(s, l)] = k
    return n, c


class Pieces(list):
    @staticmethod
    def on(bone, side): return bone if bone in ("dn_chest", "dn_head", "dn_pelvis") else bone + side       # pairs on the hull hang on the one hull
    def add(s, bone, paint, make, low=True, twin=False):
        for q in make if isinstance(make, list) else [make]:
            for side in ("_l", "_r") if twin else ("",):
                hi = q(3); lo = q(2) if low else None
                if side == "_r": hi = mirror(*hi); lo = lo and mirror(*lo)
                s.append(dict(bone=s.on(bone, side), hi=hi, low=lo, paint=paint, shells=None))
    def kit(s, bone, part, m, paint, keep=None, low=3000, twin=False, voxel=.014):
        inv = []; (v, f, sh), lo = sculpt(part["file"], lambda p: (inv.append(p), SEAT(part)(p))[1], m, keep, low=low, voxel=voxel); A = np.linalg.inv(np.array(m)); raw = v @ A[:3, :3].T + A[:3, 3]
        for side in ("_l", "_r") if twin else ("",): a, b = (mirror(v, f), mirror(*lo)) if side == "_r" else ((v, f), lo); s.append(dict(bone=s.on(bone, side), hi=a, low=b, paint=lambda p, sh, raw=raw: paint(raw, sh), shells=sh))


def body(arms):
    P = Pieces(); J = JOINT; hx, kx, ax = J["hipl"][0], J["kneel"][0], J["anklel"][0]
    T = lambda b, c, m, low=True: P.add(b, c, m, low, True); O = P.add
    # ---- feet: a broad shoe with three toes and a spur
    T("dn_foot", "black", block((.84, 1.2, .1), (ax, -.06, .05), bevel=.025)); T("dn_foot", "plate", block((.8, 1.06, .3), (ax, -.02, .23), top=(.66, .56), shift=(0, .06), bevel=.05)); T("dn_foot", "steel", drum(.2, .5, (ax, .06, .44), "X"))
    for k, w in ((-1, 5), (0, 0), (1, -5)): T("dn_foot", "plate" if k else "bone", block((.25, .46, .24), (ax + k * .27, -.62, .13), (8, 0, -w * 1.4), top=(.8, .62), shift=(0, .05), bevel=.035)); T("dn_foot", "black", block((.2, .12, .07), (ax + k * .285, -.86, .05), (0, 0, -w * 1.4), bevel=.015), False)
    T("dn_foot", "plate", block((.36, .3, .26), (ax, .56, .14), top=(.75, .6), shift=(0, -.05), bevel=.035)); T("dn_foot", "steel", rivets([(ax + a, y, .3) for a in (-.33, .33) for y in (-.3, .02, .32)]), False)
    # ---- greaves: wide at the bottom, like stove pipes with a plate in front
    T("dn_shin", "black", block((.42, .44, .78), (ax - .02, .02, .9), bevel=.04)); T("dn_shin", "plate", block((.86, .88, .6), (ax - .01, .03, .84), top=(.8, .78), shift=(-.02, -.03), bevel=.07)); T("dn_shin", "steel", block((.9, .92, .09), (ax - .01, .03, .575), bevel=.025))
    T("dn_shin", "plate", plate(chamfered(.6, .62, .15, .1), .12, (ax - .02, -.42, .9), (-7, 0, 0), .025, .84)); T("dn_shin", "bone", knot(.3, (ax - .02, -.484, .9), (-7, 0, 0), .014), False); T("dn_shin", "suit", plate(chamfered(.5, .4, .1), .08, (ax + .425, .04, .87), (0, 0, 90), .02, .84)); T("dn_shin", "steel", rivets([(ax - .02 + a, -.475 - b * .12, .9 + b) for a in (-.22, .22) for b in (-.23, .2)]), False)
    T("dn_shin", "black", block((.4, .1, .4), (ax - .02, .43, .86), bevel=.02)); [T("dn_shin", "steel", block((.36, .05, .045), (ax - .02, .485, .72 + .095 * k), (-22, 0, 0), bevel=.01), False) for k in range(4)]; T("dn_shin", "steel", [rod((ax + a, .4, .6), (kx + a, .3, 1.22), .045) for a in (-.27, .25)])
    # ---- knees and thighs
    T("dn_knee", "steel", drum(.19, .74, (kx, -.08, 1.3), "X")); T("dn_knee", "suit", plate(chamfered(.54, .5, .16, .12), .17, (kx, -.36, 1.34), (-4, 0, 0), .04, .72)); T("dn_knee", "bone", plate(chamfered(.24, .22, .07), .04, (kx, -.455, 1.34), (-4, 0, 0), .01, .85), False)
    T("dn_thigh", "black", block((.4, .46, .66), (.64, -.05, 1.62), bevel=.05)); T("dn_thigh", "plate", block((.72, .8, .5), (.665, -.06, 1.66), top=(.9, .92), shift=(-.02, .02), bevel=.06)); T("dn_thigh", "plate", plate(chamfered(.5, .4, .1), .09, (1.03, -.05, 1.68), (0, 0, 90), .02, .84)); T("dn_thigh", "bone", knot(.24, (1.08, -.05, 1.68), (0, 0, 90)), False)
    # ---- hips
    O("dn_pelvis", "steel", drum(.24, 1.36, (0, 0, 1.96), "X")); O("dn_pelvis", "black", block((.78, .74, .42), (0, 0, 1.98), bevel=.06)); O("dn_pelvis", "steel", drum(.58, .16, (0, 0, 2.2), n=28)); O("dn_pelvis", "plate", plate([(-.33, .24), (-.33, -.02), (-.16, -.36), (.16, -.36), (.33, -.02), (.33, .24)], .14, (0, -.42, 1.95), (6, 0, 0), .03, .84)); O("dn_pelvis", "bone", plate(chamfered(.27, .24, .07), .06, (0, -.5, 1.98), (6, 0, 0), .012, .85)); O("dn_pelvis", "glow", drum(.055, .04, (0, -.54, 1.985), "Y", bevel=.006), False)
    O("dn_pelvis", "plate", plate([(-.4, .22), (-.4, -.1), (-.22, -.3), (.22, -.3), (.4, -.1), (.4, .22)], .12, (0, .42, 1.95), (-6, 0, 180), .03, .84))
    # ---- hull: an anvil
    O("dn_chest", "black", block((1.36, 1.2, .3), (0, 0, 2.38), top=(1.12, 1.1), bevel=.05)); O("dn_chest", "plate", side_cut([(-.56, 2.44), (-.86, 2.78), (-.84, 3.2), (-.56, 3.52), (.3, 3.62), (.72, 3.4), (.8, 2.86), (.58, 2.44)], 1.86, 0, .06, .84))
    O("dn_chest", "plate", plate(chamfered(.98, .34, .1, .14), .12, (0, -.75, 2.6), (39, 0, 0), .03, .86)); O("dn_chest", "bone", knot(.23, (-.24, -.79, 2.555), (39, 0, 0)) + knot(.23, (.24, -.79, 2.555), (39, 0, 0), flip=True), False)
    T("dn_chest", "plate", plate([(-.27, -.2), (.2, -.27), (.29, -.12), (.29, .27), (-.1, .27), (-.27, .12)], .13, (.62, -.87, 3.02), (0, 0, 8), .035, .86)); T("dn_chest", "bone", plate([(-.17, -.05), (.17, -.05), (.17, .05), (-.11, .05)], .04, (.63, -.945, 3.17), (0, 0, 8), .008, .9), False); T("dn_chest", "steel", rivets([(.42, -.905, 2.88), (.84, -.965 + .13, 2.82), (.84, -.84, 3.2)], .024), False)
    # the furnace: a ring, the glow, bars before it
    O("dn_chest", "steel", drum(.35, .2, (0, -.86, 3.0), "Y", n=24, bevel=.03)); O("dn_chest", "black", drum(.285, .03, (0, -.955, 3.0), "Y", n=24, bevel=.004)); O("dn_chest", "glow", drum(.25, .06, (0, -.955, 3.0), "Y", r2=.2, n=24, bevel=.01)); O("dn_chest", "steel", [block((.05, .06, .56), (a, -.99, 3.0), bevel=.012) for a in (-.13, 0, .13)]); O("dn_chest", "steel", block((.6, .05, .05), (0, -.985, 3.0), bevel=.012), False); O("dn_chest", "bone", [drum(.035, .06, (.31 * math.cos(a), -.95, 3.0 + .31 * math.sin(a)), "Y", bevel=.006, n=6) for a in np.arange(8) * math.pi / 4 + math.pi / 8], False)
    # collar round the head, deck, shoulder blocks
    O("dn_chest", "plate", plate([(-.46, -.1), (.46, -.1), (.36, .13), (-.36, .13)], .1, (0, -.86, 3.44), (-34, 0, 0), .025, .88)); T("dn_chest", "plate", block((.2, .74, .3), (.46, -.44, 3.58), (0, 0, 0), top=(.6, .8), shift=(.03, .04), bevel=.04)); T("dn_chest", "bone", block((.13, .52, .03), (.49, -.42, 3.735), bevel=.01), False); O("dn_chest", "black", drum(.3, .16, (0, -.46, 3.54), n=20))
    T("dn_chest", "black", block((.36, .72, .66), (.98, .02, 3.12), bevel=.06)); T("dn_chest", "steel", drum(.3, .32, (1.2, .02, 3.14), "X", n=22)); T("dn_chest", "suit", plate(chamfered(.62, .5, .1), .08, (.945, -.02, 2.76), (0, -9, 90), .02, .86)); T("dn_chest", "black", [block((.02, .34, .035), (.995, -.02, 2.66 + .1 * k), (0, -9, 0), bevel=.006) for k in range(3)], False)
    # reactor on the back with two chimneys
    O("dn_chest", "plate", block((1.24, .52, 1.0), (0, .92, 3.06), top=(.86, .8), shift=(0, -.03), bevel=.07)); O("dn_chest", "black", block((.62, .08, .62), (0, 1.165, 3.02), (3, 0, 0), bevel=.02)); O("dn_chest", "glow", block((.52, .05, .52), (0, 1.19, 3.02), (3, 0, 0), bevel=.01)); O("dn_chest", "steel", [block((.58, .05, .055), (0, 1.225, 2.81 + .105 * k), (-24, 0, 0), bevel=.012) for k in range(5)])
    T("dn_chest", "steel", drum(.17, .5, (.46, .92, 3.62), r2=.15, bevel=.02)); T("dn_chest", "plate", drum(.19, .26, (.46, .92, 3.98), bevel=.025)); T("dn_chest", "black", drum(.165, .1, (.46, .92, 4.13), r2=.14, bevel=.012)); T("dn_chest", "glow", drum(.11, .02, (.46, .92, 4.185), bevel=.002), False); T("dn_chest", "bone", drum(.2, .05, (.46, .92, 3.84), bevel=.01), False)
    T("dn_chest", "black", hose([(.5, 1.12, 2.72), (.62, 1.2, 2.5), (.66, .86, 2.36), (.56, .5, 2.4)], .055)); T("dn_chest", "steel", rivets([(a, 1.19 - .02 * b, 2.7 + b * .37) for a in (.42,) for b in (0, 1, 2)]), False); T("dn_chest", "plate", block((.24, .5, .5), (.72, .86, 3.02), top=(.7, .8), bevel=.04))
    # ---- head: a small wedge with one band of sensors
    hy, hz = J["head"][1], J["head"][2]; O("dn_head", "plate", side_cut([(hy - .27, hz + .04), (hy - .33, hz + .14), (hy - .2, hz + .34), (hy + .14, hz + .36), (hy + .28, hz + .2), (hy + .24, hz + .02)], .46, 0, .03, .8)); O("dn_head", "black", block((.4, .1, .13), (0, hy - .265, hz + .17), (-20, 0, 0), bevel=.015)); O("dn_head", "glow", block((.34, .05, .06), (0, hy - .315, hz + .175), (-20, 0, 0), bevel=.012)); O("dn_head", "bone", block((.1, .46, .05), (0, hy - .02, hz + .37), (3, 0, 0), top=(.6, .9), bevel=.012)); T("dn_head", "steel", drum(.09, .09, (.235, hy + .0, hz + .19), "X", bevel=.012))
    O("dn_head", "steel", rod((.22, hy + .16, hz + .22), (.26, hy + .24, hz + .72), .012), False)
    # ---- arms
    P.kit("dn_pad", PADS, mat4(np.eye(3), .108, (6.7, .5, 23.6), J["padl"]), pad_paint, low=2300, twin=True, voxel=.016)
    ex, ey, ez = J["elbowl"]; T("dn_arm", "black", block((.36, .42, .62), (1.45, .05, 2.82), (0, 9, 0), bevel=.05)); T("dn_arm", "suit", plate(chamfered(.44, .42, .1), .08, (1.65, .05, 2.8), (0, -9, 90), .02, .86)); T("dn_arm", "steel", drum(.29, .24, (1.36, .02, 3.14), "X", n=22))
    if arms in ("guns", "beam"):
        T("dn_elbow", "steel", drum(.19, .5, (ex, ey, ez), "X")); m = mat4(((-1, 0, 0), (0, 0, -1), (0, -1, 0)), .056, (10.4, 0, 9.9), (ex, ey - .12, ez - .06)); 
        if arms == "guns": P.kit("dn_farm", CANNON, m, cannon_paint, low=5200, twin=True, voxel=.012)
        else:                                          # muzzle ahead, its back at the elbow, under the same cover plate
            d, u = (lambda d, u: (d, unit_(u - d * (u @ d))))(unit_((-.17, -.975, -.13)), np.array((0, 0, 1.))); m = mat4(np.outer((0, -1, 0), d) + np.outer((0, 0, 1), u) + np.outer((1, 0, 0), np.cross(u, -d)), BEAMK, (-12.2, -8.6, 20.4), (ex, ey - .14, ez - .56)); P.kit("dn_farm", BEAM, m, beam_paint, keep=of_gun, low=5200, twin=True, voxel=.012)
        T("dn_farm", "plate", block((.62, .92, .24), (ex, ey - .22, ez + .06), top=(.74, .84), shift=(0, .04), bevel=.05)); T("dn_farm", "bone", knot(.3, (ex, ey - .2, ez + .185), (-90, 0, 0), .012), False); T("dn_farm", "plate", plate(chamfered(.66, .3, .08), .08, (ex + .33, ey - .22, ez - .1), (0, -8, 90), .02, .86)); T("dn_farm", "steel", rivets([(ex + a, ey - .22 + b, ez + .17) for a in (-.23, .23) for b in (-.32, .3)]), False)
        J = dict(J, wristl=(ex, ey - 1., ez - .4)); mu = tuple(np.array((ex, ey - .12, ez - .06)) + np.array((0, -(40.2 - 9.9), -8.2)) * .056); mu = mu if arms == "guns" else (ex, ey - 1.85, ez - .56); marks = {"marker_gun_muzzle_l": ("dn_farm_l", mu), "marker_gun_muzzle_r": ("dn_farm_r", (-mu[0], mu[1], mu[2]))}
    else:
        T("dn_elbow", "steel", drum(.2, .54, (ex, ey, ez), "X")); d0 = np.array((.6, -.78, -.1)) / np.linalg.norm((.6, -.78, -.1)); d1 = np.array((.06, -.74, -.67)) / np.linalg.norm((.06, -.74, -.67))       # the sculpted forearm -> down and ahead
        def frame(d, u): x = np.cross(u, d); x /= np.linalg.norm(x); return np.stack([x, np.cross(d, x), d], 1)
        Rm = frame(d1, np.array((.85, -.35, .4))) @ frame(d0, np.array((.1, .02, 1.))).T; P.kit("dn_farm", FIST, mat4(Rm, .116, (9.7, 0, 19.6), (ex, ey, ez)), fist_paint, keep=[k for k in range(52) if k not in UARM], low=6500, twin=True, voxel=.012)
        T("dn_farm", "plate", block((.56, .56, .5), tuple(np.array((ex, ey, ez)) + d1 * .3), (47.8, 0, 0), top=(1.12, 1.12), bevel=.06)); J = dict(J, wristl=tuple(np.array((ex, ey, ez)) + d1 * .9))
        # the small gun sits on the hull beside the head and turns there
        px, py, pz = J["pod"]; O("dn_chest", "steel", drum(.17, .16, (px, py, pz - .16))); O("dn_pod", "steel", block((.2, .3, .16), (px, py + .02, pz - .04), bevel=.03)); P.kit("dn_pod", SIDE, mat4(((0, 0, 1), (1, 0, 0), (0, 1, 0)), .098, (-49.4, 9.2, 36.3), (px, py - .02, pz)), side_paint, low=1500, voxel=.012)
        mu = (px, py - .64, pz + .22); marks = {"marker_gun_muzzle": ("dn_pod", mu)}
    for k in [k for k in J if k[-1] == "l" and k[:-1] in ("hip", "knee", "ankle", "arm", "elbow", "pad", "wrist")]: J = dict(J, **{k[:-1] + "r": (-J[k][0], J[k][1], J[k][2])})
    return P, J, marks


def skeleton(J, marks, pod):
    off = lambda p, x, y, z: (p[0] + x, p[1] + y, p[2] + z)
    b = {"dn_root": (None, (0, 0, 0), (0, 0, .24)), "dn_pelvis": ("dn_root", J["pelvis"], off(J["pelvis"], 0, 0, .28)), "dn_chest": ("dn_pelvis", J["chest"], off(J["chest"], 0, 0, .8)), "dn_head": ("dn_chest", J["head"], off(J["head"], 0, 0, .3))}
    if pod: b["dn_pod"] = ("dn_chest", J["pod"], off(J["pod"], 0, -.3, 0))
    for s in "lr":
        j = lambda k: J[k + s]
        b.update({"dn_thigh_" + s: ("dn_pelvis", j("hip"), j("knee")), "dn_shin_" + s: ("dn_thigh_" + s, j("knee"), j("ankle")), "dn_foot_" + s: ("dn_shin_" + s, j("ankle"), off(j("ankle"), 0, -.4, -.3)), "dn_knee_" + s: ("dn_thigh_" + s, j("knee"), off(j("knee"), 0, .3, .03)),
            "dn_pad_" + s: ("dn_chest", j("pad"), off(j("pad"), 0, 0, .4)), "dn_arm_" + s: ("dn_pad_" + s, j("arm"), j("elbow")), "dn_farm_" + s: ("dn_arm_" + s, j("elbow"), j("wrist")), "dn_elbow_" + s: ("dn_arm_" + s, j("elbow"), off(j("elbow"), 0, .3, .07))})
    for k, (par, p) in marks.items(): b[k] = (par, p, off(p, 0, -.15, 0))
    return b
