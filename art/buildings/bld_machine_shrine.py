"""Brokhyr Forge: vehicle hall with a great gate at each end, an open crucible on the roof, a crane that feeds it and two smoke stacks."""
from common_votann import *

K = VKit("bld_machine_shrine", seed=7)
C = T(0, .28, 0)
F = cham(8.3, 8.4, 1.9)


def ground():
    P = cham(10.0, 11.0, 2.5)
    tiers(K, P, [(0, K.lo.z, "base"), (0, .16, "base"), (.12, .28, "base"), (.36, .28, "deep"), (.36, .36, "deep")], foot=True)
    q = inset(P, .36)
    clad(K, loops3(q, 0, .36), loops3(q, .85, .36), [4, 2, 5, 2, 4, 2, 5, 2], "plate", .06, .035, .02, 0)
    for i, (M, L) in enumerate(edges(P, -.02)):
        if i % 2:
            with K.at(M):
                slits(K, L * .6, .18, 6, d=.05)


def hall():
    tiers(K, F, [(-.12, .3, "deep"), (-.12, .62, "deep"), (0, .76, "deep"), (.42, 4.50, "deep"), (.42, 4.6, "deep")])
    A, B = loops3(F, 0, .78), loops3(F, .42, 4.48)
    m = lambda t: [a.lerp(b, t) for a, b in zip(A, B)]
    clad(K, A, m(.34), [3, 1, 4, 1] * 2, "plate", .20, .04, .07, .16, bolts=.065, skip=(0, 4))
    clad(K, m(.34), B, [3, 1, 4, 1] * 2, lambda i, s: ("suit" if i % 2 else None if s in (1, 2) else "plate"), .16, .04, .06, .16, skip=(0, 4))
    for i in (2, 6):                                             # radiator banks and hot pipes in the flanks
        lo, hi = m(.36), m(.97)
        a, b = lo[i], lo[(i + 1) % 8]
        c, d = hi[(i + 1) % 8], hi[i]
        for s in (1, 2):
            M, _ = onquad([a.lerp(b, s / 4), a.lerp(b, (s + 1) / 4), d.lerp(c, (s + 1) / 4), d.lerp(c, s / 4)])
            with K.at(M, rx(-90)):
                louvre(K, 1.05, 2.05, 8, "plate", "hot", .20, glow="glow")
        with K.at(face(90 if i == 2 else 270, 4.24)):
            for x in (-1.62, 1.62):
                pipe(K, [(x, -.42, .36), (x, -.42, 1.7), (x * .72, -.42, 2.35), (x * .72, -.02, 3.0), (x * .72, .3, 3.0)], .15, "hot", 8)
                collar(K, (x, -.42, .36), (x, -.42, 1.7), .15, .24)
                collar(K, (x, -.42, .36), (x, -.42, 1.7), .85, .22)
    for i in (1, 3, 5, 7):
        M, L = edges(F)[i]
        with K.at(M, T(0, .14, 3.1), rx(-6.4)):
            crest(K, .95, "bone", .22)
    q = inset(F, .42)
    tiers(K, q, [(.02, 4.44, "plate"), (-.26, 4.66, "plate"), (-.26, 4.74, "plate"), (-.16, 4.78, "plate"), (-.16, 5.20, "plate"), (-.32, 5.26, "plate"), (-.32, 5.44, "plate"), (-.16, 5.58, "plate"), (.4, 5.58, "deep")], cap=False)
    for M, L in edges(inset(q, -.165), 4.78):
        with K.at(M):
            knot(K, L + .03, .42, d=.05, period=2.2)


