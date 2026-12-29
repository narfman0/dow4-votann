"""Einhyr Armoury: strongroom keep; a round vault door in front, the great gate at the back, suits of heavy armour in lit niches,
eight wedge buttresses and a vault lid with a turning ring on the roof."""
from common_votann import *

K = VKit("bld_hall", seed=9)
C = T(0, .10, 0)
F = cham(16.6, 14.4, 4.4)
TOP = 7.9
BAT = 1.1


def ground():
    P = cham(22.1, 19.6, 6.2)
    tiers(K, P, [(0, -1.0, "base"), (0, .25, "base"), (.22, .45, "base"), (.7, .45, "deep"), (.7, .58, "deep")], foot=True)
    q = inset(P, .7)
    clad(K, loops3(q, 0, .58), loops3(q, 1.5, .58), [5, 3, 4, 3, 5, 3, 4, 3], "plate", .08, .06, .03, 0)
    q = inset(P, 1.75)
    tiers(K, q, [(0, .5, "base"), (0, .95, "base"), (.14, 1.08, "base"), (.3, 1.08, "deep"), (.3, 1.16, "deep")])
    for i, (M, L) in enumerate(edges(P, -.02)):
        if i % 2:
            with K.at(M):
                for x in (-.27, .27):
                    with K.at(T(x * L, 0, 0)):
                        slits(K, L * .34, .28, 6, d=.08)


