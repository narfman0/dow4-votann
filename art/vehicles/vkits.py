"""Print kits -> vehicles: which files, how they go together, what moves, what is painted how. Used by vehicle.py.

Coordinates are the kit's own (mm) after `ops`; the vehicle faces -Y, its left is +X. "Right" parts of the maker lie on -X.
"""
import math
import numpy as np
from paint import PALETTE, SHARE, Zo  # noqa: F401  the infantry's paints
def one(k): return lambda p, n, s: Zo(p, k).out()
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
S = lambda t, n=1, ph=0.: math.sin(2 * math.pi * (n * t + ph))
def key(t, *ks):
    """smooth curve through (moment, value) pairs"""
    if t <= ks[0][0]: return ks[0][1]
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t <= b: return x + (y - x) * float(ss(t, a, b))
    return ks[-1][1]
def tube(p, pts, r):
    """points within r of a line through pts (pipes, roll bars)"""
    d = np.full(len(p), 1e9); q = np.array(pts, float)
    for a, b in zip(q, q[1:]): u = b - a; t = np.clip((p - a) @ u / (u @ u), 0, 1); d = np.minimum(d, np.linalg.norm(p - a - t[:, None] * u, axis=1))
    return d < r


# ---------- Sagitaur ("Vurgalis"): every part is filed standing on its tail like the body, so nothing is turned, only moved: hub keys on the body's
# square keys (flat on flat), panels' recesses over the pads (loops.py), tank on the slope beside the front socket, antenna on the ring at the tail.
UF = ("r", "X", 90)
MIR = ("m", "X")
SG = "sagt/"; WH = 2.7                                    # wheel | arm: cut in the gap between them
FW, MW, RW = (-26.34, -19.65, 72.0), (-26.12, -17.65, 31.3), (-26.12, -17.65, 6.7)
HUBF, HUB = (-1.42, 24.16), (-3.353, 11.71)              # middles of the tyres in their files (round.py): all six are the same wheel
def sag(name, at, bone="hull", zones=None, mir=False, **k): return dict(file=SG + name + ".stl", ops=[("t", at)] + ([MIR] if mir else []) + [UF], bone=bone, zones=zones or one("plate"), **k)
half = lambda keep: [((WH, 0, 0), (keep, 0, 0))]
def axle(at, c): return np.array((0, -(c[1] + at[2]), c[0] + at[1]))                # placed
AF, AM = axle(FW, HUBF), axle(MW, HUB); AR = AM + (0, 24.6, 0)
def wheel_to(at, left): return ([("r", "Z", 180, tuple(AM))] if left else []) + [("t", tuple(at - AM))]     # the other side: half a turn about the upright


def file(p): return np.c_[p[:, 0], p[:, 2], -p[:, 1]]     # placed points as filed (nose +z, roof +y), as the pictures of the parts show them
def bulge(p, c, deg=4):
    """how far points stand out from a smooth dome through all of them (ribs > 0, panes < 0)"""
    d = p - np.array(c, float); r = np.linalg.norm(d, axis=1); u = d / r[:, None]; A = np.stack([u[:, 0] ** i * u[:, 1] ** j * u[:, 2] ** k for i in range(deg + 1) for j in range(deg + 1 - i) for k in range(deg + 1 - i - j)], 1); w = np.ones(len(p))
    for _ in range(6): s = np.linalg.lstsq(A * w[:, None], r * w, rcond=None)[0]; e = r - A @ s; w = 1 / np.maximum(np.abs(e), .15)
    return e
def z_sbody(p, n, s):
    x, y, z = file(p).T; a = np.abs(x); f = file(n); q = Zo(p, "plate"); P3 = np.c_[a, y, z]
    q.on((y < -15.3) | (a < 17.6) & (y < -.8) & (z < 98), "black"); q.on((z > 67.2) & (a < 19.4) & (y > -9.6) & (z < 99), "black")
    q.on((a < 13) & (y < -8.5) & (z > 86) & (y > -22), "plate"); q.on((a < 9.5) & (z > 97.5) & (y < -8), "steel"); q.on((z > 98.5) & (y > -8), "black")
    q.on((y > 17.2) & (z > 18.4) & (z < 23.4) & (a < 17), "black"); q.on((y > 16.6) & (z > 67.9), "black")
    q.on(tube(P3, [(15, 18.5, 21), (19.5, 14, 24), (22.6, 4.5, 30), (23.1, 0, 31.5), (22.4, -17, 31.6), (16, -18, 31.6)], 2.7) | tube(P3, [(23, 1.2, 50), (23, 1.2, 70)], 2.6) | tube(P3, [(23, 2, 55.6), (22.4, -17, 55.6), (16, -18, 55.6)], 2.5), "black")
    q.on((a > 11.5) & (a < 17.5) & (y < -15) & (z > 13) & (z < 66), "black"); q.on((a > 15.8) & (y < -4.5) & ((np.hypot(y + 11.7, z - 79) < 5.6) | (np.hypot(y + 8.4, z - 22.4) < 5.6) | (np.hypot(y + 8.4, z - 47) < 5.6)), "steel")
    q.on((x < -2.6) & (x > -18.6) & (z > 46.6) & (z < 63) & (y > 20.6), "suit"); q.on((np.hypot(x + 8.99, z - 34.5) < 7.6) & (y > 20.3), "steel"); q.on((x > 2.2) & (x < 19) & (z > 38) & (z < 65) & (y < 18.6) & (y > 8), "black")
    q.on((a > 20.4) & (z > 70.6) & (y > -6.4) & (f[:, 0] * np.sign(x) > -.5), "suit"); q.on((np.hypot(x + 6, z - 29.5) < 3.4) & (y > 14) & (y < 19.8), "black")
    q.on((a < 13.2) & (z < 5.5 + .5 * y) & (y < 7.4) & (y > -17) & (f[:, 2] > -.5), "black"); q.on((np.hypot(a - 14, y + 13.6) < 4.6) & (z < 11), "steel"); q.on((z < 22) & (a > 9.6) & (a < 21) & (np.abs(x + 12.45) < 3.2) & (np.abs(z - 11.4) < 3.2), "black"); return q.out()
