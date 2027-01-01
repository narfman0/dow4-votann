"""Brokhyr Forge: vehicle hall with a great sliding gate in front and a smaller one behind, an open crucible on the roof, a crane that feeds it and two
smoke stacks.

The gate (-y, clip "door") lets out everything up to the Hekaton (9.6 m wide, 8.4 m high, 13.2 m long), so the hall fills the place of the game's own building
(21 x 21 m). Scale in the game: M metres for one unit. The floor follows the game's own, since units stand and drive on that, not on our model: 2.5 m in
the hall, where the game lifts its tanks up, and a ramp from 7.5 m to 11.2 m from the middle. The leaves slide aside in two lengths each: the tank stands right behind them,
so they can neither swing in nor out, and they are
quicker than other gates (0.6 s), because the Hekaton drives off at once and its nose is at them half a second later.

Stage clips (dow4-factions docs/building-doors.md): "build" in the order slab, stacks, hall, walls, gatehouse, cornice, roof, crucible, crane, gate, lamps; "work" dips the
ingot into the crucible and lights the vents; "make" fills the lamp bars beside the ramp; "study" cyan."""
from common_votann import *

M_ = 1.402
m = lambda v: v / M_
K = VKit("bld_machine_shrine", seed=7, box=((-6.85, -8.05, -2.23), (6.85, 6.9, 14.4)))
F = cham(11.7, 10.9, 1.5, 0, -.1)                                # plan of the hall
TOP = 8.2                                                        # its eaves
FL = m(2.5)                                                      # floor
GW, GH, GC = m(10.2), m(8.5), 1.55                               # clear gate above the floor: width, height, shoulders
HALL = port(2 * 3.76, FL + GH + .08, GC, .1)                     # section of the hall, inside
SHELL = port(2 * 3.98, TOP + .12, GC * .9, .02)                  # and outside
Y0, Y1 = -5.5, 4.9                                               # its length
SL, BK = 3.99, 5.0                                               # slot for it in the body: to each side, back


def ground():
    P = cham(13.5, 13.0, 2.5, 0, .05)
    tiers(K, P, [(0, K.lo.z, "base"), (0, .16, "base"), (.12, .28, "base"), (.36, .28, "deep"), (.36, .36, "deep")], foot=True)
    q = inset(P, .36)
    clad(K, loops3(q, 0, .36), loops3(q, .55, .36), [7, 3, 6, 3, 5, 3, 6, 3], "plate", .06, .035, .02, 0, skip=(0,))
    for i, (M, L) in enumerate(edges(P, -.02)):
        if i % 2:
            with K.at(M):
                for x in (-.25, .25):
                    with K.at(T(x * L, 0, 0)):
                        slits(K, L * .36, .18, 5, d=.05)


def lane():
    """Floor of the hall and the ramp."""
    a, b = m(7.5), m(11.2)
    with K.at(SIDE):
        K.loft([[(b, -1.2, x), (b, .02, x), (a, FL, x), (-Y1, FL, x), (-Y1, -1.2, x)] for x in (-3.74, 3.74)], "black")
        for s in (-1, 1):                                        # kerbs of the ramp
            x = s * 3.98
            K.loft([[(b + .05, -1.2, x + e), (b + .05, .20, x + e), (a + .1, FL + .16, x + e), (a - .1, FL + .16, x + e), (a - .1, -1.2, x + e)] for e in (-.24, .24)], "plate")
    sl = degrees(atan2(FL - .02, b - a))
    n = 9
    for i in range(n):                                           # treads
        u = (i + .5) / n
        K.box((0, -(a + (b - a) * u), FL - (FL - .02) * u + .01), (7.1, .13, .05), "steel", 0, rot=rx(sl))
    for s in (-1, 1):
        for i in range(4):
            u = (i + .6) / 4.2
            K.box((s * 3.98, -(a + .1 + (b - a) * u), FL + .18 - (FL - .04) * u), (.16, .34, .05), "glow", 0, rot=rx(sl))
    for i in range(9):                                           # floor plates; the round one in the middle is the lift
        for s in (-1, 1):
            K.box((s * 1.86, -4.7 + i * 1.12, FL + .005), (3.55, 1.02, .04), "deep" if i % 2 else "black", 0)
    with K.at(T(0, 0, FL)):
        K.revolve([(3.3, .0), (3.3, .05), (3.05, .05), (3.05, .03)], "steel", 24, caps=False)
        K.revolve([(3.02, .035), (2.9, .035)], "glow", 24, caps=False)


