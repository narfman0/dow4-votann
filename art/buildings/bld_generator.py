"""Core Generator: an upright reactor ring in a heavy cradle, a caged star turning in its middle.

Stage clips (dow4-factions docs/building-doors.md): "build" in the order slab, cradle, ring, star, head, lamps; "study" lights the eyes of the cradle."""
from common_votann import *

K = VKit("bld_generator", seed=15)
TOP = K.hi.z
C = T(-.137, -.02, 0)


def ground():
    P = cham(4.10, 2.90, .75)
    tiers(K, P, [(0, K.lo.z, "base"), (0, .22, "base"), (.08, .30, "base"), (.20, .30, "deep"), (.20, .36, "deep")], foot=True)
    q = inset(P, .20)
    clad(K, loops3(q, 0, .36), loops3(q, .42, .36), [3, 1, 2, 1] * 2, "plate", .05, .025, .02, 0)
    tiers(K, cham(2.9, 1.75, .45), [(0, .3, "deep"), (0, .62, "deep"), (.08, .70, "deep")])
    for a in (0, 180):
        with K.at(face(a, .875, .50)):
            slits(K, 1.5, .18, 7, d=.05)


def cradle():
    """Two cheeks that hold the ring, hot pipes and feet."""
    for s in (-1, 1):
        with K.at(rz(90 * s)):
            with K.at(SIDE):
                K.prism([(.95, .5), (1.96, .5), (1.96, 1.35), (1.72, 1.75), (1.92, 2.35), (1.92, 3.25), (1.70, 3.60), (1.30, 3.60), (1.42, 2.75), (1.30, 1.95), (.95, 1.45)], -.52, .52, "plate", .08)
                K.prism([(1.55, .75), (2.03, .75), (2.03, 1.28), (1.82, 1.60), (1.55, 1.60)], -.30, .30, "suit", .03)
                K.prism([(1.62, 2.40), (1.99, 2.40), (1.99, 3.20), (1.62, 3.20)], -.30, .30, "steel", .03)
            bolts(K, [(x, -1.93, z) for x in (-.40, .40) for z in (.75, 1.25)], .06)
            study(K, f"eye{s}", (0, -1.985, 2.80), (.40, .06, .60), (0, -.05, 0))
            for x in (-1, 1):
                pipe(K, [(x * .68, -1.55, .36), (x * .68, -1.55, 1.05), (x * .68, -1.15, 1.45), (x * .52, -1.15, 1.95), (x * .30, -1.15, 1.95)], .105, "hot", 8)
                collar(K, (x * .68, -1.55, .36), (x * .68, -1.55, 1.05), .3, .16)
                collar(K, (x * .68, -1.55, .36), (x * .68, -1.55, 1.05), .85, .15)


def reactor():
    z = 2.62
    for a in (0, 180):                                           # side plates of the ring
        with K.at(rz(a), T(0, -.33, z), UP):
            hoop(K, .93, 1.07, .00, .13, "bone", 16, .02, 11.25)
            for k in range(8):
                arcblock(K, 1.12, 1.60, .02, .13, 45 * k + 9, 45 * k + 36, "suit" if k % 2 else "plate", 2, .03)
                bolts(K, [(1.36 * cos(radians(45 * k + b)), 1.36 * sin(radians(45 * k + b)), .13) for b in (14, 31)], .05, normal=(0, 0, 1))
    with K.at(T(0, 0, z), UP):
        coil(K, 1.36, .37, 8, "plate", "glow", 3, "steel", start=0, gap=11, accent="suit")
    K.mover("star", (0, 0, z), axis=(0, 1, 0), turns=1, seconds=10)
    put(K, "star", .56, .64, move=(0, -2, 1), new=False)
    with K.on("star"), K.at(T(0, 0, z)):
        K.ball((0, 0, 0), .46, "glow", 12, 8)
        for M in radial(2):
            with K.at(M, UP):
                hoop(K, .50, .62, -.05, .05, "steel", 12, 0)
        with K.at(UP):
            hoop(K, .72, .84, -.07, .07, "steel", 16, 0)
            for M in radial(4):
                with K.at(M):
                    K.box((.68, 0, 0), (.22, .10, .10), "steel", 0)
                    K.box((.90, 0, 0), (.14, .20, .20), "bone", 0)


def head():
    with K.at(T(0, 0, 4.02)):
        with K.at(SIDE):
            K.loft([[(.62, 0, x), (.72, .20, x), (.62, .52, x), (.40, .66, x), (-.40, .66, x), (-.62, .52, x), (-.72, .20, x), (-.62, 0, x)] for x in (-.86, .86)], "plate")
        for a in (0, 180):
            with K.at(face(a, .72, .28)):
                with K.at(T(0, .03, -.04)):
                    knot(K, 1.6, .26, d=.05, period=2.2)
        for s in (-1, 1):
            K.box((s * .90, 0, .30), (.16, .90, .40), "steel", 0)
        with K.at(T(0, 0, .62)):
            K.revolve([(.34, 0), (.34, .16), (.24, .24)], "steel", 8, start=22.5)
            K.revolve([(.17, .2), (.17, .44)], "glow", 8, start=22.5)
            K.revolve([(.24, .42), (.30, .48), (.30, .58), (.18, .70), (.02, .70)], "plate", 8, start=22.5)
        for s in (-1, 1):
            with K.at(T(s * .58, 0, .60)):
                stack(K, .20, TOP - 4.62, "plate", 8, ribs=0, bands=1)


for name, a in (("lamp_a", .935), ("lamp_b", .955)):
    light(K, name, a, (0, 0, 1))
one = lambda c: 0
with K.at(C):
    with lamps(K, "lamp_a"):
        ground(); count(K, "ground")
        with pieces(K, "cradle", .05, .30, lambda c: c.x > 0, sink=3.8, dur=.12):
            cradle(); count(K, "cradle")
    with lamps(K, "lamp_b"):
        with pieces(K, "ring", .30, .58, lambda c: 1 if abs(c.y + .02) < .2 else 2 if c.y > 0 else 0, out=1.6, up=1.2, dur=.09, order=lambda c, p: (c != 1, c)):
            reactor(); count(K, "reactor")
        with pieces(K, "head", .64, .88, lambda c: 0 if c.z < 4.66 else 1 + int(c.x > -.45) + int(c.x > .2), out=.3, up=1.6, dur=.07):
            head(); count(K, "head")
hidden(K)
K.finish(tris=(2000, 15000))