def keep():
    tiers(K, F, [(-.2, 1.0, "deep"), (-.2, 1.6, "deep"), (0, 1.85, "deep"), (BAT, TOP, "deep"), (BAT, TOP + .2, "deep")])
    A, B = loops3(F, 0, 1.9), loops3(F, BAT, TOP - .04)
    m = lambda t: [a.lerp(b, t) for a, b in zip(A, B)]
    n = [5, 3, 5, 3] * 2
    clad(K, m(.60), B, n, lambda i, s: "suit" if s in ((n[i] - 1) // 2,) and i % 2 else "plate", .26, .06, .10, .28, bolts=.10, skip=(0, 4))
    clad(K, A, m(.60), n, lambda i, s: None, .30, .06, .11, .28, bolts=.10, skip=(0, 4))
    for i in (2, 6):                                             # suits in the flanks
        lo, hi = m(0), m(.60)
        for s in (-1, 1):
            with K.at(face(90 if i == 2 else 270, 8.3), T(s * 1.36, 0, 1.16)):
                niche(K, 2.05, 4.3, s > 0)
    for i in (1, 3, 5, 7):
        with K.at(edges(F, 1.16)[i][0]):
            for s in (-1, 1):
                with K.at(T(s * 2.02, 0, 0)):
                    niche(K, 1.62, 4.0, (s > 0) == (i % 4 == 1))
    # cornice
    q = inset(F, BAT)
    tiers(K, q, [(.05, TOP - .12, "plate"), (-.42, TOP + .24, "plate"), (-.42, TOP + .36, "plate"), (-.24, TOP + .42, "plate"), (-.24, TOP + 1.12, "plate"), (-.52, TOP + 1.2, "plate"), (-.52, TOP + 1.5, "plate"), (-.28, TOP + 1.74, "plate"), (.8, TOP + 1.74, "deep")], cap=False)
    for M, L in edges(inset(q, -.25), TOP + .42):
        with K.at(M):
            knot(K, L + .04, .70, d=.08, period=2.2)


def niche(K, w, h, kind=0):
    """Lit cell in the wall with a suit of armour in it; back of the cell at y=+.5."""
    with K.at(T(0, 0, h / 2), UP):
        frame(K, cham(w + .55, h + .30, .55), cham(w, h, .42), -1.0, .62, "plate", .12)
    K.box((0, .30, h / 2), (w * .98, .1, h * .98), "black", 0)
    K.box((0, -.12, .22), (w * .92, .8, .44), "steel", 0)
    for s in (-1, 1):
        K.box((s * w * .43, .16, h * .50), (.10, .12, h * .66), "glow", 0)
    K.box((0, -.1, h - .17), (w * .5, .5, .10), "glow", 0)
    with K.at(T(0, -.10, .44)):
        exo(K, 1.16 if w > 1.8 else 1.0, "suit" if kind else "plate")
    bolts(K, [(s * (w / 2 + .14), -.62, z) for s in (-1, 1) for z in (.55, h * .5, h - .55)], .09)


def buttresses():
    for sx in (-1, 1):
        for sy in (-1, 1):
            for x, y in ((7.35, 5.9),):
                ang = degrees(atan2(sy * y, sx * x)) + 90
                with K.at(rz(ang)):
                    with K.at(SIDE):
                        K.prism([(6.0, .6), (11.35, .6), (11.35, 2.3), (10.6, 3.4), (9.7, 3.75), (8.75, 8.3), (8.2, 9.3), (6.0, 9.3)], -.95, .95, "plate", .14)
                        K.prism([(8.6, 4.2), (9.72, 4.2), (9.05, 7.5), (8.6, 8.0)], -1.06, 1.06, "suit", .05)
                        K.prism([(9.6, 1.0), (11.52, 1.0), (11.52, 2.15), (10.85, 3.1), (9.6, 3.1)], -.62, .62, "steel", .06)
                    for s in (-1, 1):
                        bolts(K, [(s * .95, -u, z) for u, z in ((10.9, 1.1), (10.9, 2.1), (9.0, 1.1), (9.0, 3.2))], .14, normal=(s, 0, 0))
                    with K.at(T(0, -11.35, 1.55)):
                        louvre(K, .9, .8, 4, "steel", "hot", .26, glow="glow")
                    with K.at(T(0, -7.6, 9.25)):
                        stack(K, .55, 2.5, "plate", 8, ribs=4, bands=1)


def front(a, vault):
    with K.at(face(a, 7.2)):
        with K.at(SIDE):
            K.prism([(-1.6, 1.0), (.95, 1.0), (.95, 8.1), (.2, 8.9), (-1.6, 8.9)], -3.95, 3.95, "deep", .1)
        with K.at(T(0, -.95, 1.16)):
            if vault:
                with K.at(T(0, 0, 3.05), UP):
                    cplate(K, cham(6.9, 5.9, 1.5), .22, "plate", .10)
                with K.at(T(0, -.22, 3.05)):
                    vaultdoor(K, 2.12)
                    for x in (-2.95, 2.95):
                        for z in (-1.0, 1.0):
                            bolts(K, [(x, 0, z)], .20, n=8)
            else:
                gate(K, 4.3, 4.5, .62, "suit", t=.72, shut=.28)
            for s in (-1, 1):
                x = s * 3.62
                if not vault:
                    with K.at(UP):
                        cplate(K, [(x + p, z + 1.4) for p, z in cham(.72, 2.6, .18)], .40, "plate", .08)
                    with K.at(T(x, -.06, 4.1)):
                        slits(K, .56, 2.4, 6, "glow", "steel", upright=False, d=.16)
            if vault:
                for s in (-1, 1):
                    with K.at(T(s * 2.55, -.24, 5.25)):
                        slits(K, 1.0, .42, 4, "glow", "steel", d=.08)
        cheeks(K, 3.95, -.80, 1.1, 1.2, 7.1, 2, t=.22, b=.08, c=.25, bolts=.10)
        with K.at(T(0, -1.02, 7.30)):
            knot(K, 7.7, .70, d=.09, period=2.3)
        with K.at(T(0, -.55, 8.02)):
            merlon(K, 4.0, 2.75, .55, "plate", .95, "suit")
            with K.at(T(0, -.40, 1.38)):
                crest(K, 1.85, "bone", .10)
        for s in (-1, 1):
            with K.at(T(s * 3.05, -.40, 8.02)):
                merlon(K, 1.5, 1.5, .5, "plate", .42)
        with K.at(T(0, 0, 0)):
            K.box((0, -1.35, 1.10), (6.2, 1.0, .16), "steel", 0)
            ramp(K, 5.4, .95, 1.10, "base", 5, y=1.80, below=1.0)


def roof():
    q = inset(F, BAT + .8)
    z0, z1 = TOP + 1.55, 11.0
    hi = [Vector((p.x, p.y, z1)) for p in map(Vector, octa(3.7))]
    lo = loops3(q, 0, z0)
    K.loft([lo, hi], "deep", caps=(False, True))
    clad(K, lo, hi, [3, 2, 3, 2] * 2, lambda i, s: "suit" if i % 2 else "plate", .24, .07, .10, .26, bolts=.09)
    K.revolve([(3.75, z1 - .15), (3.75, z1 + .25), (3.45, z1 + .5), (3.0, z1 + .5), (2.9, z1 + .3), (.02, z1 + .3)], "plate", 16, start=11.25, caps=False)
    for k in range(16):
        a = radians(22.5 * k)
        bolts(K, [(3.24 * cos(a), 3.24 * sin(a), z1 + .5)], .10, normal=(0, 0, 1))
    z = z1 + .72
    K.mover("lid", (0, 0, z), turns=1, seconds=30)
    with K.on("lid"), K.at(T(0, 0, z)):
        coil(K, 2.25, .32, 8, "plate", "glow", 3, "bone", gap=8, accent="suit")
        for M in radial(4, 22.5):
            with K.at(M):
                K.box((1.45, 0, 0), (1.2, .30, .26), "steel", 0)
    top = K.hi.z
    K.revolve([(1.55, z1 + .2), (1.55, z1 + .85), (1.25, z1 + 1.15), (.95, z1 + 1.15), (.85, z1 + .95), (.55, z1 + .95)], "plate", 8, start=22.5, caps=False)
    K.revolve([(.58, z1 + .9), (.58, top - .45), (.75, top - .38), (.75, top - .12), (.55, top), (.02, top)], "steel", 8, start=22.5, caps=False)
    K.revolve([(1.0, z1 + .98), (.5, z1 + 1.0)], "white", 8, start=22.5, caps=False)


with K.at(C):
    ground(); count(K, "ground")
    keep(); count(K, "keep")
    buttresses(); count(K, "buttresses")
    front(0, True); front(180, False); count(K, "fronts")
    roof(); count(K, "roof")
K.finish(tris=(2000, 45000))