def hall():
    """The inside: shell, ribs, lamps, a furnace mouth at the end."""
    tunnel(K, SHELL, HALL, Y0, Y1)
    K.box((0, Y1 + .02, 4.2), (7.9, .12, 8.0), "deep", 0)
    ribs_in(K, HALL, (-4.6, -2.6, -.6, 1.4, 3.4), .26, .035)
    for s in (-1, 1):
        for y in (-3.6, -1.6, .4, 2.4):
            K.box((s * 3.72, y, 5.1), (.10, 1.35, .9), "plate", 0)
            for z in (4.88, 5.32):
                K.box((s * 3.66, y, z), (.05, 1.15, .18), "white", 0)
    with K.at(T(0, Y1 - .04, FL)):
        gate(K, 3.6, 3.3, .22, "suit", t=.40)
        for s in (-1, 1):
            with K.at(T(s * 2.9, -.03, 2.0)):
                louvre(K, .95, 2.6, 7, "steel", "deep", .08, glow="glow")


def body():
    slotted(K, F, [(-.12, .3, "deep"), (-.12, .62, "deep"), (0, .76, "deep"), (.42, TOP - .1, "deep"), (.42, TOP, "deep")], SL, BK)


def walls():
    A, B = loops3(F, 0, .78), loops3(F, .42, TOP - .12)
    q = lambda t: [a.lerp(b, t) for a, b in zip(A, B)]
    n = [5, 1, 5, 1, 4, 1, 5, 1]
    clad(K, A, q(.26), n, "plate", .22, .04, .08, .18, bolts=.07, skip=(0,))
    clad(K, q(.26), q(.80), n, lambda i, s: "suit" if i % 2 else None if s in (1, 2, 3) else "plate", .17, .04, .07, .18, skip=(0,))
    clad(K, q(.80), B, n, lambda i, s: "plate", .19, .04, .07, .14, bolts=.06, skip=(0,))
    for i in (2, 6):                                             # radiator banks and hot pipes in the flanks
        lo, hi = q(.27), q(.79)
        a, b, c, d = lo[i], lo[(i + 1) % 8], hi[(i + 1) % 8], hi[i]
        for s in (1, 2, 3):
            M, _ = onquad([a.lerp(b, s / 5), a.lerp(b, (s + 1) / 5), d.lerp(c, (s + 1) / 5), d.lerp(c, s / 5)])
            with K.at(M, rx(-90)):
                louvre(K, 1.38, 3.3, 10, "plate", "hot", .20)
                forge_pane(K, f"vent{i}{s}", (0, .08, 0), (.84, .05, 2.7), (0, -.10, 0), s)
        with K.at(face(90 if i == 2 else 270, 5.94)):
            for x in (-2.55, 2.55):
                pipe(K, [(x, -.40, .36), (x, -.40, 2.2), (x * .88, -.40, 3.0), (x * .88, -.02, 4.2), (x * .88, .4, 4.2)], .18, "hot", 8)
                collar(K, (x, -.40, .36), (x, -.40, 2.2), .15, .28)
                collar(K, (x, -.40, .36), (x, -.40, 2.2), .85, .26)
    for i in (3, 5):
        M, L = edges(F)[i]
        with K.at(M, T(0, .18, 4.6), rx(-3.3)):
            crest(K, 1.15, "bone", .24)


def cornice():
    q = inset(F, .42)
    with K.at(T(0, 0, TOP - 4.6)):
        slotted(K, q, [(.02, 4.44, "plate"), (-.26, 4.66, "plate"), (-.26, 4.74, "plate"), (-.16, 4.78, "plate"), (-.16, 5.20, "plate"), (-.32, 5.26, "plate"), (-.32, 5.44, "plate"), (-.16, 5.58, "plate"), (.4, 5.58, "deep")], SL, -4.6, cap=False)
        for i, (M, L) in enumerate(edges(inset(q, -.165), 4.78)):
            if i:
                with K.at(M):
                    knot(K, L + .03, .42, d=.05, period=2.2)


