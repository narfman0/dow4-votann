"""The other Hearthkyn: legs, torso and seats of the pilot in kits.py with other arms, heads and packs.

Seats are computed, not placed by eye: all arm parts end in the same flat shoulder disc (inner faces at x -5.8 / +5.8, top of the disc at z 25.2),
all bare heads in the same neck plug, all packs in the same mounting block.
"""
import numpy as np
from kits import HK, HKJ, HEARTHKYN, KITS as BASE, ZONES, Zo, on_feet, split_arms, near
HV = "hv/"
OFF1 = np.array((-18.37, 15.3, -2.95))                  # the bare heads of the Hearthkyn set
OFF2 = OFF1 + np.array((19.92, -17.37, 24.64))          # the Salvager set's heads: same plug, other place in the file


def gun(xl, zb, low=(9, 9, 0)):
    """a two-handed weapon across the chest without the left fist: the fist lies right of the magazine (x > xl) and under the barrel (z < zb). low: x from, x to, z below which = the end of its magazine"""
    def f(p):
        x, y, z = p.T; front = y < -6.7 - .38 * np.maximum(x, 0)
        return (y < -4.6) & ((z > 19.6) | ((x > -4) & (x < xl)) | ((x >= xl) & (z > zb) & front) | ((x > 6.6) & front) | ((x > low[0]) & (x < low[1]) & (z < low[2])))
    return f


def head(kind):
    """tests in the frame of Head 1's file"""
    def f(n, p, r, W, I):
        x, y, z = (p - OFF1).T; m = np.abs(x - 18.37)
        hood = (z < 29.15) & (y > -17.7 + .4 * np.maximum(28.1 - z, 0)); q = Zo(p, "skin").on(~hood & (z < 28.3) & (y < -17.4), "hair")
        if kind == "goggles": q.on(z > 31.3, "hair").on((z > 29.2) & (z < 30.7) & (y < -18.1), "black").on((z > 29.4) & (z < 30.4) & (y < -18.9) & (m > .35), "glow")
        if kind == "crest": q.on(z > 31.8, "hair")
        if kind == "bandana": q.on(z > 30.5, "suit")
        if kind == "cap": q.on((z > 30.9) | ((y > -18.6) & (z > 29.2)), "plate").on((y < -18.1) & (z > 29.5) & (z < 31), "black").on((y < -19.5) & (z > 29.7) & (z < 30.75) & (m > .35) & (m < 1.5), "glow")
        return q.on(hood, "suit").out()
    return f


def weapon(extra):
    def f(n, p, r, W, I): x, y, z = p.T; q = Zo(p, "black"); extra(q, x, y, z, True); return q.out()
    return f


def x_blaster(q, x, y, z, m): q.on((z < 17.6) & (x < 2) & (x > -3.2), "steel").on((z < 16.6) & (z > 13.6) & (x > -1.6) & (x < 1.6) & (y < -10.4), "glow").on((z > 19.2) & (z < 22) & (x > 1.2) & (x < 7.4) & (y < -9), "plate").on((x > 9.2), "steel")
def x_rail(q, x, y, z, m): q.on((x > 6.4) & (z > 20.6) & (z < 22.8), "bone").on((x > 20.6), "steel").on((z > 23.7), "steel").on((z < 19.4) & (x < 1), "plate")
def x_ceyx(q, x, y, z, m): q.on((x > -.4) & (x < 6.2) & (z > 19.9) & (z < 23.1) & (y < -9.4), "steel").on((x > 8.8), "steel").on((z < 19) & (x < .2), "plate")


AXE, PIS = np.array((6.72, 4.7, 16.42)), np.array((-4.77, 4.7, 20.59))
JET, LUG, CRE = np.array((-1.17, 12.13, 25.6)), np.array((1.15, 17.2, 23.1)), np.array((19.03, 15.6, 32.3))