def z_dome(c):
    def f(p, n, s): q = Zo(p, "plate"); e = bulge(file(p), c); return q.on(e < .22, "black").out()
    return f
def z_panel(k, edge="bone"):
    def f(p, n, s): return Zo(p, k).on(s > 0, "steel").out()
    return f
def z_tank(p, n, s): return Zo(p, "bone").on(s < 12, "steel").out()
def z_arm(c, r):
    def f(p, n, s): q = Zo(p, "steel"); d = np.hypot(p[:, 1] - c[1], p[:, 2] - c[2]); q.on(d < r, "black"); q.on((d > 12.4) & (np.abs(p[:, 0]) > 22.6), "plate"); return q.out()
    return f
def z_wheel(p, n, s):
    d = np.hypot(p[:, 1] - AM[1], p[:, 2] - AM[2]); q = Zo(p, "black"); q.on(d < 7.55, "steel"); q.on((d < 4.4), "bone"); return q.out()
def z_door(p, n, s):
    x, y, z = file(p).T; return Zo(p, "suit").on((s > 1) | (y < -17.5), "steel").out()
def z_ant(p, n, s): return Zo(p, "black").on(p[:, 2] < 20, "steel").out()
def z_cann(p, n, s):
    x, y, z = file(p).T; x, y, z = x + 19.49, y - 22.3, z - 24.56; q = Zo(p, "steel"); q.on(y < 1.6, "black"); q.on((z < 16.2) & (y > 1.6) & (x > 4.6), "plate"); q.on((y - .78 * z > 4.2) & (z < 10.2) & (x > 4.4), "bone"); q.on((x < 4.6) & (y > 1.6) & (z < 15), "black"); q.on((z > 18.8) & (z < 26.4), "black"); q.on(z > 34, "black"); return q.out()
def z_beam(p, n, s):
    x, y, z = file(p).T; x, y, z = x + 8.97, y - 31.77, z - 20.51; q = Zo(p, "steel"); q.on(y < -4.4, "black"); q.on((z < 22.4) & (y > -6), "plate"); q.on((np.abs(x) > 6.1) & (z < 22.4), "bone"); q.on((z > 22.4) & (z < 42) & ((y < -.9) | (y > 5.1)), "plate"); q.on((z > 24) & (z < 34) & (y > -.4) & (y < 4.8), "glow"); q.on(z > 42, "black"); return q.out()
SAG = {
    "body": sag("Main_Body", (0, 0, 0), zones=z_sbody),
    "canopy": sag("Front_Canopy", (0, 5.2, 67.7), zones=z_dome((0, -7, 67.7))),
    "canopyR": sag("Rear_Canopy", (-11.8, 0, 36.5), cut=lambda p, s: p[:, 0] < 35, zones=z_dome((10.6, 10, 51))),
    "door": sag("Back_Door", (-12, -20.5, 1.63), zones=z_door),
    "antenna": sag("Antenna", (-14.9, 10.5, -8.9), zones=z_ant, tris=.8),
}
for k_, m_ in (("R", False), ("L", True)):
    SAG["front" + k_] = sag("Front_Panel_-_Right", (-24.31, 4.23, 58.13), mir=m_, zones=z_panel("bone")); SAG["mid" + k_] = sag("Mid_Panel_-_Right", (-27.72, -3.48, 26.42), mir=m_, zones=z_panel("suit")); SAG["rear" + k_] = sag("Rear_Panel_-_Right", (-25.48, -3.06, 12.0), mir=m_, zones=z_panel("bone"))
    SAG["tank" + k_] = sag("Fuel_Tank_-_Right", (-3.61, 19.7, 58.96), mir=m_, zones=z_tank)
    SAG["armF" + k_] = sag("Front_Wheel_-_Right", FW, mir=m_, slice=half(1), near=((-1.42, 24.16), 13.), zones=z_arm(AF, 9)); SAG["armM" + k_] = sag("Rear_Wheel_-_Right", MW, mir=m_, slice=half(1), zones=z_arm(AM, 9), copies={"armR" + k_: ([("t", (0, 24.6, 0))], "hull")})
SAG["wheelMR"] = sag("Rear_Wheel_-_Right", MW, "wheelMR", slice=half(-1), after=lambda p: np.hypot(p[:, 1] - HUB[0], p[:, 2] - HUB[1]) < 11.9, zones=z_wheel, tris=1.5, copies={"wheel" + k: (wheel_to(at, k[1] == "L"), "wheel" + k) for k, at in (("ML", AM), ("FR", AF), ("FL", AF), ("RR", AR), ("RL", AR))})
def w_turret(y0, y1):
    def f(p): k = ss(p[:, 2], y0, y1); return {"turret": 1 - k, "gun": k}
    return f
def barrels(p, s): return p[:, 2] > 19.4
CANNON = {"cannon": sag("Weapon_-_Automatic_Cannon", (-19.49, 22.3, 24.56), "gun", weights=w_turret(24.2, 24.9), slice=[((0, 0, 20.3), (0, 0, -1))], zones=z_cann, tris=1.3),
          "barrel": sag("Weapon_-_Automatic_Cannon", (-19.49, 22.3, 24.56), "barrel", slice=[((0, 0, 20.3), (0, 0, 1))], zones=z_cann, tris=1.6)}
BEAMER = {"cannon": sag("Weapon_-_Laser_Beamer", (-8.97, 31.77, 20.51), "gun", weights=w_turret(24.4, 25.4), zones=z_beam, tris=1.4)}