def roof():
    q = inset(F, .42)
    z0, z1 = TOP + .90, TOP + 1.95
    lo, hi = loops3(q, .12, z0), loops3(q, 1.75, z1)
    tiers(K, q, [(.12, z0 - .6, "deep"), (.12, z0 - .02, "deep"), (1.75, z1 - .02, "deep"), (1.79, z1 + .02, "deep")])
    clad(K, lo, hi, [5, 1, 5, 1] * 2, lambda i, s: "suit" if (i % 2 == 0 and s == 2) else "plate", .15, .04, .06, .16, bolts=.06)
    for s in (-1, 1):                                            # skylights
        for y in (-2.0, 1.4) if s > 0 else (-2.3,):
            with K.at(T(s * 2.95, y, z1 + .05), rx(-90)):
                slits(K, 1.0, 1.7, 5, "glass", "steel", upright=False, d=.12)
                forge_pane(K, f"sky{s}{y}", (0, .08, 0), (.92, .05, 1.54), (0, -.095, 0), s > 0)


CR = Vector((.35, -.75, 0))                                      # crucible


def crucible():
    dz = TOP + 1.95 - 6.5
    with K.at(T(CR.x, CR.y, dz), scale(1.0)):
        P = [(2.35, 6.4, "plate"), (2.35, 6.75, "plate"), (2.10, 6.95, "plate"), (2.0, 7.35, "hot"), (2.10, 7.50, "hot"), (2.10, 7.72, "hot"), (1.98, 7.82, "hot"), (1.70, 7.82, "hot"), (1.58, 7.40, "hot"), (.95, 7.36, "glow"), (.02, 7.42, "white")]
        K.revolve(P, "plate", 16, start=11.25, caps=False)
        for k in range(8):
            with K.at(rz(45 * k + 22.5), SIDE):
                K.prism([(1.95, 6.5), (2.55, 6.5), (2.55, 6.85), (2.32, 7.05), (2.32, 7.55), (2.04, 7.55)], -.16, .16, "steel", 0)
        for k in range(16):
            a = radians(22.5 * k + 11.25)
            bolts(K, [(2.23 * cos(a), 2.23 * sin(a), 6.83)], .07, normal=(0, 0, 1))
        K.part("melt", (0, 0, 7.0))                              # the melt boils up while something is made
        K.key("work", "melt", *[(t, dict(move=(0, 0, z))) for t, z in ((0, .22), (1, .30), (2, .24), (3, .42), (4, .22))])
        with K.on("melt"):
            K.revolve([(1.52, 7.20), (1.2, 7.26), (.6, 7.22), (.02, 7.28)], "glow", 16, start=11.25, caps=False)
        K.part("melt2", (0, 0, 7.0))
        K.key("study", "melt2", (0, dict(move=(0, 0, .26), size=(.5, .5, 1))), (1.7, dict(move=(0, 0, .26))), (3.4, dict(move=(0, 0, .26), size=(.5, .5, 1))))
        with K.on("melt2"):
            K.revolve([(1.50, 7.17), (1.2, 7.22), (.02, 7.22)], "cyan", 16, start=11.25, caps=False)


def gatehouse():
    """The front: armoured block round the gate, from y = -5.05 to -5.95, in which the leaves disappear."""
    with K.at(face(0, 5.95)):
        W, H = 5.62, TOP + .62
        with K.at(UP):
            frame(K, [(-W, .2), (W, .2), (W, H - 1.3), (W - 1.3, H), (-W + 1.3, H), (-W, H - 1.3)], port(GW, FL + GH, GC, .2), -.90, 0, "deep", 0)
        with K.at(T(0, 0, FL)):
            gate(K, GW, GH, .34, None, c=GC, t=.66)
        for s in (-1, 1):
            x = s * 4.94
            with K.at(UP):
                cplate(K, [(x + p, z + 1.35) for p, z in cham(1.0, 1.9, .14)], .44, "plate", .08)
                cplate(K, [(x + p, z + 5.9) for p, z in cham(1.0, 1.9, .14)], .30, "plate", .07)
            bolts(K, [(x + e, -.44, z) for e in (-.32, .32) for z in (.62, 2.08)], .08)
            with K.at(T(x, -.06, 3.63)):
                slits(K, .84, 2.35, 6, "glow", "steel", upright=False, d=.12)
            with K.at(T(s * W, .45, 0), rz(s * 90)):             # cheeks
                with K.at(UP):
                    for z, h, c in ((2.0, 2.9, "plate"), (5.3, 3.3, "suit")):
                        cplate(K, [(p, q + z) for p, q in cham(.80, h, .14)], .14, c, .05)
        with K.at(T(0, -.06, FL + GH + .66)):
            knot(K, 8.3, .46, d=.07, period=2.3)
        for s in (-1, 1):
            with K.at(T(s * 3.05, .34, H - .05)):
                merlon(K, 1.35, 1.05, .40, "plate", .34)