def axe_arm(n, p, r, W, I):
    x, y, z = p.T; h = W[:, I("handL")] > .5; l = p - AXE; shaft = h & (np.abs(l[:, 0] - 1 + .533 * (l[:, 2] - 5.75)) < 1.7) & (l[:, 1] < -12.1) | (l[:, 2] > 9.4)
    return Zo(p, "suit").on((z > 20.4) & (y > -2.6) & ~h, "plate").on(near(p, (11.4, -4.6, 21)) < 2.2, "plate").on(h, "leather").on(shaft & ((l[:, 2] < 4.2) | (l[:, 2] > 8.2)), "black").on(shaft & (l[:, 2] > 11.6), "bone").on(shaft & (l[:, 1] < -14.9) & (l[:, 2] > 9.4), "steel").on((l[:, 1] < -17.2) & (l[:, 2] > 9.4), "glow").out()


def pistol_arm(n, p, r, W, I):
    x, y, z = p.T; h = W[:, I("handR")] > .5; l = p - PIS; g = (l[:, 1] < -8.6) & (l[:, 2] > -.6) | (l[:, 1] < -12.6)
    return Zo(p, "suit").on((z > 20.6) & (y > -2.2) & ~h, "plate").on(near(p, (-11.0, .2, 17.7)) < 1.75, "plate").on(h & ~g, "leather").on(g, "black").on(g & (l[:, 2] > .2) & (l[:, 2] < 1.9) & (l[:, 1] < -13), "bone").out()


def jet(n, p, r, W, I):
    x, y, z = (p - JET).T; a = np.abs(x - 1.17)
    return Zo(p, "black").on((a > 5.8) & (z > -.2), "plate").on((a > 5.8) & (z < -.4), "steel").on((a > 6.2) & (z < -3.6), "glow").on((a < 5) & (z > 2.4) & (y > -7), "plate").on((y > -2.4) & (a < 3.6) & (z > -3) & (z < 3.4), "bone").on(y < -8.6, "steel").out()


def lugger(n, p, r, W, I):
    x, y, z = (p - LUG).T
    return Zo(p, "leather").on(x > 3.1, "plate").on((x > 3.1) & ((z > 5) | (np.abs(z - 1.6) < .7)), "black").on((x < 3) & (z > 4.2), "bone").on((x < 3) & (z < -3.9), "steel").on((x > 6.4) & (z < 0), "steel").out()


def crest(n, p, r, W, I): l = p - CRE; return Zo(p, "bone").on(l[:, 2] < -1.6, "black").on(l[:, 1] < -10.2, "steel").out()


def in_hand(side_, off, test):
    """what passes the test belongs to the hand, nothing else does"""
    def f(W, p, r, I, side, put):
        q = test(p - off); h, a = I(side("hand" + side_)), I(side("farm" + side_)); W[:, a] += np.where(q, 0, W[:, h]); W[~q, h] = 0; put(q, side("hand" + side_))
    return f


P = dict(HEARTHKYN); ST = dict(BASE["hearthkyn"])
H = lambda f, off: dict(file=HV + f, role="head", off=tuple(off), tris=1.7)


def make(parts, zones, **k):
    z = dict(ZONES, **zones); c = dict(ST, parts=parts, zones=lambda n, p, r, W, I: z[n](n, p, r, W, I)); c.update(k); return c


J2 = dict(HKJ, farmL=(7.8, -.4, 17.7), handL=(6.1, -6.0, 17.3), tipL=(4.0, -8.8, 17.1))
def pair(f, off, g): return split_arms(dict(file=HV + f, role="chest", off=off), g, J2)


G_BLA, G_RAI, G_CEY = gun(1.4, 18.3, (-1.2, 4.4, 15.4)), gun(1.2, 18.5), gun(.3, 18.6, (-7, -2, 16.2))
# axe in the left, pistol in the right: the sergeant's skeleton holds its weapons the same way
JW = dict(HKJ, farmL=(10.2, -.9, 19.8), handL=(9.3, -5.8, 21.5), tipL=(7.7, -8.8, 22.2), farmR=(-9.8, 2.0, 18.4), handR=(-7.8, -3.9, 18.8), tipR=(-4.7, -7.3, 18.4))
HOLD = {"L": dict(tip=(-.47, .015, .882), edge=(0, -1, .02), rtip=(-.071, -.009, .997), redge=(.203, -.979, .005), line=((8.9, -8.8, 19.9), (.6, -8.6, 35.6)), grip=(7.72, -8.8, 22.2), r=9, fist=1.7, core=1, loose=1, keep=lambda p: (p[:, 2] > 25.8) | (p[:, 1] < -7.4)),
        "R": dict(tip=(.723, -.691, .011), edge=(0, 0, 1), rtip=(.273, -.962, .024), redge=(.184, .076, .98), line=((-6, -4.2, 21), (1.8, -13.2, 21.8)), grip=(-4.4, -7.3, 20.8), r=5, fist=-1, core=0, loose=1, keep=lambda p: (p[:, 2] > 20.4) & (p[:, 1] < -3.6))}