def roof():
    q = inset(F, .42)
    lo, hi = loops3(q, .12, 5.50), loops3(q, 1.28, 6.50)
    tiers(K, q, [(.12, 5.48, "deep"), (1.28, 6.48, "deep"), (1.32, 6.52, "deep")])
    clad(K, lo, hi, [3, 1, 3, 1] * 2, lambda i, s: "suit" if (i % 2 == 0 and s == 1) else "plate", .15, .04, .06, .16, bolts=.06)
    # crucible
    with K.at(T(.35, -.55, 0)):
        K.revolve([(1.95, 6.4, "plate"), (1.95, 6.75, "plate"), (1.72, 6.95, "plate"), (1.62, 7.35, "hot"), (1.72, 7.50, "hot"), (1.72, 7.72, "hot"), (1.60, 7.82, "hot"), (1.34, 7.82, "hot"), (1.24, 7.40, "hot"), (.70, 7.36, "glow"), (.02, 7.42, "white")], "plate", 16, start=11.25, caps=False)
        for k in range(8):
            with K.at(rz(45 * k + 22.5), SIDE):
                K.prism([(1.55, 6.5), (2.12, 6.5), (2.12, 6.85), (1.92, 7.05), (1.92, 7.55), (1.66, 7.55)], -.14, .14, "steel", 0)
        for k in range(16):
            a = radians(22.5 * k + 11.25)
            bolts(K, [(1.85 * cos(a), 1.85 * sin(a), 6.83)], .06, normal=(0, 0, 1))


def gates():
    for a, r in ((180, 4.05), (0, 4.05)):
        with K.at(face(a, r)):
            with K.at(SIDE):
                K.prism([(-1.2, .3), (.36, .3), (.36, 4.35), (-.10, 4.80), (-1.2, 4.80)], -3.0, 3.0, "deep", .06)
            with K.at(T(0, -.36, .36)):
                gate(K, 3.9, 3.05, .46, "suit", t=.52, shut=.20)
                for s in (-1, 1):
                    with K.at(T(s * 2.74, 0, 0)):
                        with K.at(UP):
                            cplate(K, [(x, z + .95) for x, z in cham(.44, 1.8, .10)], .34, "plate", .06)
                            cplate(K, [(x, z + 2.85) for x, z in cham(.44, 1.9, .10)], .14, "plate", .05)
                        bolts(K, [(0, -.34, z) for z in (.25, 1.65)], .07)
                        with K.at(T(0, -.16, 2.85)):
                            slits(K, .32, 1.5, 5, "glow", "steel", upright=False, d=.08)
            cheeks(K, 3.0, -.30, .9, .45, 3.9, 2, bolts=.06)
            with K.at(T(0, -.40, 3.98)):
                knot(K, 5.0, .38, d=.06, period=2.3)
            with K.at(T(0, -.24, 4.38)):                         # sign shield
                merlon(K, 2.5, 1.55, .36, "plate", .60, "suit")
                with K.at(T(0, -.26, .78)):
                    crest(K, 1.02, "bone", .06)
            for s in (-1, 1):
                with K.at(T(s * 2.0, -.16, 4.38)):
                    merlon(K, .95, .80, .30, "plate", .26)
            K.box((0, -.62, .34), (4.8, .6, .12), "steel", 0)
            ramp(K, 4.4, .52, .36, "base", 3, y=.88, below=.9)


def yard():
    """Work at the feet of the hall: cast bars, tanks, gears."""
    for i, (a, r) in enumerate(((45, 4.95), (135, 4.9), (225, 4.9), (315, 4.95))):
        with K.at(face(a, r, .40)):
            if i % 2:
                ingots(K, 3)
            else:
                drum_tank(K, .36, 1.7)
    for a in (90, 270):                                          # gears of the bellows in the flanks
        with K.at(face(a, 4.42)):
            with K.at(T(0, .06, 1.15), UP):
                gear(K, .62, .26, "steel", 10)
            with K.at(T(.84, .10, 1.72), UP):
                gear(K, .34, .22, "hot", 8, "steel")
            with K.at(SIDE):
                for x in (-.36, .36):
                    K.prism([(-.3, .4), (.34, .4), (.34, .8), (.12, 1.35), (-.3, 1.35)], x - .07, x + .07, "plate", 0)