def shield():
    with K.at(face(0, 5.95), T(0, .30, TOP + .45)):
        merlon(K, 3.5, 2.1, .46, "plate", .80, "suit")
        with K.at(T(0, -.33, 1.06)):
            crest(K, 1.42, "bone", .08)


def leaves():
    """Two lengths on each side; the inner one slides over the outer one into the block."""
    H = FL + GH
    for s, side in ((-1, "l"), (1, "r")):
        for k, (a, b, y, way) in enumerate(((.006, 1.86, -5.72, 3.72), (1.80, 3.66, -5.49, 1.90))):
            name = f"gate{side}{k}"
            K.door(name, (s * (a + b) / 2, y, FL), move=(s * way, 0, 0), seconds=.6)
            put(K, name, .885 + .015 * k, .925 + .015 * k, move=(0, 0, 0), new=False)
            f = lambda P: [(s * x, z) for x, z in P][::s]
            top = [(b, H), (a, H)] if not k else [(b, H - GC + .04), (GW / 2 - GC + .02, H), (a, H)]
            with K.on(name), K.at(T(0, y, 0), UP):
                K.prism(f([(a, FL + .02), (b, FL + .02)] + top), -.10, .06, "deep", 0)
                g, L = .05, b - .05
                e = a + g
                cplate(K, f([(e, FL + .06), (L, FL + .06), (L, FL + 1.35), (e, FL + 1.35)]), .17, "plate", .06)
                cplate(K, f([(e, FL + 1.45), (L, FL + 1.45), (L, FL + (2.6 if k else 3.3)), (e, FL + (3.3 if k else 4.0))]), .14, "suit", .05)
                if not k:
                    cplate(K, f([(e, FL + 4.12), (L, FL + 3.42), (L, H - .06), (e, H - .06)]), .14, "suit", .05)
                else:
                    cplate(K, f([(e, FL + 3.42), (L, FL + 2.72), (L, H - GC - .02), (GW / 2 - GC - .04, H - .07), (e, H - .07)]), .14, "suit", .05)
                K_bolts(K, [(s * x, z, .17) for x in (e + .18, L - .18) for z in (FL + .26, FL + 1.15)], .08, "steel", (0, 0, 1))
            with K.on(name):
                K.box((s * (a + b) / 2, y - .20, FL + .70), (1.1, .07, .22), "glow", 0)
    with K.on("gater0"), K.at(T(0, -5.82, FL + 3.0), UP):         # lock
        r = .78
        K.revolve([(r * 1.15, 0), (r * 1.15, .16), (r, .24), (r * .78, .24), (r * .72, .14)], "steel", 8, start=22.5, caps=False)
        K.revolve([(r * .75, .15), (r * .30, .155)], "glow", 8, start=22.5, caps=False)
        K.revolve([(r * .36, .1), (r * .36, .25), (r * .22, .29)], "steel", 8, start=22.5)
        for M in radial(4, 45):
            with K.at(M):
                K.box((r * .55, 0, .19), (r * .55, r * .16, .07), "steel", 0)


def rear():
    with K.at(face(180, 5.35)):
        with K.at(SIDE):
            K.prism([(-1.0, .3), (.40, .3), (.40, 5.6), (-.10, 6.1), (-1.0, 6.1)], -3.3, 3.3, "deep", .06)
        with K.at(T(0, -.40, .36)):
            gate(K, 4.4, 3.9, .46, "suit", t=.56, shut=.20)
            for s in (-1, 1):
                with K.at(T(s * 3.02, 0, 0)):
                    with K.at(UP):
                        cplate(K, [(x, z + 1.15) for x, z in cham(.46, 2.1, .10)], .34, "plate", .06)
                    with K.at(T(0, -.06, 3.4)):
                        slits(K, .36, 1.9, 5, "glow", "steel", upright=False, d=.08)
        cheeks(K, 3.3, -.34, .9, .45, 5.1, 2, bolts=.06)
        with K.at(T(0, -.44, 5.0)):
            knot(K, 5.6, .42, d=.06, period=2.3)
        with K.at(T(0, -.28, 5.45)):
            merlon(K, 2.7, 1.75, .38, "plate", .62, "suit")
            with K.at(T(0, -.27, .88)):
                crest(K, 1.15, "bone", .06)
        ramp(K, 4.8, .62, .36, "base", 3, y=.80, below=.9)