WAR = dict(axe=dict(file=HV + "Left_Arm_-_Plasma_Axe.stl", role="armL", off=tuple(AXE), tris=1.4, weights=in_hand("L", AXE, lambda l: (l[:, 1] < -11.6) | (l[:, 2] > 9.2))), pistol=dict(file=HV + "Right_Arm_-_Gridur-Style_Handcannon.stl", role="armR", off=tuple(PIS), tris=1.2, weights=in_hand("R", PIS, lambda l: l[:, 1] < -7.9)))
WZ = dict(axe=axe_arm, pistol=pistol_arm); BODY = {k: P[k] for k in ("body", "torso")}
SGT = dict(rig="storm_sergeant", J=JW, hold=HOLD, padr=3.4, clips=["idle_1", "idle_2", "idle_5", "run_1", "run_2", "melee_1", "melee_2", "melee_3", "fire_1", "die_1", "die_2", "die_3"], clipmake=on_feet)
def m_(idle, move, fire): return dict(height=None, idle=idle, move=move, melee=["melee_1", "melee_2", "melee_3"], fire=[fire], die=["die_1", "die_3"])  # die_2 ends on the back: the thick pack holds him off the ground


ST["map"] = m_(["idle_1", "idle_2", "idle_3"], ["run_2", "run_3"], "idle_fire_hellgun"); SGT["map"] = m_(["idle_1", "idle_2", "idle_5"], ["run_1", "run_2"], "fire_1")
MOVE = dict({k: {"moveSpeed": 5.05} for k in ("hearthkyn_blaster", "hearthkyn_rail", "salvager")}, **{k: {"move": ["run_2"], "moveSpeed": 4.5} for k in ("salvager_jump", "theyn")})
MOVE["hearthkyn_rail"]["melee"] = ["melee_2", "melee_3"]       # melee_1 swings the long barrel deep into the ground
KITS = {
    "hearthkyn_blaster": make(dict(P, head=H("Head_3.stl", OFF1), **pair("Both_Arms_-_Nucleic_Blaster.stl", (-.36, 4.7, 18.81), G_BLA)), dict(head=head("bald"), gun=weapon(x_blaster)), J=J2),
    "hearthkyn_rail": make(dict(P, head=H("Head_-_Goggled.stl", OFF2), **pair("Both_Arms_-_Fusion_Rail_Rifle.stl", (-26.75, 4.7, -1.57), G_RAI)), dict(head=head("cap"), gun=weapon(x_rail)), J=J2),
    "salvager": make(dict(P, head=H("Head_-_Bandana.stl", OFF2), **pair("Both_Arms_-_Ceyx_Repeating_Rifle.stl", (12.87, 4.7, 19.30), G_CEY), pack=dict(file=HV + "Backpack_-_Gear_Lugger.stl", role="chest", off=tuple(LUG), tris=1.1)),
                     dict(head=head("bandana"), gun=weapon(x_ceyx), pack=lugger), J=J2, budget=21000),
    "salvager_jump": make(dict(BODY, head=H("Head_4.stl", OFF1), pack=dict(file=HV + "Jet_Pack.stl", role="chest", off=tuple(JET), tris=1.2), **WAR), dict(head=head("goggles"), pack=jet, **WZ), **SGT, budget=22000),
    "theyn": make(dict(BODY, head=H("Head_1.stl", OFF1), pack=P["pack"], crest=dict(file=HV + "Crest.stl", role="chest", off=tuple(CRE)), **WAR), dict(head=head("crest"), crest=crest, **WZ), **SGT, budget=23000),
}