# ---------- clips of a vehicle on wheels: wheels are children of root, so they stay on the ground while the hull works on its springs
WHEELS = ["wheel" + a + b for a in "FMR" for b in "RL"]
def car_idle(t, C): return {"hull": ((0, 0, .008 * S(t, 6) + .006 * S(t, 1, .2)), (.16 * S(t, 1, .1), .22 * S(t, 1, .3), 0)), "turret": ((0, 0, 0), (0, 0, key(t, (0, 0), (.22, 14), (.45, 14), (.72, -11), (.86, -11), (1, 0)))), "gun": ((0, 0, 0), (1.2 * S(t, 1, .1) - 1.2 * S(0, 1, .1), 0, 0))}
def car_move(t, C):
    q = {"hull": ((.006 * S(t, 2, .1), 0, .022 * S(t, 2) + .01 * S(t, 5, .3)), (.55 + .5 * S(t, 2, .3), .55 * S(t, 1), 0)), "turret": ((0, 0, 0), (0, 0, .8 * S(t, 1, .4))), "gun": ((0, 0, 0), (-.5 * S(t, 2, .4), 0, 0))}
    for k in C["wheels"]: q[k] = ((0, 0, 0), (360. * t, 0, 0))
    return q
def car_fire(t, C):
    """a burst: the barrels turn (a third of a turn looks the same), every shot kicks"""
    e = float(ss(t, 0, .08) * ss(t, 1, .8)); k = max(0., 1 - ((t * C.get("shots", 5)) % 1) * 1.8) * e if t < .999 else 0; r = C.get("kick", .05)
    return {"hull": ((0, .02 * k * r / .05, 0), (-.35 * k * r / .05, 0, 0)), "gun": ((0, r * k, 0), (-.5 * k, 0, .25 * S(t, 3) * e)), "barrel": ((0, 0, 0), (0, C.get("spin", 0) * t, 0))}
def car_beam(t, C):
    k = key(t, (0, 0), (.08, 1), (.2, .8), (.8, 0)); h = key(t, (0, 0), (.13, 1), (.4, -.25), (.8, 0)); q = C.get("kick", .2); return {"hull": ((0, .05 * h, 0), (-1.1 * h, 0, 0)), "gun": ((0, q * k, 0), (-2. * k, 0, 0))}
def car_die(t, C):
    """a blow from below: the hull jumps, drops through its broken springs onto the belly, the wheels fall outward, the gun hangs"""
    D = C["die"]; j = math.sin(math.pi * min(1, t / .34)) if t < .34 else 0; g = float(ss(t, .24, .46)); b = math.sin(math.pi * min(1, max(0, (t - .46) / .16))); h = float(ss(t, .3, .75)); q = {"hull": ((.05 * h, .1 * h, D["up"] * j - D["down"] * g + .05 * b), (D["pitch"] * h - 5 * j, D["roll"] * h + 4 * j + 1.2 * b, D.get("yaw", 3) * h)), "turret": ((0, 0, 0), (2 * h, 2 * h, D.get("turn", -24) * h)), "gun": ((0, 0, 0), (D["droop"] * h, 0, 0))}
    for i, k in enumerate(C["wheels"]):
        L = 1 if k.endswith("L") else -1; a = D["camber"] * (1 + .35 * math.sin(i * 2.3)) * g; r = C["wheelr"]; w = C["wheelw"]; lift = r * (math.cos(math.radians(a)) - 1) + w * math.sin(math.radians(a)); u = .16 * j * (1 if i % 2 else .5)
        q[k] = ((L * (.06 + .05 * (i % 3)) * g, .04 * math.sin(i * 1.7) * g, lift + u), (9 * math.sin(i * 1.9) * h, -L * a, L * 7 * math.sin(i * 1.3 + 1) * g))
    return q
def CAR(fire=car_fire, sec=.8, turn=1.2): return {"idle_1": (4, car_idle, ""), "move_1": (turn, car_move, ""), "fire_1": (sec, fire, ""), "die_1": (1.7, car_die, "fall")}
def sbones(piv, barrel=None):
    b = {"root": (None, None), "hull": ("root", (0, -50, -8)), "turret": ("hull", (-8.99, -34.5, 22.3)), "gun": ("turret", piv)}
    if barrel: b["barrel"] = ("gun", barrel)
    b.update({k: ("root", tuple(np.array((s_ * 31.7, 0, 0)) + at)) for f_, at in (("F", AF), ("M", AM), ("R", AR)) for d_, s_ in (("R", -1), ("L", 1)) for k in ["wheel" + f_ + d_]}); return b


_sag = dict(sc=.055, hover=0, mid=(0, -52), fine=.75, small=1.0, noise=2.5, cage=.45, sink=.03, wheels=WHEELS, wheelr=.637, wheelw=.17, die=dict(up=.3, down=.44, pitch=2.6, roll=6, droop=11, camber=21))
KITS = {
    "sagitaur": dict(_sag, budget=24000, parts=dict(SAG, **CANNON), bones=sbones((-8.99, -31.1, 30.4), (-8.99, -45, 31.4)), clips=CAR(), spin=240),
    "sagitaur_beamer": dict(_sag, budget=24000, parts=dict(SAG, **BEAMER), bones=sbones((-8.99, -34.5, 32.5)), clips=CAR(car_beam, 1.), kick=.16),
}