def yard():
    """Work at the feet of the hall: cast bars, tanks, gears."""
    for i, (a, r) in enumerate(((47, 6.95), (135, 7.1), (225, 7.1), (313, 6.95))):
        with K.at(face(a, r, .40)):
            if i % 2:
                ingots(K, 3)
            else:
                drum_tank(K, .36, 1.7)
    for a in (90, 270):                                          # gears of the bellows in the flanks
        for k, (x, z, r, t) in enumerate(((-.45, 1.25, .74, 1), (.62, 1.85, .42, -2))):
            with K.at(face(a, 6.22), T(x, .02 - .04 * k, z), UP):
                K.mover(f"gear{a}{k}", (0, 0, 0), axis=(0, 0, 1), turns=t, seconds=12)
                with K.on(f"gear{a}{k}"):
                    gear(K, r, .24, "hot" if k else "steel", 8 if k else 10, "steel" if k else "suit")
        with K.at(face(a, 6.22), SIDE):
            for x in (-.85, -.05):
                K.prism([(-.3, .4), (.34, .4), (.34, .8), (.12, 1.45), (-.3, 1.45)], x - .07, x + .07, "plate", 0)


def stack_(x, y, r, z):
    with K.at(T(x, y, 0)):
        tiers(K, octa(r * 1.75), [(0, TOP + .2, "plate"), (0, TOP + 1.6, "plate"), (.18, TOP + 1.8, "plate")])
        K.revolve([(r * 1.2, .5), (r * 1.2, TOP + .25)], "deep", 8, start=22.5, caps=False)
        chimney(K, r, TOP + 1.75, z, 4 if r > .8 else 3, (1, 3) if r > .8 else (1,))
        for k, (M, L) in enumerate(edges(octa(r * 1.75), TOP + 1.22)):
            with K.at(M):
                slits(K, L * .8, .34, 3, "glow", "steel", d=.06)


def crane():
    """Slewing crane at the corner; its hook carries a glowing ingot over the crucible and dips it in while something is made."""
    x, y, dz = 3.55, 3.25, TOP + 1.95 - 6.5
    with K.at(T(x, y, dz)):
        tiers(K, octa(1.02), [(0, 4.9, "plate"), (0, 6.3, "plate"), (.16, 6.5, "plate"), (.36, 6.5, "deep"), (.42, 8.2, "deep"), (.2, 8.4, "plate"), (.2, 8.65, "plate"), (.3, 8.75, "plate")])
        clad(K, loops3(octa(1.02), .37, 6.6), loops3(octa(1.02), .42, 8.1), 1, lambda i, s: "suit" if i % 2 else "plate", .10, .03, .04, .08)
    p, t = Vector((x, y, dz + 9.05)), Vector((CR.x, CR.y, dz + 9.75))
    d = (t - p).normalized()
    ang = degrees(atan2(d.y, d.x)) - 90
    with K.at(T(*p), rz(ang)):
        K.box((0, -.10, .10), (1.25, 1.7, .55), "plate", .10)
        K.box((0, -1.30, .16), (1.05, .80, .85), "suit", .12)     # counterweight
        with K.at(SIDE):
            K.prism([(-.9, .3), (.35, .3), (.35, .85), (-.1, 1.15), (-.7, 1.15)], .10, .60, "plate", .05)
    boom(K, p + d * .5 + Vector((0, 0, .25)), t + d * .5 + Vector((0, 0, .1)), .52, "suit", 8)
    top = p + Vector((0, 0, 1.15))
    K.cyl(p + Vector((0, 0, .5)), top, .11, "steel", n=6)
    pipe(K, [top, t + d * .4 + Vector((0, 0, .3))], .035, "black", 4)
    pipe(K, [top, p - d * 1.4 + Vector((0, 0, .5))], .035, "black", 4)
    K.mover("hook", (t.x, t.y, t.z), axis=(d.y, -d.x, 0), sway=3, bob=.12, seconds=12)
    put(K, "hook", .875, .91, move=(0, 0, 1.5), new=False)
    K.key("work", "hook", (0, {}), (1.1, dict(move=(0, 0, -.62))), (2.2, dict(move=(0, 0, -.62))), (3.2, {}), (4, {}))
    with K.on("hook"), K.at(T(t.x, t.y, t.z - 10.2), rz(ang)):
        K.box((0, 0, 9.98), (.44, .34, .22), "steel", 0)
        for s in (-1, 1):
            K.box((s * .10, 0, 9.45), (.035, .035, 2.05), "black", 0)
        K.box((0, 0, 8.68), (.52, .26, .24), "steel", 0)
        for s in (-1, 1):
            with K.at(rx(90)):
                K.prism([(s * .22, 8.6), (s * .36, 8.6), (s * .46, 8.25), (s * .34, 7.98), (s * .22, 7.98), (s * .32, 8.25)], -.09, .09, "steel", 0)
        K.box((0, 0, 8.10), (.50, .90, .26), "white", .05, taper=.8)


