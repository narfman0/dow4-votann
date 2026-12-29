"""Seam Tap: drilling derrick over an open pit where the ore seam glows; the drill string turns."""
from common_votann import *

K = VKit("bld_powernode", seed=17)
TOP = K.hi.z
C = T(0, -.02, 0)


def ground():
    P = cham(6.40, 6.40, 1.9)
    # apron with a hole: outer steps, then down into the pit
    out = lambda d, z: loops3(P, d, z)
    inn = lambda a, z: loops3(octa(a), 0, z)
    K.loft([out(0, K.lo.z), out(0, .20), out(.12, .32), out(.36, .32), out(.36, .40), inn(1.75, .40)], ["base", "base", "base", "deep", "deep"], caps=(True, False))
    K.loft([inn(1.75, .38), inn(1.75, .62), inn(1.60, .74), inn(1.42, .74), inn(1.36, .60), inn(1.22, -.10), inn(.85, -.20), inn(.02, -.16)], ["plate", "plate", "steel", "steel", "hot", "glow", "white"], caps=(False, False))
    a = inset(P, .36)
    lo, hi = loops3(a, 0, .40), loops3(octa(1.86), 0, .40)
    clad(K, lo, hi, [2, 1] * 4, "plate", .06, .04, .025, 0, bolts=.05)
    for i, (M, L) in enumerate(edges(octa(1.75), .58)):
        with K.at(M):
            bolts(K, [(0, 0, 0)], .08)
    for i in range(10):                                          # broken ore in the pit
        r, t = K.rng.uniform(.55, 1.0), K.rng.uniform(0, 2 * pi)
        K.box((r * cos(t), r * sin(t), -.05), (.26, .20, .22), "black", 0, rot=rz(K.rng.uniform(0, 90)) @ rx(35))


def legs():
    for a in (45, 135, 225, 315):
        with K.at(rz(a)):
            with K.at(SIDE):
                K.prism([(1.95, .35), (3.12, .35), (3.12, .95), (2.72, 1.35), (1.42, 4.55), (1.30, 4.95), (.62, 4.95), (.78, 4.35), (2.05, 1.30)], -.30, .30, "plate", .07)
                K.prism([(2.40, 1.55), (2.66, 1.62), (1.64, 4.08), (1.36, 4.0)], -.18, .18, "suit", .03)
                K.prism([(2.4, .5), (3.18, .5), (3.18, .88), (2.86, 1.18), (2.4, 1.18)], -.17, .17, "steel", 0)
            for s in (-1, 1):
                bolts(K, [(s * .30, -u, z) for u, z in ((2.22, .72), (2.84, .72), (1.10, 4.55))], .08, normal=(s, 0, 0))
    for z, r in ((2.35, 1.78), (3.45, 1.28)):                    # cross braces
        for k in range(4):
            with K.at(face(90 * k, r * .707 + .06, z)):
                K.box((0, 0, 0), (r * 1.414 + .1, .16, .22), "steel", 0)
    for k in range(4):
        with K.at(face(90 * k, .97, 3.45)):
            K.box((0, -.06, 0), (.5, .16, .42), "plate", 0)
            K.box((0, -.15, 0), (.26, .04, .20), "glow", 0)


def string():
    """Drill string: turns in the pit."""
    K.mover("drill", (0, 0, 0), turns=4, seconds=12)
    with K.on("drill"):
        with K.at(T(0, 0, -.12)):
            drill(K, .72, 1.45, "steel", 12, 5)
        K.revolve([(.30, 1.2), (.30, 1.45), (.20, 1.55), (.20, 4.6)], "steel", 8, caps=False)
        for z in (1.9, 2.5, 3.1, 3.7):
            hoop(K, .16, .32, z, z + .14, "hot", 8)
        for s in range(8):                                       # worm that lifts the ore
            with K.at(rz(45 * s), T(.30, 0, 1.62 + .34 * s), rx(24)):
                K.box((0, 0, 0), (.24, .30, .05), "hot", 0)


def motor():
    O = octa(1.28)
    tiers(K, O, [(.35, 4.35, "deep"), (.02, 4.72, "deep"), (.02, 5.42, "deep"), (.32, 5.80, "deep"), (.40, 5.80, "deep")])
    for i, (M, L) in enumerate(edges(inset(O, .02), 4.74)):
        with K.at(M):
            if i % 2 == 0:
                with K.at(T(0, 0, .34)):
                    louvre(K, L * .92, .60, 4, "plate", "hot", .10, glow="glow")
            else:
                with K.at(T(0, 0, .34), UP):
                    cplate(K, cham(L * .92, .60, .12), .10, "suit", .04)
                with K.at(T(0, -.09, .34)):
                    crest(K, .42, "bone", .03)
    clad(K, loops3(O, .02, 5.43), loops3(O, .32, 5.80), 1, "plate", .10, .03, .04, .08, bolts=.05)
    with K.at(T(0, 0, 5.98)):
        coil(K, .74, .16, 8, "plate", "glow", 2, "bone", gap=12)
    K.revolve([(.56, 5.75), (.56, 6.15), (.42, 6.28), (.30, 6.28)], "steel", 8, start=22.5)
    with K.at(T(0, 0, 6.2)):
        K.revolve([(.30, 0), (.30, TOP - 6.62), (.40, TOP - 6.54), (.40, TOP - 6.26), (.32, TOP - 6.2), (.24, TOP - 6.2), (.20, TOP - 6.45), (.01, TOP - 6.45)], "hot", 8, start=22.5, caps=False)


def yard():
    """Ore pipes to two tanks and to the feet, control box, ingots."""
    for a in (0, 180):
        with K.at(face(a, 2.42)):
            with K.at(T(0, 0, .46)):
                drum_tank(K, .40, 1.75, "suit", 8)
            for s in (-1, 1):
                pipe(K, [(s * .55, 0, 1.2), (s * .55, 0, 1.75), (s * .55, .75, 2.5), (s * .55, 1.30, 3.9), (s * .55, 1.45, 4.5)], .10, "hot", 8)
                collar(K, (s * .55, 0, 1.2), (s * .55, 0, 1.75), .7, .16)
    for a in (90, 270):
        with K.at(face(a, 2.42)):
            if a == 90:
                with K.at(T(0, 0, .44)):
                    ingots(K, 3)
            else:
                K.box((0, 0, .85), (.95, .55, .95), "plate", .08)
                with K.at(T(0, -.27, .95)):
                    slits(K, .62, .40, 3, "cyan", "steel", d=.05)
                K.box((0, 0, 1.36), (.5, .3, .10), "steel", 0)


with K.at(C):
    ground(); count(K, "ground")
    legs(); count(K, "legs")
    string(); count(K, "string")
    motor(); count(K, "motor")
    yard(); count(K, "yard")
K.finish(tris=(2000, 15000))