# ---------- Hernkyn trike: filed nose down with its rider (one arm on the bar); head, gun arm, gunner behind the seat and his gun are loose
PF = [("r", "X", 90), ("r", "Z", 180)]
def pio(name, at=(0, 0, 0), bone="hull", zones=None, pre=(), **k): return dict(file="piot/" + name + ".stl", ops=list(pre) + [("t", at)] + PF, bone=bone, zones=zones or one("plate"), **k)
BIKE = lambda p, s: s == 0                              # crumbs of the file stay behind
HELM = [("t", (-27.05, -10.1, -3.07)), ("r", "Y", 180), ("r", "X", 14)]      # the closed helmet is filed backwards; its flat base goes on the collar's rim
BX = -24.15                                              # middle of the trike
PADS = {"padF": ((BX, 6.0, .3), (0, .42, .91), 11.2), "padR": ((-37.58, 65.46, -1.95), (.25, -.26, .93), 9.2), "padL": ((-10.3, 65.45, -1.96), (-.25, -.26, .93), 9.2)}
def pad(p, k):
    """height over the underside and distance from the axle of one of the three hover pads"""
    c, n, _ = PADS[k]; n = np.array(n) / np.linalg.norm(n); d = p - np.array(c); t = d @ n; return t, np.linalg.norm(d - t[:, None] * n, axis=1)
TOP = {"padF": 5.7, "padR": 6.6, "padL": 6.6}
def is_pad(p, k): t, r = pad(p, k); return (r < 12.8) & (t < TOP[k]) & (t > -3) & ((r > 3.6) | (t < TOP[k] - .8))
def w_trike(p):
    w = {k: is_pad(p, k) * 1. for k in PADS}; w["hull"] = 1 - sum(w.values()); return w
def inside(u, v, poly):
    c = np.zeros(len(u), bool)
    for (a, b), (d, e) in zip(poly, poly[1:] + poly[:1]):
        if b != e: c ^= ((b > v) != (e > v)) & (u < (d - a) * (v - b) / (e - b) + a)
    return c
def z_trike(chief=False):
    cap, shield = ("bone", "bone") if chief else ("suit", "suit")
    def f(p, n, s):
        x, y, z = p.T; x = x - BX; a = np.abs(x); q = Zo(p, "plate")
        q.on((z < 9) & (y > 14) & (y < 50), "black"); q.on((y > 9) & (y < 24) & (z < 13), "steel"); q.on((a > 4.4) & (y > 38) & (y < 62) & (z < 9), "black"); q.on((y > 58) & (z > 5) & (z < 19.5), "steel")
        q.on((y > 50.6) & (y < 56) & (z > 26), "black"); q.on((a < 4.4) & (y > 50.6) & (y < 56) & (z > 30), "bone"); q.on((y > 57.5) & (z > 19.4) & (z < 25.5), "black")
        q.on((a > 6.8) & (y > 49) & (y < 58.5) & (z > 8) & (z < 20), "steel"); q.on((a > 9.9) & (y > 50) & (y < 57) & (z > 10) & (z < 18), "bone")
        q.on((x < -4.6) & (y > 13) & (y < 36) & (z > 8.5) & (z < 24), "black"); q.on((x < -7.4) & (y > 17) & (y < 27) & (z > 11.5) & (z < 19), "bone")
        q.on((x > 3.2) & (y > 5) & (y < 36) & (z > 12.5) & (z < 22.5), "steel"); q.on((a < 4.6) & (y > 13.4) & (y < 20.2) & (z > 11.4) & (z < 18.8), "leather")
        q.on((a > 4.6) & (y > 22) & (y < 38) & (z > 2) & (z < 11.5), "suit"); q.on((a < 6.4) & (y > 31) & (y < 39.4) & (z > 19) & (z < 29), shield)
        co = inside(y, z, [(51.5, 27), (51.8, 24), (50.6, 17), (47.6, 10), (43, 4), (39, 5), (37.6, 13), (36.8, 20), (39, 25), (40, 30), (50, 32)]) & (a < 12.5); q.on(co, "leather"); q.on(co & (a < 3.6) & (y < 43) & (z < 25.5), "plate"); q.on(co & (z > 26.6) & (y > 44), "bone" if not chief else "hair")
        arm = tube(np.c_[x * (1 if not chief else -1), y, z], [(6.8, 45.5, 24), (7.6, 40, 24), (7.6, 34, 24.2)], 2.6); q.on(arm, "suit"); q.on(arm & (y < 37), "leather")
        q.on((np.hypot(x, y - 45) < 3.6) & (z > 24.5) & (z < 28.4) & co, "black")
        if chief: q.on((y > 55.5) & (z > 14) & (a < 8) & (y < 60), "leather")
        for k in PADS: t, r = pad(p, k); i = is_pad(p, k); q.on(i, "black"); q.on(i & (t > 2.75), cap); q.on(i & (t > 2.75) & (r < 6.4), "plate")
        q.on(((np.abs(x) < 3) & (pad(p, "padF")[0] > 3.2) & (y < 1.8) & (z < 9) & (y > -1.6) & (z > 5.2)), "glow"); return q.out()
    return f
def z_helm(p, n, s):
    """the closed helmet, seen in its own file: crown +y, face +z"""
    x, y, z = back(p, HELM + [("t", (24.15, 28.0, 45.0))] + PF).T; q = Zo(p, "plate"); q.on(np.linalg.norm(np.c_[x - 27.05, y - 10.1, z - 3.07], axis=1) > 3.62, "bone"); return q.on((np.abs(x - 27.05) < 2.05) & (y > 10.75) & (y < 11.75) & (z > 3.6), "glow").out()
def z_chief(p, n, s):
    x, y, z = back(p, [("t", (21.1, 15.6, 36.4))] + PF).T; q = Zo(p, "skin"); q.on((y < 13.5) & (z < 8.) & (z > 5.2) & (np.abs(x - 2.95) > .55) & (np.abs(x - 2.95) < 2.3), "hair"); q.on((y > 14.5) & (y < 15.8) & (z < 7.2) & (np.abs(x - 2.95) > .4) & (np.abs(x - 2.95) < 2.2) & (n[:, 2] < .75), "hair"); return q.on(s == 1, "black").out()