for name, a in (("lamp_hall", .945), ("lamp_wall", .955), ("lamp_gate", .965), ("lamp_stack", .935)):
    light(K, name, a, (0, 0, 2))
with lamps(K, "lamp_hall"):
    ground(); count(K, "ground")
    with pieces(K, "lane", .14, .22, lambda c: 0, sink=3.4, dur=.08):
        lane(); count(K, "lane")
with lamps(K, "lamp_stack"):
    for i, (x, y, r, z) in enumerate(((-3.55, 2.9, .92, K.hi.z), (-3.75, -.35, .72, 13.0))):
        with pieces(K, f"stack{i}", .02 + .07 * i, .14 + .07 * i, lambda c: 0, sink=K.hi.z + .3, dur=.12):
            stack_(x, y, r, z)
    count(K, "stacks")
with lamps(K, "lamp_hall"), pieces(K, "hall", .20, .30, lambda c: 0, sink=9, dur=.10):
    hall(); count(K, "hall")
with lamps(K, "lamp_wall"):
    with pieces(K, "body", .26, .36, lambda c: 0, sink=9, dur=.10):
        body()
    with pieces(K, "wall", .36, .56, sectors(8, (2.7, 6.6)), out=2.2, up=1.0):
        walls(); count(K, "walls")
    with pieces(K, "rear", .54, .60, lambda c: 0, out=2.5, up=1, dur=.06):
        rear(); count(K, "rear")
    with pieces(K, "yard", .86, .93, sectors(8), out=1.0, up=1.5):
        yard()
with lamps(K, "lamp_gate"):
    with pieces(K, "front", .56, .66, lambda c: (c.z > 4.2, c.x > 0) if abs(c.x) > 4.3 else 9, out=2.5, up=1, dur=.06, order=lambda c, p: (c != 9, str(c))):
        gatehouse(); count(K, "gatehouse")
    with pieces(K, "shield", .89, .93, lambda c: 0, out=.5, up=2.2, dur=.04):
        shield()
with pieces(K, "cornice", .62, .70, sectors(4), out=1, up=1.8):
    cornice(); count(K, "cornice")
with pieces(K, "roof", .68, .80, sectors(8), out=1, up=2.0):
    roof(); count(K, "roof")
with lamps(K, "lamp_stack"), pieces(K, "crucible", .80, .84, lambda c: 0, up=2.6, dur=.04):
    crucible(); count(K, "crucible")
with pieces(K, "crane", .84, .89, lambda c: c.z > 11.8, out=0, up=2.6, dur=.03):
    crane(); count(K, "crane")
leaves(); count(K, "leaves")
with pieces(K, "pipes", .84, .87, lambda c: 0, out=.5, up=2, dur=.03), K.at(T(-.1, 3.0, TOP + 2.0)):
    K.mover("fan", (0, 0, 0), turns=6, seconds=12)
    put(K, "fan", .84, .87, move=(0, 0, 2), new=False)
    fan(K, .78, 7, .22, "plate", "fan")
for s, side in ((-1, "l"), (1, "r")):                            # progress
    with pieces(K, "desk" + side, .90, .94, lambda c: 0, out=1, up=1.5, dur=.04), K.at(T(s * 4.95, -5.85, 0)):
        desk(K, "bar" + side, w=.95, lo=.2, hi=2.2, d=1.15)
count(K, "desks")
hidden(K)
K.finish(tris=(2000, 45000))
