"""Fane of the Ancestors: six leaning piers round a shining memory core, on a stepped hexagon; the sign of the hold floats over it.

Stage clips (dow4-factions docs/building-doors.md): "build" in the order slab, shrine, piers, core, crown, sign, lamps; "study" lights the tall windows and
sends two rings up and down the memory core."""
from math import hypot
from common_votann import *

K = VKit("bld_librarium", seed=11)
C = T(-.04, -.12, 0)
TOP = K.hi.z


def ground():
    P = hexa(3.17)
    tiers(K, P, [(0, 0, "base"), (0, .28, "base"), (.10, .38, "base"), (.34, .38, "deep"), (.34, .46, "deep")], foot=True)
    clad(K, loops3(inset(P, .34), 0, .46), loops3(inset(P, .34), .62, .46), 3, "plate", .05, .03, .02, 0)
    P = hexa(2.62)
    tiers(K, P, [(0, .4, "base"), (0, .86, "base"), (.08, .94, "base"), (.22, .94, "deep"), (.22, 1.0, "deep")])
    for i, (M, L) in enumerate(edges(P, .68)):
        with K.at(M):
            if i in (0, 3):
                ramp(K, 1.7, .72, .32, "base", 3, below=.4)
            else:
                slits(K, L * .7, .18, 6, "cyan", "steel", d=.05)


def shrine():
    P = hexa(1.95)
    tiers(K, P, [(0, .95, "deep"), (.22, 4.7, "deep"), (.22, 4.9, "deep")])
    lo, hi = loops3(P, 0, 1.05), loops3(P, .22, 4.65)
    for i, (M, L) in enumerate(edges(P)):
        with K.at(M, T(0, 0, 1.0), rx(-3.5)):
            if i in (0, 3):
                gate(K, 1.12, 1.75, .30, "suit", t=.24, lock="cyan", shut=.12)
                with K.at(T(0, -.06, 2.72)):
                    crest(K, .80, "bone", .10, "plate")
            else:                                                # tall window with script bars
                with K.at(T(0, 0, 1.78), UP):
                    frame(K, cham(1.30, 3.1, .34), cham(.86, 2.66, .22), -.06, .26, "plate", .07)
                K.box((0, .03, 1.78), (.88, .08, 2.68), "glass", 0)
                ice(K, f"window{i}", (0, .04, 1.78), (.84, .05, 2.60), (0, -.075, 0), 3.4)
                for z in range(6):
                    K.box((0, -.09, .66 + z * .45), (.90, .12, .09), "deep", 0)
                K.box((0, -.10, 1.78), (.10, .16, 2.6), "bone", 0)
                bolts(K, [(x, -.26, z) for x in (-.54, .54) for z in (.62, 1.78, 2.94)], .06)
    q = inset(P, .22)
    tiers(K, q, [(.02, 4.50, "plate"), (-.22, 4.72, "plate"), (-.22, 4.80, "plate"), (-.12, 4.84, "plate"), (-.12, 5.20, "plate"), (-.26, 5.26, "plate"), (-.26, 5.42, "plate"), (-.06, 5.62, "plate"), (.62, 5.80, "plate"), (.70, 5.80, "deep")])
    for M, L in edges(inset(q, -.125), 4.84):
        with K.at(M):
            knot(K, L + .02, .36, d=.05, period=2.2)


def piers():
    """At the corners: heavy feet, orange backs, an inlaid line of light, leaning in under the crown."""
    for k in range(6):
        with K.at(rz(60 * k - 30)):
            with K.at(SIDE):
                K.prism([(1.9, .45), (3.42, .45), (3.42, 1.75), (3.10, 2.55), (2.86, 2.95), (2.35, 9.35), (2.05, 10.05), (1.30, 10.05), (1.30, 9.60), (1.72, 9.0), (2.05, 5.6), (1.9, 4.6)], -.34, .34, "plate", .07)
                K.prism([(2.6, 3.30), (2.95, 3.30), (2.62, 7.60), (2.3, 7.60)], -.20, .20, "suit", .03)
                K.prism([(2.6, .70), (3.52, .70), (3.52, 1.62), (3.24, 2.22), (2.6, 2.22)], -.20, .20, "steel", .03)
                for z in (5.5, 6.4, 7.3):                        # light in the inner edge and flank
                    u = 2.06 - (z - 5.6) * .10
                    K.prism([(u - .06, z - .28), (u + .24, z - .28), (u + .21, z + .28), (u - .09, z + .28)], -.37, .37, "cyan", 0)
            with K.at(T(0, -2.52, 8.35), rx(4.6)):
                K.box((0, 0, 0), (.76, .22, .52), "bone", 0)
                K.box((0, -.10, 0), (.50, .08, .30), "black", 0)
                K.box((0, -.13, 0), (.24, .08, .14), "cyan", 0)
            for s in (-1, 1):
                bolts(K, [(s * .34, -u, z) for u, z in ((2.9, .85), (2.9, 1.9), (2.10, 9.45))], .09, normal=(s, 0, 0))