def z_gunarm(at, y0, g0):
    def f(p, n, s): x, y, z = back(p, [("t", at)] + PF).T; y = y - y0; u = (y - 24) * .76 - (z - 10 + g0) * .65; q = Zo(p, "suit"); q.on(u > -3.4, "leather"); q.on(u > .2, "steel"); q.on((u > 3.4) & (u < 9.5), "plate"); q.on((u > 9.5) & ((y - 24) * .65 + (z - 10 + g0) * .76 < -1.6), "black"); return q.out()
    return f
def back(p, ops):
    """placed points in the coordinates of the part's own file"""
    for o in reversed(ops):
        if o[0] == "t": p = p - np.array(o[1], float)
        elif o[0] == "r": t = math.radians(o[2]); c, d = math.cos(t), math.sin(t); p = p @ np.array({"X": ((1, 0, 0), (0, c, -d), (0, d, c)), "Y": ((c, 0, d), (0, 1, 0), (-d, 0, c)), "Z": ((c, -d, 0), (d, c, 0), (0, 0, 1))}[o[1]])
    return p
AR_, AL_ = (19.7, 8.92, 26.44), (17.75, 31.75, 22.73)
PIO = {"bike": pio("Bike_1", cut=BIKE, zones=z_trike(), weights=w_trike), "head": pio("Head_7_-_Helmeted_Closed", (24.15, 28.0, 45.0), "head", pre=HELM, zones=z_helm, tris=1.6), "arm": pio("Right_-_Ironshot_Scattergun", AR_, "arm", zones=z_gunarm(AR_, 0, 0), tris=1.5)}
TRM = {"bike": pio("Bike_2", cut=BIKE, zones=z_trike(True), weights=w_trike), "head": pio("Head_8", (21.1, 15.6, 36.4), "head", zones=z_chief, tris=1.8), "arm": pio("Left_-_Ironshot_Scattergun", AL_, "arm", zones=z_gunarm(AL_, -22.83, 3.71 - 7.42), tris=1.5),
       "array": pio("Sensor_Array", (0, -10.05, 0), zones=lambda p, n, s: Zo(p, "steel").on(s == 0, "plate").on(s == 1, "black").on((s > 4) & (s < 7), "glow").out())}


# ---------- clips of the trike: it floats, leans into everything; the donor (a bike squad) also strikes, so it rams and swings its tail
UP = 24                                                 # the free arm is sculpted with the gun raised: this many degrees bring it level
def tri(k, **q): return dict({n: ((0, 0, 0), (0, 0, 0)) for n in PADS}, **q)
def pads(f, r, l): return {"padF": ((0, 0, 0), f), "padR": ((0, 0, 0), r), "padL": ((0, 0, 0), l)}
def tri_idle(t, C): return dict(pads((2.5 * S(t, 1, .1), 1.5 * S(t, 1, .4), 0), (2 * S(t, 1, .55), 1.5 * S(t, 1, .2), 0), (2 * S(t, 1, .7), 1.5 * S(t, 1, .9), 0)), hull=((.012 * S(t, 1, .2), 0, .035 * S(t)), (.9 * S(t, 1, .1), 1.3 * S(t, 1, .3), .5 * S(t, 1, .55))), head=((0, 0, 0), (1.5 * S(t, 1, .6), 0, key(t, (0, 0), (.2, 22), (.42, 22), (.64, -24), (.82, -24), (1, 0)))), arm=((0, 0, 0), (2.5 * S(t, 1, .35) - 2.5 * S(0, 1, .35), 0, 1.5 * S(t, 1, 0))))
def tri_move(t, C): return dict(pads((-9 + 1.5 * S(t, 2, .3), 2 * S(t), 0), (-6 + 1.5 * S(t, 2, .1), 2 * S(t), 0), (-6 + 1.5 * S(t, 2, .6), 2 * S(t), 0)), hull=((.02 * S(t), 0, .022 * S(t, 2)), (3.6 + .7 * S(t, 2, .2), 2.4 * S(t), .8 * S(t, 1, .25))), head=((0, 0, 0), (-4 + 1.2 * S(t, 2, .6), 0, 1.5 * S(t))), arm=((0, 0, 0), (9 + 1.5 * S(t, 2, .45), 0, 1.5 * S(t))))
def tri_ram(t, C):
    """rears back, throws its nose into the enemy, the gun butt comes down with it"""
    return dict(pads((key(t, (0, 0), (.3, -16), (.5, 14), (1, 0)), 0, 0), (key(t, (0, 0), (.3, 10), (.5, -12), (1, 0)), 0, 0), (key(t, (0, 0), (.3, 10), (.5, -12), (1, 0)), 0, 0)),
        hull=((0, key(t, (0, 0), (.3, .34), (.5, -.75), (.64, -.68), (1, 0)), key(t, (0, 0), (.3, .3), (.5, .04), (1, 0))), (key(t, (0, 0), (.3, -13), (.5, 8), (.64, 5), (1, 0)), key(t, (0, 0), (.3, -5), (.5, 5), (1, 0)), key(t, (0, 0), (.3, 7), (.5, -6), (1, 0)))),
        head=((0, 0, 0), (key(t, (0, 0), (.3, 8), (.5, -7), (1, 0)), 0, 0)), arm=((0, 0, 0), (key(t, (0, 0), (.32, -24), (.52, 40), (.66, 36), (1, 0)), 0, key(t, (0, 0), (.32, -8), (.52, 6), (1, 0)))))