def stacks():
    for x, y, r, z in ((-2.75, 2.45, .78, K.hi.z), (-2.75, -.05, .62, 10.9)):
        with K.at(T(x, y, 0)):
            tiers(K, octa(r * 1.75), [(0, 4.9, "plate"), (0, 6.05, "plate"), (.18, 6.25, "plate")])
            chimney(K, r, 6.2, z, 5 if r > .7 else 4, (1, 3) if r > .7 else (2,))
            for k, (M, L) in enumerate(edges(octa(r * 1.75), 5.68)):
                if k in (5, 6, 7, 0, 4):
                    with K.at(M):
                        slits(K, L * .8, .30, 3, "glow", "steel", d=.06)
    pipe(K, [(-2.1, 2.45, 8.2), (-1.2, 2.45, 8.2), (-.55, 1.8, 7.5), (-.55, 1.1, 6.9), (-.55, .9, 6.5)], .24, "hot", 8)
    collar(K, (-2.1, 2.45, 8.2), (-1.2, 2.45, 8.2), .5, .34)
    boom(K, (-2.75, .8, 9.4), (-2.75, 1.5, 9.4), .3, "steel", 1)


def crane():
    """Slewing crane at the corner; its hook carries a glowing ingot over the crucible."""
    x, y = 2.55, 2.55
    with K.at(T(x, y, 0)):
        tiers(K, octa(1.02), [(0, 4.9, "plate"), (0, 6.3, "plate"), (.16, 6.5, "plate"), (.36, 6.5, "deep"), (.42, 8.5, "deep"), (.2, 8.7, "plate"), (.2, 8.95, "plate"), (.3, 9.05, "plate")])
        clad(K, loops3(octa(1.02), .37, 6.6), loops3(octa(1.02), .42, 8.4), 1, lambda i, s: "suit" if i % 2 else "plate", .10, .03, .04, .08)
    p, t = Vector((x, y, 9.35)), Vector((.35, -.55, 10.2))
    d = (t - p).normalized()
    ang = degrees(atan2(d.y, d.x)) - 90
    with K.at(T(*p), rz(ang)):
        K.box((0, -.10, .10), (1.25, 1.7, .55), "plate", .10)
        K.box((0, -1.30, .16), (1.05, .80, .85), "suit", .12)       # counterweight
        with K.at(SIDE):
            K.prism([(-.9, .3), (.35, .3), (.35, .85), (-.1, 1.15), (-.7, 1.15)], .10, .60, "plate", .05)
    boom(K, p + d * .5 + Vector((0, 0, .25)), t + d * .5 + Vector((0, 0, .1)), .52, "suit", 7)
    K.cyl(p + Vector((0, 0, .5)), p + Vector((0, 0, 1.9)), .11, "steel", n=6)
    pipe(K, [p + Vector((0, 0, 1.85)), t + d * .4 + Vector((0, 0, .3))], .035, "black", 4)
    pipe(K, [p + Vector((0, 0, 1.85)), p - d * 1.4 + Vector((0, 0, .5))], .035, "black", 4)
    K.mover("hook", (t.x, t.y, t.z), axis=(d.y, -d.x, 0), sway=3, bob=.12, seconds=12)
    with K.on("hook"), K.at(T(t.x, t.y, 0), rz(ang)):
        K.box((0, 0, 9.98), (.44, .34, .22), "steel", 0)
        for s in (-1, 1):
            K.box((s * .10, 0, 9.33), (.035, .035, 1.25), "black", 0)
        K.box((0, 0, 8.68), (.52, .26, .24), "steel", 0)
        for s in (-1, 1):
            with K.at(rx(90)):
                K.prism([(s * .22, 8.6), (s * .36, 8.6), (s * .46, 8.25), (s * .34, 7.98), (s * .22, 7.98), (s * .32, 8.25)], -.09, .09, "steel", 0)
        K.box((0, 0, 8.10), (.50, .90, .26), "white", .05, taper=.8)


with K.at(C):
    ground(); count(K, "ground")
    hall(); count(K, "hall")
    roof(); count(K, "roof")
    gates(); count(K, "gates")
    yard(); count(K, "yard")
    stacks(); count(K, "stacks")
    crane(); count(K, "crane")
    with K.at(T(.10, 2.35, 6.5)):
        K.mover("fan", (0, 0, 0), turns=6, seconds=12)
        fan(K, .62, 7, .22, "plate", "fan")
K.finish(tris=(2000, 45000))