def core():
    K.revolve([(1.30, 5.6, "deep"), (1.30, 5.95, "steel"), (1.05, 6.10, "steel"), (.86, 6.10, "cyan"), (.80, 8.0, "cyan"), (.86, 9.9, "cyan"), (1.05, 9.9, "steel"), (1.05, 10.1, "steel")], "steel", 12, start=15)
    for z in (6.55, 7.05, 8.95, 9.45):
        hoop(K, .78, 1.0, z - .07, z + .07, "steel", 12, 0, 15)
    for z, t, n in ((8.0, 1, "ring1"),):
        K.mover(n, (0, 0, z), turns=t, seconds=20)
        put(K, n, .56, .61, move=(0, 0, 3), new=False)
        with K.on(n), K.at(T(0, 0, z)):
            coil(K, 1.24, .17, 6, "plate", "cyan", 3, "bone", gap=14)


def scan():
    for k, z in enumerate((6.55, 9.45)):                         # they read the core while something is studied
        K.part(f"scan{k}", (0, 0, z))
        s = 1 - 2 * k
        K.key("study", f"scan{k}", *[(t, dict(move=(0, 0, s * m), size=(1.32, 1.32, 1))) for t, m in ((0, 0), (1.6, 1.9), (3.2, 0))])
        with K.on(f"scan{k}"), K.at(T(0, 0, z)):
            hoop(K, .84, .96, -.05, .05, "cyan", 12, 0, 15)


def crown():
    P = hexa(2.28)
    tiers(K, P, [(.75, 9.75, "deep"), (.10, 10.15, "plate"), (0, 10.25, "plate"), (0, 10.32, "plate"), (.10, 10.36, "plate"), (.10, 10.78, "plate"), (-.06, 10.84, "plate"), (-.06, 11.02, "plate"), (.12, 11.18, "deep"), (1.15, 11.85, "deep"), (1.2, 11.85, "deep")])
    for M, L in edges(inset(P, .095), 10.36):
        with K.at(M):
            knot(K, L + .02, .42, d=.05, period=2.2)
    clad(K, loops3(P, .10, 11.17), loops3(P, 1.12, 11.84), 2, lambda i, s: "plate" if i % 2 else "suit", .13, .04, .05, .10, bolts=.05)
    for k in range(6):
        with K.at(rz(60 * k - 30), SIDE):
            K.prism([(1.7, 10.9), (2.62, 10.9), (2.62, 11.3), (2.42, 11.75), (2.42, 12.35), (2.2, 12.55), (2.05, 12.35), (2.05, 11.7), (1.7, 11.5)], -.15, .15, "plate", .04)
            K.prism([(2.3, 11.45), (2.52, 11.45), (2.48, 12.1), (2.3, 12.1)], -.08, .08, "cyan", 0)
    K.revolve([(1.12, 11.8), (1.12, 12.0), (.86, 12.14), (.62, 12.14), (.56, 12.02), (.02, 12.02)], "steel", 6, start=0, caps=False)
    K.revolve([(.55, 12.05), (.02, 12.10)], "cyan", 6, caps=False)
    # the sign of the hold, floating
    h, m = 2.10, TOP - 1.10
    K.mover("sign", (0, 0, m), turns=1, bob=.16, seconds=20)
    put(K, "sign", .90, .935, move=(0, 0, 1.5), new=False)
    with K.on("sign"), K.at(T(0, 0, m)):
        with K.at(UP):
            hoop(K, .84, 1.10, -.15, .15, "bone", 6, .05, 90)
        for r in (0, 180):
            with K.at(rz(r)):
                for z in (.42, .10):
                    ribbon(K, [(-.52, z - .30), (0, z), (.52, z - .30)], .17, .13, "bone", y=.0)
        K.revolve([(.01, -.62), (.20, -.40), (.01, -.18)], "cyan", 4, caps=False)


for name, a in (("lamp_a", .935), ("lamp_b", .955)):
    light(K, name, a, (0, 0, 1))
one = lambda c: 0
with K.at(C):
    with lamps(K, "lamp_a"):
        ground(); count(K, "ground")
        with pieces(K, "shrine", .04, .32, sectors(6, (4.4,)), out=1.2, up=1.0, dur=.06):
            shrine(); count(K, "shrine")
    with lamps(K, "lamp_b"):
        with pieces(K, "pier", .28, .52, sectors(6, start=-30), sink=10.4, dur=.10):
            piers(); count(K, "piers")
        with pieces(K, "core", .50, .57, one, up=3, dur=.07):
            core(); count(K, "core")
        scan()
        with pieces(K, "crown", .60, .86, lambda c: (c.z > 10.9, 9) if hypot(c.x, c.y) < 1.2 else (c.z > 10.9, sectors(6)(c)[1]), out=1.2, up=1.6, dur=.06):
            crown(); count(K, "crown")
hidden(K)
K.finish(tris=(2000, 45000))