def tri_swing(t, C):
    """whips round: the tail pads sweep through whoever stands beside it, then back"""
    y = key(t, (0, 0), (.24, -20), (.56, 62), (.68, 58), (1, 0)); r = key(t, (0, 0), (.24, 9), (.5, -15), (1, 0))
    return dict(pads((0, r * .8, 0), (0, r * .9, 0), (0, r * .9, 0)), hull=((key(t, (0, 0), (.24, .1), (.56, -.22), (1, 0)), key(t, (0, 0), (.24, .12), (.56, -.3), (1, 0)), key(t, (0, 0), (.35, .17), (.6, .1), (1, 0))), (key(t, (0, 0), (.24, -4), (.5, 4), (1, 0)), r, y)), head=((0, 0, 0), (0, 0, key(t, (0, 0), (.2, 26), (.5, -26), (1, 0)))), arm=((0, 0, 0), (key(t, (0, 0), (.3, -8), (.55, UP), (1, 0)), 0, key(t, (0, 0), (.3, -10), (.55, 14), (1, 0)))))
def tri_fire(t, C):
    n = 2; e = key(t, (0, 0), (.16, 1), (.86, 1), (1, 0)); u = min(max((t - .17) / .66, 0), .9999) * n; k = max(0., 1 - (u % 1) * 2.2) if .17 < t < .84 else 0.
    return dict(pads((2 * k, 0, 0), (0, 0, 0), (0, 0, 0)), hull=((0, .045 * k, .01 * k), (-1.6 * k, 0, 0)), head=((0, 0, 0), (-2 * k, 0, 0)), arm=((0, .03 * k, 0), (UP * e - 11 * k, 0, 0)))
def tri_die(t, C):
    """the pads fail: it drops, slews, the struts fold and the pads lie flat under it, rider and gun sink"""
    f = float(ss(t, .0, .42)); g = float(ss(t, .34, .6)); h = float(ss(t, .45, .9)); b = math.sin(math.pi * min(1, max(0, (t - .42) / .15))); j = math.sin(math.pi * min(1, t / .42))
    return dict({"padF": ((0, .04 * g, .22 * g), (25 * g, 3 * g, 0)), "padR": ((-.03 * g, 0, .32 * g), (-17 * g, -8 * g, 0)), "padL": ((.08 * g, .04 * g, .28 * g), (-9 * g, 27 * g, 0))}, hull=((.1 * f, -.4 * float(ss(t, 0, .7)), .12 * j - .75 * f * f + .05 * b), (9 * j - 1 * g, -11 * j - 4 * g + 2 * b, 12 * f)), head=((0, 0, 0), (26 * h, 8 * h, 14 * h)), arm=((0, 0, 0), (40 * h - 14 * j, C.get("limp", 6) * h, C.get("limp", 6) * -1.5 * h)))
TRI = {"idle_1": (4, tri_idle, ""), "move_1": (1.5, tri_move, ""), "melee_1": (1.1, tri_ram, ""), "melee_2": (1.2, tri_swing, ""), "fire_1": (1., tri_fire, ""), "die_1": (1.6, tri_die, "fall")}
def tbones(arm): return dict({"root": (None, None), "hull": ("root", (BX, 38, 12)), "head": ("hull", (BX, 45.2, 26.8)), "arm": ("hull", arm)}, **{k: ("hull", tuple(np.array(c) + np.array(n) * h)) for k, (c, n, h) in PADS.items()})
_tri = dict(sc=.058, hover=.15, mid=(BX, 36), fine=.45, small=.5, noise=4, cage=.3, eps=.08, sink=.05, rest=(.5, .2), clips=TRI)
KITS["pioneer"] = dict(_tri, budget=27000, parts=PIO, bones=tbones((-30.06, 45.86, 24.08)))
KITS["trailmaster"] = dict(_tri, budget=29000, parts=TRM, bones=tbones((-18.26, 45.86, 24.08)), limp=-6)


# ---------- Hekaton ("Ground Citadel"): the maker's whole hull (his three print sections are the same, cut) and the loose parts, all filed standing on the tail
HX = 51.77                                              # middle of the hull
def hek(name, at=(0, 0, 0), bone="hull", zones=None, pre=(), mir=False, **k): return dict(file="hekt/" + name + ".stl", ops=list(pre) + [("t", at), ("t", (-HX, 0, 0))] + ([MIR] if mir else []) + [UF], bone=bone, zones=zones or one("plate"), **k)
HTUR, HMW = (38.15, 84.7, 63.85), (45.22, 42.46, 44.4)
def z_hhull(p, n, s):
    x, y, z = file(p).T; f = file(n); a = np.abs(x); A = np.c_[a, y, z]; q = Zo(p, "plate"); side = a > 38.5
    q.on((y < 4.6) | (a < 27.5) & (y < 24) & (z < 134) & (z > 12), "black"); q.on((a < 37) & (y < 33.6) & (z < 122) & (z > 14) & ~((z > 50) & (z < 81)), "black"); q.on((a < 30) & (y < 14) & (z > 50) & (z < 81), "black")
    q.on((a > 10) & (a < 29.5) & (y < 14) & ((np.abs(z - 126.6) < 6) | (np.abs(z - 97.9) < 6) | (np.abs(z - 31.6) < 6)), "steel"); q.on((a > 6) & (a < 16) & (y > 60) & (z > 100) & (z < 106), "black")
    for l in ([(0, 35, 152), (13, 35, 152), (25.5, 17, 140), (23, 22, 133), (23, 22, 87), (25.5, 20.5, 84)], [(0, 40, 146), (15, 40, 146), (24.5, 46.5, 137.5), (24.7, 66.5, 110), (21, 70.5, 107.4), (0, 70.5, 107.4)], [(24.5, 44, 138), (30.5, 44.5, 131), (30.5, 31, 123), (30.5, 29.5, 117)], [(0, 75, 36), (28, 75, 36), (32.5, 71, 36), (33, 62, 36)], [(15, 8, 114.6), (26, 26, 114.6)]): q.on(tube(A, l, 2.75), "black")
    R = lambda *k: side & inside(y, z, list(k)); suit = R((30, 41.5), (37.5, 43.5), (42.5, 47), (53.5, 41.5), (55, 37), (55, 19), (48, 9), (29.5, 18.6)) | R((34.5, 118.4), (46.4, 118.4), (50, 114), (50, 107.6), (38, 97.6), (34.5, 100)); q.on(suit, "suit")
    q.on(R((46, 71.6), (62.4, 71.6), (63, 55.4), (58.6, 51.6), (53.6, 51.6), (46, 59.6)), "bone"); q.on((a > 32) & (y < 36.5) & (y > 1.5) & (z > 50.5) & (z < 81.5) & (a > 33.5), "bone"); q.on((a > 41.5) & (y > 33) & (y < 47) & (z > 120.5) & (z < 131.5) & (y > 39.4), "plate")
    q.on((a > 28.5) & (y > 60.5) & (z > 82.6) & (z < 102.6), "suit"); q.on((a > 28.5) & (y > 60.5) & (z > 39) & (z < 64), "plate")
    q.on(np.linalg.norm(A - (42.4, 50.8, 91.6), axis=1) < 9.35, "steel"); q.on(np.linalg.norm(A - (24.8, 33, 136.6), axis=1) < 9.35, "steel"); q.on(side & (np.hypot(y - 46.6, z - 42.8) < 4.9) & (a > 40), "steel"); q.on((a > 20) & (a < 31) & (np.hypot(y - 30, z - 47.8) < 4.8), "steel")
    q.on((np.hypot(x + 13.62, z - 81.3) < 14.6) & (y > 71), "steel"); q.on((np.hypot(x + 13.62, z - 81.3) < 13.2) & (y > 71), "black"); q.on((x > 4.6) & (x < 23.4) & (z > 80.4) & (z < 100.8) & (y > 71.6), "suit"); q.on((np.hypot(x + 19, z - 50.9) < 7.9) & (y > 66), "bone"); q.on((np.hypot(x + 19, z - 50.9) < 6.3) & (y > 66), "black")
    q.on((np.hypot(x + 6.2, z - 59.5) < 4) & (y > 60), "black"); q.on((a < 15) & (z > 36) & (z < 44.4) & (y > 62), "black"); q.on((np.hypot(x, z - 21) < 7.6) & (y > 55), "steel"); q.on((a > 21.5) & (a < 33) & (z > 14) & (z < 34) & (y > 56), "steel")
    q.on((a > 8.6) & (a < 20.5) & (y > 34) & (z > 149.4), "steel"); q.on((a > 9.4) & (a < 19.6) & (z > 155.2), "glow"); q.on((x > 19) & (x < 32) & (y > 74.6) & (z > 101.5) & (z < 112), "steel")
    q.on((a > 44) & (a < 48) & (y > 49) & (y < 54.4) & (z > 110) & (z < 121), "steel"); q.on((x < -9) & (x > -20) & (z > 128) & (z < 141) & (y > 42), "steel"); q.on((a < 26) & (z < 24) & (y < 57) & (f[:, 2] > -.35), "black"); return q.out()
def z_hcan(p, n, s):
    """big and small dome in one piece"""
    f = file(p); q = Zo(p, "plate"); m = f[:, 0] < -7.4
    for k, c in ((~m, (5.5, 45, 116)), (m, (-14.2, 48, 120))): e = bulge(f[k], c); i = np.nonzero(k)[0]; q.on(np.isin(np.arange(len(p)), i[e < .25]), "black")
    return q.out()
def z_hdoor(k):
    def f(p, n, s): return Zo(p, k).on(s > 1, "steel").out()
    return f
def z_hbase(p, n, s):
    x, y, z = file(p).T; x, y, z = x + HX - HTUR[0], y - HTUR[1], z - HTUR[2]; a = np.abs(x); q = Zo(p, "plate"); q.on(y < -8.2, "steel"); q.on((a > 8.2) & (y > -8.4), "suit"); q.on((a > 8.2) & (np.hypot(y - 1, z - 17) < 5.2), "bone"); q.on((z < 9.6), "black"); q.on((np.hypot(x, z - 17) < 3.7) & (y > 7.6), "steel"); return q.out()
def z_hmain(p, n, s):
    x, y, z = file(p).T; x, y, z = x + HX - HMW[0], y - HMW[1], z - HMW[2]; r = np.hypot(x + 7.06, y - 42.8); q = Zo(p, "plate"); q.on(z < 50.4, "steel"); q.on((r > 5.2) & (z < 63), "black"); q.on((z > 61.6) & (z < 64), "bone"); q.on(z > 64, "steel"); q.on((r > 3.9) & (z > 64), "bone"); q.on(z > 67.8, "glow"); return q.out()
def z_htank(p, n, s):
    f = file(p); u = f - (18.3 - HX, 26.91, 91.3); q = Zo(p, "bone"); q.on((-u[:, 0] - u[:, 1]) * .7071 > 9.35, "steel"); return q.out()
def z_hwheel(c, r):
    def f(p, n, s): d = np.hypot(p[:, 1] - c[1], p[:, 2] - c[2]); q = Zo(p, "black"); q.on(d < r * .665, "steel"); q.on(d < r * .3, "bone"); return q.out()
    return f
def z_scan(p, n, s): return Zo(p, "steel").on(s == 0, "black").on((s > 24) & (s < 40), "glow").out()
WFX, WMX, WRX = (17.16, 5.12, 112.91), (17.16, 5.12, 84.2), (14.83, 6.66, 16.42)
def haxle(at, c): return np.array((0, -(c + at[2]), at[1]))
HF, HM, HR = haxle(WFX, 13.658), haxle(WMX, 13.658), haxle(WRX, 15.265)
def hwheel(frm, to, left): return ([("r", "Z", 180, tuple(frm))] if left else []) + [("t", tuple(to - frm))]
GUN = [("t", (46.0, -10.86, -36.32))]                    # the small gun's back on the slanted block of a ball mount
HEK = {"hull": hek("Whole", zones=z_hhull, tris=1.15), "canopy": hek("Front_Canopy", (30.6, 34.6, 38.3), zones=z_hcan), "canopyT": hek("Top_Canopy", (41.86, 42.3, 45.1), zones=z_dome((21.24, 69, 56.8))),
       "doorF": hek("Front_Door", (HX, 17, 131), zones=z_hdoor("suit")), "doorR": hek("Rear_Door", (31.8, 33.2, 43.8), zones=z_hdoor("suit")), "barsR": hek("Rear_Roll_Bars", (HX, 47.87, -5.6), zones=one("black")), "scanner": hek("Scanner", (32.77, 74.3, 45.17), zones=z_scan),
       "base": hek("Mean_Weapon_Base", HTUR, "gun", weights=w_turret(76.2, 77.4), zones=z_hbase, tris=1.4), "main": hek("Main_Weapon_1", HMW, "gun", zones=z_hmain, tris=1.4)}
for k_, m_ in (("R", False), ("L", True)):
    HEK["door" + k_ + "s"] = hek("Side_Door", (15, 19, 54.5), mir=m_, zones=z_hdoor("plate")); HEK["bars" + k_ + "s"] = hek("Right_Roll_Bars", (40.35, 34.54, 35.3), mir=m_, zones=one("black")); HEK["tank" + k_] = hek("Right_Fuel_Tank", (18.3, 26.91, 91.3), mir=m_, zones=z_htank)
    HEK["gunS" + k_] = hek("Side_Weapon_1", (1.63, 48.47, 95.86), pre=GUN + [("r", "Y", 33.4)], mir=m_, zones=lambda p, n, s: Zo(p, "black").out(), tris=1.3); HEK["gunN" + k_] = hek("Side_Weapon_1", (23.66, 30.68, 143.3), pre=GUN + [("r", "Y", 58)], mir=m_, zones=lambda p, n, s: Zo(p, "black").out(), tris=1.3)
HEK["wheelMR"] = hek("Right_Front_Wheel", WMX, "wheelMR", zones=z_hwheel(HM, 13.5), tris=1.35, copies={"wheel" + k: (hwheel(HM, at, k[1] == "L"), "wheel" + k) for k, at in (("ML", HM), ("FR", HF), ("FL", HF))})
HEK["wheelRR"] = hek("Right_Rear_Wheel", WRX, "wheelRR", zones=z_hwheel(HR, 15.1), tris=1.35, copies={"wheelRL": (hwheel(HR, HR, True), "wheelRL")})
def heavy_move(t, C):
    """the rear wheels are bigger: nine turns in front are eight behind, so the loop is nine turns long"""
    n = C["turns"]; q = {"hull": ((.012 * S(t, n, .1), 0, .02 * S(t, 2 * n) + .012 * S(t, 7, .3)), (.4 + .35 * S(t, 2 * n, .3) + .25 * S(t, 5, .1), .4 * S(t, n) + .25 * S(t, 4, .2), 0)), "turret": ((0, 0, 0), (0, 0, .7 * S(t, n, .4))), "gun": ((0, 0, 0), (-.4 * S(t, 2 * n, .4), 0, 0))}
    for k in C["wheels"]: q[k] = ((0, 0, 0), (360. * t * (C["back"] if k[5] == "R" else n), 0, 0))
    return q
_hb = {"root": (None, None), "hull": ("root", (0, -78, 12)), "turret": ("hull", (HTUR[0] - HX, -81.35, 74.4)), "gun": ("turret", (HTUR[0] - HX, -80.9, 85.7))}
_hb.update({"wheel" + f_ + d_: ("root", tuple(np.array((s_ * o_, 0, 0)) + at)) for f_, at, o_ in (("F", HF, 35.6), ("M", HM, 35.6), ("R", HR, 37)) for d_, s_ in (("R", -1), ("L", 1))})
KITS["hekaton"] = dict(sc=.06, hover=0, mid=(0, -78), budget=31500, fine=1.1, small=1.3, noise=2., cage=.5, sink=.03, cap=700000, wheels=WHEELS, wheelr=.86, wheelw=.55, turns=9, back=8, kick=.3, parts=HEK, bones=_hb, die=dict(up=.22, down=.43, pitch=-1.6, roll=3.4, droop=8, camber=11, turn=-20),
    clips={"idle_1": (5, car_idle, ""), "move_1": (13.5, heavy_move, ""), "fire_1": (1.2, car_beam, ""), "die_1": (1.9, car_die, "fall")})


# ---------- Hekaton with the long rail gun (the second of the kit's main weapons): its magnet hole on the hole of the mount, as the first one's
RAILK = 1.2                                             # a little larger than the print: from the game's camera the barrel is thin
RSRC, RDST = np.array((-9.59, 40.42, 53.66)), np.array((38.16, 85.29, 92.24))
def z_hrail(p, n, s):
    x, y, z = file(p).T; x, y, z = (x + HX - RDST[0]) / RAILK, (y - RDST[1]) / RAILK, (z - RDST[2]) / RAILK; q = Zo(p, "plate")
    q.on(z < 6.4, "black"); q.on((z < 6.4) & (np.abs(x) > 2.6), "steel"); q.on((y > 3.2) & (z < 16), "bone"); q.on((np.abs(x) < 2.35) & (y > -.5) & (y < 3.5) & (z > 7.5) & (z < 30.2), "glow"); q.on((np.abs(z - 31.9) < .9), "bone"); q.on(z > 33.6, "steel"); q.on(z > 35.2, "glow"); return q.out()
KITS["hekaton_rail"] = dict(KITS["hekaton"], parts=dict(HEK, main=hek("Main_Weapon_2", tuple(RDST - RAILK * RSRC), "gun", pre=[("s", RAILK)], zones=z_hrail, tris=1.6)))
