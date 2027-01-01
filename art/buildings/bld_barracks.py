"""Hearthkyn Muster Hall: low armoured hall; a ribbed nave runs from gate to gate, barrack cells under hatches on both sides.

The front gate (-y) opens (clip "door"): behind it the nave is hollow back to y = 3, past the place where the game lets new units start (0.6 behind
the middle, 1.2 to each side), and high enough for a 4.4 m walker. Scale in the game 1.61. The floor follows the one the game's own barracks
have there, since units walk on that: 0.37 m in the hall, level ground from the gate on.

Stage clips (dow4-factions docs/building-doors.md, "Construction and work"): "build" puts it up piece by piece in the order slab, towers, ribs, walls, roof plates,
lamps, sign over the gate; "make" fills the lamp bars beside the gate; "work" lifts bright panes into the skylights, "study" cyan ones that pulse. In the finished,
idle building every pane lies under its dark glass."""
from common_votann import *

K = VKit("bld_barracks", seed=3)
C = T(.11, .05, 0)
SEC = [(-3.2, .3), (3.2, .3), (3.2, 2.30), (2.05, 3.42), (-2.05, 3.42), (-3.2, 2.30)]     # section of the nave
YE = 5.85                                                        # its end walls
BACK, GW, GH, GC = 3.0, 4.7, 3.0, .5                             # hall: back wall; clear gate: width, height, shoulders
IN = [(-2.85, .03), (2.85, .03), (2.85, 2.16), (1.90, 3.13), (-1.90, 3.13), (-2.85, 2.16)]       # section of the hall


BT = 12.0                                                        # seconds of the clip "build"; times below are shares of the construction
NO = .001


def rise(name, a, b, depth, pivot=(0, 0, 0)):
    """Comes up out of the ground."""
    K.part(name, pivot)
    K.key("build", name, (0, dict(move=(0, 0, -depth))), (a * BT, dict(move=(0, 0, -depth))), (b * BT, {}))
    return K.on(name)


def put(name, a, b, pivot, move=(0, 0, 2.0), turn=0, axis=(0, 1, 0), new=True):
    """Appears beside its place and is set down."""
    if new:
        K.part(name, pivot)
    K.key("build", name, (0, dict(move=move, size=NO)), (a * BT, dict(move=move, size=NO)), (a * BT + .14, dict(move=move, turn=turn, axis=axis)), (b * BT, {}))
    return K.on(name)


def light(name, a, pivot):
    """Is there from one moment to the next."""
    K.part(name, pivot)
    K.key("build", name, (0, dict(size=NO)), (a * BT, dict(size=NO)), (a * BT + .05, {}))


LIT = {"glow", "white", "cyan"}
_emit, _lamp = K.emit, [None]


def emit(verts, faces, mat, smooth=True):
    """What shines hangs on the lamp group of the moment (lamps()), so that it can come on last; the lock stays on its door leaf."""
    if _lamp[0] and ({mat} if isinstance(mat, str) else set(mat)) <= LIT and not K.bones[K._bone].startswith("gate"):
        with K.on(_lamp[0]):
            return _emit(verts, faces, mat, smooth)
    return _emit(verts, faces, mat, smooth)


K.emit = emit


@contextmanager
def lamps(name):
    _lamp[0], old = name, _lamp[0]
    yield
    _lamp[0] = old


def notched(poly, d, z, x):
    """loops3 of an eight-cornered plan with a slot for the hall cut in from its front, x to each side."""
    L = loops3(poly, d, z)
    y = L[0].y
    return [L[0]] + [Vector(p) for p in ((-x, y, z), (-x, BACK + .2, z), (x, BACK + .2, z), (x, y, z))] + L[1:]


def slotted(poly, steps, x, cap=True, foot=False):
    K.loft([notched(poly, d, z, x) for d, z, *_ in steps], [s[2] for s in steps[1:]], caps=(foot, cap))


def beside(lo, hi, x, mat, *a, **k):
    """One plate on each side of the slot, on the front field of a ring."""
    for s in (0, 1):
        p, q, r, t = lo[0], lo[1], hi[1], hi[0]
        u = (p.x + x) / (p.x - q.x) if s == 0 else 1 - (p.x + x) / (p.x - q.x)
        u = abs(u)
        f, g = (0, u) if s == 0 else (u, 1)
        slab(K, [p.lerp(q, f), p.lerp(q, g), t.lerp(r, g), t.lerp(r, f)], mat, *a, **k)


def ground():
    P = cham(15.66, 14.02, 3.5)
    slotted(P, [(0, .015, "base"), (0, .24, "base"), (.12, .34, "base"), (.34, .34, "deep"), (.34, .42, "deep")], 2.95, foot=True)
    q = inset(P, .34)
    lo, hi = loops3(q, 0, .42), loops3(q, 1.0, .42)
    clad(K, lo, hi, [6, 2, 5, 2, 6, 2, 5, 2], "plate", .045, .03, .02, 0, skip=(0,))
    beside(lo, hi, 3.0, "plate", .045, .03, .02, 0)
    for i, (M, L) in enumerate(edges(P, .17)):
        if i % 2:
            with K.at(M):
                for x in (-1.3, 1.3):
                    with K.at(T(x, 0, 0)):
                        slits(K, 1.1, .16, 5, d=.05)


def body():
    P = cham(13.5, 11.1, 2.7)
    with rise("core", .35, .43, 2.5):
        slotted(P, [(0, .3, "deep"), (0, .55, "deep"), (.50, 2.28, "deep"), (.50, 2.36, "deep"), (.95, 2.36, "deep"), (.95, 2.20, "deep")], 3.02)
    lo, hi = loops3(P, 0, .56), loops3(P, .50, 2.26)
    m1 = [a.lerp(b, .40) for a, b in zip(lo, hi)]
    W = []                                                       # a wall is set down in two halves, lower and upper, side after side
    for i, (M, L) in enumerate(edges(P)):
        o = M.translation
        n = Vector((o.x, o.y, 0)).normalized()
        k = [4, 3, 2, 1, 0, 7, 6, 5].index(i)                    # from the back to the gate
        for h in (0, 1):
            a = .40 + k * .022 + h * .035
            put(f"wall{i}{h}", a, a + .05, (o.x, o.y, .9 + h * .9), (n.x * 1.6, n.y * 1.6, 1.0))
            W.append(f"wall{i}{h}")
    for i in range(1, 8):
        with K.on(f"wall{i}0"):
            clad(K, lo, m1, [6, 3, 5, 3, 6, 3, 5, 3], "plate", .15, .035, .06, .10, bolts=.045, skip=[j for j in range(8) if j != i])
    with K.on("wall00"):
        beside(lo, m1, 3.22, "plate", .15, .035, .06, .10)
    with K.on("wall01"):
        beside(m1, hi, 3.22, "plate", .13, .035, .05, .12)
    for i, (M, L) in enumerate(edges(P)):                        # upper storey: windows between plates
        if i == 0:
            continue
        with K.on(f"wall{i}1"):
            upper(P, m1, hi, i, L)


def upper(P, m1, hi, i, L):
    if True:
        a = [m1[i], m1[(i + 1) % 8], hi[(i + 1) % 8], hi[i]]
        n = [6, 3, 5, 3][i % 4]
        for s in range(n):
            u, v = s / n, (s + 1) / n
            q = [a[0].lerp(a[1], u), a[0].lerp(a[1], v), a[3].lerp(a[2], v), a[3].lerp(a[2], u)]
            if s % 2 == 0:
                slab(K, q, "plate", .13, .035, .05, .12)
            else:
                m, p = onquad(q)
                with K.at(m, rx(-90)):
                    slits(K, L / n * .86, .62, 4, "glow", "plate", d=.11)


def cornice():
    P = cham(13.5, 11.1, 2.7)
    q = inset(P, .44)
    slotted(q, [(.06, 2.24, "plate"), (-.10, 2.34, "plate"), (-.10, 2.52, "plate"), (.02, 2.62, "plate"), (.34, 2.62, "plate"), (.44, 2.52, "plate")], 3.02, cap=False)
    slotted(q, [(.40, 2.4, "deep"), (.42, 2.50, "deep")], 3.02)
    for i, (M, L) in enumerate(edges(inset(q, -.10), 2.345)):
        if i % 2:
            with K.at(M):
                knot(K, L * .96, .17, d=.03, period=2.4)


RIB = ((0, -.24), (.7, -.24), (1, -.17), (1, .17), (.7, .24), (0, .24), (0, -.24))      # a rib's section: how far out from the nave, along it


def nave():
    with rise("shell", .33, .42, 3.7):
        K.loft([[(x, y, z) for x, z in SEC] for y in (BACK, YE)], "deep")
        with K.at(T(0, BACK + .01, 0), UP):                      # the hall: a thick shell, open to the front
            frame(K, [(x, z if z > 1 else .02) for x, z in SEC], IN, 0, YE + BACK - .13, "deep", 0)
    Y = [-5.55, -3.45, -1.55, 1.55, 3.45, 5.55]
    for j, y in enumerate(Y):                                    # ribs, from the back to the gate
        with rise(f"rib{j}", .17 + (5 - j) * .024, .23 + (5 - j) * .024, 4.0):
            with K.at(T(0, y, 0), UP):
                K.loft([[(x * (1 + .075 * o), z + (.20 * o if z > 1 else 0), e) for x, z in SEC[1:] + SEC[:1]] for o, e in RIB], "plate", caps=(False, False), closed=False)
            for s in (-1, 1):
                for x, z in ((2.92, 2.77), (2.40, 3.27)):
                    with K.at(T(s * x, y, z)):
                        bolts(K, [(0, a, 0) for a in (-.12, .12)], .06, normal=(s * .7, 0, .72))
    K.part("forge")                                              # bright panes under the glass of the skylights
    K.key("work", "forge", (0, dict(move=(0, 0, .105))), (4, dict(move=(0, 0, .105))))
    for s, side in ((-1, "l"), (1, "r")):
        K.part("forge" + side)
    for i in range(5):                                           # roof plates, skylights on the ridge
        a, b = Y[i] + .24, Y[i + 1] - .24
        n = 2 if i == 2 else 1
        t0 = .60 + (4 - i) * .05
        for s, side in ((-1, "l"), (1, "r")):
            with put(f"roof{i}{side}", t0 + (.015 if s > 0 else 0), t0 + .05 + (.015 if s > 0 else 0), (s * 2.6, (a + b) / 2, 2.9), (s * 1.3, 0, 2.0), s * 25):
                for k in range(n):
                    u, v = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
                    q = [(s * 3.2, u, 2.30), (s * 3.2, v, 2.30), (s * 2.05, v, 3.42), (s * 2.05, u, 3.42)]
                    slab(K, q if s > 0 else q[::-1], "suit" if i in (1, 3) or i == 2 else "plate", .14, .05, .05, .16, bolts=.05)
                    if i in (0, 4):
                        m, _ = onquad(q if s > 0 else q[::-1])
                        with K.at(m, T(0, 0, .13), rx(-90)):
                            louvre(K, .95, .62, 4, "steel", "deep", .07)
                            K.key("work", "forge" + side, (0, dict(move=(0, -.075, 0))), (4, dict(move=(0, -.075, 0))))
                            with K.on("forge" + side):
                                K.box((0, .065, 0), (.86, .05, .55), "forge", 0)
                            pulse(f"ice{i}{side}", (0, .075, 0), (.85, .05, .54), (0, -.090, 0), 0)
        with put(f"ridge{i}", t0 + .035, t0 + .08, (0, (a + b) / 2, 3.45), (0, 0, 2.2)):
            if i != 2:
                for s in (-1, 1):
                    slab(K, [(s * 1.26 - .72, a, 3.42), (s * 1.26 + .72, a, 3.42), (s * 1.26 + .72, b, 3.42), (s * 1.26 - .72, b, 3.42)], "plate", .12, .03, .04, .10, bolts=.04)
                with K.at(T(0, (a + b) / 2, 3.45), rx(-90)):
                    slits(K, .86, b - a - .1, 5, "glass", "steel", upright=False, d=.10)
                h = (b - a - .1) * .94
                with K.on("forge"):
                    K.box((0, (a + b) / 2, 3.38), (.81, h, .05), "forge", 0)
                with K.at(T(0, (a + b) / 2, 3.38)):
                    K.part(f"core{i}")                           # the white heat in the middle swells and shrinks
                    K.key("work", f"core{i}", *[(k, dict(move=(0, 0, .112), size=(1, [.55, .95][(k + i) % 2], 1))) for k in range(5)])
                    with K.on(f"core{i}"):
                        K.box((0, 0, 0), (.50, h * .96, .05), "glow", 0)
                    pulse(f"ice{i}", (0, 0, -.012), (.81, h, .05), (0, 0, .12), 1)
            else:                                                # exhaust fans of the hall
                for k, y in enumerate((-.80, .80)):
                    K.mover(f"fan{k}", (0, y, 3.46), turns=5 - 10 * k, seconds=16)
                    put(f"fan{k}", t0 + .035, t0 + .08, None, (0, 0, 2.2), new=False)
                    with K.at(T(0, y, 3.42)):
                        fan(K, .56, 7, .20, "plate", f"fan{k}")
                    for s in (-1, 1):
                        slab(K, [(s * 1.40 - .56, y - .75, 3.42), (s * 1.40 + .56, y - .75, 3.42), (s * 1.40 + .56, y + .75, 3.42), (s * 1.40 - .56, y + .75, 3.42)], "plate", .12, .03, .04, .10)


def pulse(name, c, size, up, axis):
    """A cyan pane that lengthens and shortens slowly."""
    K.part(name, c)
    z = [1.0, 1.0, 1.0]
    z[axis] = .10
    K.key("study", name, (0, dict(move=up, size=tuple(z))), (1.7, dict(move=up)), (3.4, dict(move=up, size=tuple(z))))
    with K.on(name):
        K.box(c, size, "cyan", 0)


def ends():
    for a in (0, 180):
        with K.at(face(a, YE)):
            with put(f"portal{a}", .47 if a else .52, .55 if a else .60, (0, 0, 1.4), (0, -2.4, .6)):
                if a:
                    with K.at(T(0, 0, .40)):
                        gate(K, 3.2, 1.80, .52, "suit", t=.46)
                        ramp(K, 3.9, .66, .02 + .02, "base", 0, y=.50, below=.3)
                    K.box((0, -.72, .43), (3.9, .5, .05), "steel", 0)
                    with K.at(T(0, -.30, 2.68)):
                        knot(K, 4.5, .28, d=.05, period=2.3)
                else:
                    with K.at(UP):                               # front wall round the gate
                        frame(K, [(x, z if z > 1 else .02) for x, z in SEC], port(GW, GH, GC, .03), -.13, 0, "deep", 0)
                    with K.at(T(0, 0, .03)):
                        gate(K, GW, GH - .03, .50, "suit", c=GC, t=.27, doors="gate")
                        for side in "lr":
                            put("gate" + side, .84, .89, None, (0, -2.0, .3), new=False)
                for s in (-1, 1):                                # flanking piers with lamps
                    with K.at(T(s * (2.68 if a else 3.10), 0, 0)):
                        with K.at(UP):
                            K.prism([(-.42, .3), (.42, .3), (.42, 2.35), (.20, 2.65), (-.20, 2.65), (-.42, 2.35)], -.1, .50, "plate", .08)
                            cplate(K, [(-.28, .55), (.28, .55), (.28, 1.35), (.20, 1.45), (-.20, 1.45), (-.28, 1.35)], .58, "plate", .05, -.4)
                        with K.at(T(0, -.50, 1.92)):
                            slits(K, .46, .62, 3, "glow", "steel", d=.08)
            with put(f"shield{a}", .86, .915, (0, -.2, 3.2), (0, -.4, 2.0)):
                with K.at(T(0, -.20, 2.98 if a else 3.22)):      # shield with the sign of the hold
                    merlon(K, 2.7, 1.27 if a else 1.0, .30, "plate", .55 if a else .42, "suit")
                    with K.at(T(0, -.215, .62 if a else .50)):
                        crest(K, .74 if a else .62, "bone", .05)
                        light(f"sign{a}", .975, (0, 0, 0))
                        with K.on(f"sign{a}"), K.at(UP):         # its ground is lit
                            r = (.74 if a else .62) * .5
                            cplate(K, [(x * r, z * r) for x, z in ngon(6, 1, 90)], .030, "white", .01, -.05)
                for s in (-1, 1):
                    with K.at(T(s * (1.86 if a else 2.02), -.14, 2.98)):
                        merlon(K, .70, .74, .26, "plate", .22)


def bars():
    """Two desks beside the gate, tilted to who looks down on it: five lamps each fill from the bottom with the progress of what is made."""
    P = [(-6.62, .2), (-5.6, .2), (-5.6, 2.0), (-5.78, 2.0), (-6.62, .85)]
    for s, side in ((-1, "l"), (1, "r")):
        x = s * 3.98
        with put(f"desk{side}", .89, .93, (x, -6.1, 1.0), (0, -1.0, 1.6)):
            K.loft([[(x + e, y, z) for y, z in P][::s] for e in ((-.40, .40) if s > 0 else (-.40, .40))], "plate")
            slope = K.at(T(x, -6.20, 1.425), rx(degrees(atan2(1.15, .84))))      # x across, y up the slope, z out of it
            with slope:
                K.box((0, 0, .01), (.70, 1.34, .05), "steel", 0)
                K.box((0, 0, .03), (.62, 1.26, .03), "black", 0)
                for k in range(5):
                    c = (0, -.50 + k * .25, -.06)
                    K.part(f"bar{side}{k}", (-.28, c[1], c[2]))
                    up = (0, 0, .115)
                    off, on = dict(move=up, size=(NO, 1, 1)), dict(move=up)
                    K.key("make", f"bar{side}{k}", (0, off), (k, off), (k + 1, on), (5, on), ease=False)
                    with K.on(f"bar{side}{k}"):
                        K.box(c, (.56, .19, .04), "white", 0)
                for k in range(4):
                    K.box((0, -.375 + k * .25, .04), (.62, .05, .06), "steel", 0)


def hall():
    """What one sees through the open gate: floor, ribs, lamps, an inner gate at the end, and the lane that leads out between the plinths."""
    with K.at(SIDE):                                             # the frame is turned: outwards = -y
        K.loft([[(7.00, .016, x), (7.00, .05, x), (5.80, .05, x), (5.10, .23, x), (-BACK, .23, x), (-BACK, .016, x)] for x in (-2.90, 2.90)], "black")
    for i in range(8):                                           # floor plates, two by two
        for s in (-1, 1):
            K.box((s * 1.19, -4.42 + i * 1.0, .235), (2.26, .90, .04), "deep" if i % 2 else "black", .015)
    for y in (-6.75, -6.35, -5.55, -5.33, -5.11):                # treads
        z = .05 if y < -5.8 else .05 + (y + 5.8) / .7 * .18
        K.box((0, y, z + .012), (4.5, .10, .05), "steel", 0)
    for s in (-1, 1):
        K.box((s * 2.62, -6.42, .075), (.20, 1.05, .09), "plate", 0)
        for y in (-6.75, -6.45, -6.15):
            K.box((s * 2.62, y, .125), (.10, .14, .03), "glow", 0)
        K.box((s * 2.45, -1.0, .26), (.12, 7.6, .06), "steel", 0)
    with rise("inner", .34, .43, 3.7):
        inner()


def inner():
    for s in (-1, 1):
        for y in (-3.9, -2.1, -.3, 1.5):                         # lamps between the ribs
            K.box((s * 2.82, y, 1.45), (.10, 1.05, .95), "plate", 0)
            for z in (1.25, 1.65):
                K.box((s * 2.765, y, z), (.05, .80, .16), "white", 0)
    for y in (-4.85, -3.0, -1.2, .6, 2.4):
        K.loft([[(x * k, y + e, (z * k + .02) if z > 1 else .2) for x, z in IN[1:] + IN[:1]] for k, e in ((1.0, -.15), (.945, -.10), (.945, .10), (1.0, .15), (1.0, -.15))], "plate", caps=(False, False), closed=False)
    with K.at(T(0, BACK, .23)):
        gate(K, 2.6, 2.0, .30, "suit", t=.34)
        for s in (-1, 1):
            with K.at(T(s * 2.2, -.05, 1.3)):
                louvre(K, .8, 1.3, 6, "steel", "deep", .08, glow="glow")


def cells():
    """Barrack cells in the wings: hexagonal hatches, vents and ducts on the roof."""
    for s in (-1, 1):
        for i, y in enumerate((-2.75, 0, 2.75)):
            t0 = .64 + (2 - i) * .05 + (.02 if s > 0 else 0)
            with K.at(T(s * 4.72, y, 2.48)), put(f"cell{i}{'lr'[s > 0]}", t0, t0 + .05, (0, 0, .3), (0, 0, 2.2)):
                H = hexa(1.08)
                tiers(K, H, [(-.08, 0, "deep"), (-.08, .10, "deep"), (.0, .16, "deep"), (.05, .34, "plate"), (.16, .44, "plate"), (.30, .44, "plate"), (.36, .36, "black")])
                clad(K, loops3(H, .40, .36), [Vector((p.x * .22, p.y * .22, .62)) for p in loops3(H, 0, 0)], 1, "suit", .07, .03, .03, 0)
                K.revolve([(.30, .55), (.30, .72), (.22, .80), (.10, .80), (.08, .70)], "steel", 6, start=0)
                bolts(K, [(1.02 * cos(radians(60 * k + 0)), 1.02 * sin(radians(60 * k)), .43) for k in range(6)], .06, normal=(0, 0, 1))
        with put(f"ducts{'lr'[s > 0]}", .80, .85, (s * 4, 0, 2.6), (0, 0, 1.8)):
            ducts(s)


def ducts(s):
    if True:
        for y in (-1.38, 1.38):
            with K.at(T(s * 4.72, y, 2.50)):
                K.box((0, 0, .10), (1.5, .30, .20), "deep", 0)
                for x in (-.5, 0, .5):
                    K.box((x, 0, .24), (.32, .36, .12), "steel", 0)
        pipe(K, [(s * 3.36, -4.0, 2.50), (s * 3.36, -4.0, 2.72), (s * 3.36, 4.0, 2.72), (s * 3.36, 4.0, 2.50)], .11, "hot", 8)
        for y in (-3.2, -1.2, 1.2, 3.2):
            collar(K, (s * 3.36, -4, 2.72), (s * 3.36, 4, 2.72), (y + 4) / 8, .16)


def corners():
    for i, (sx, sy) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))):
        with K.at(T(sx * 5.35, sy * 4.15, 0)), rise(f"tower{i}", .01 + i * .03, .09 + i * .03, 4.3):
            O = octa(1.22)
            tiers(K, O, [(-.16, .30, "deep"), (-.16, .62, "deep"), (.0, .76, "deep"), (.10, 2.46, "deep"), (-.06, 2.60, "deep"), (-.06, 2.98, "deep"), (.30, 3.30, "deep"), (.42, 3.30, "deep")])
            clad(K, loops3(O, .0, .80), loops3(O, .10, 2.44), 1, lambda i, s: "suit" if i % 2 else "plate", .10, .04, .04, .14)
            for k, (M, L) in enumerate(edges(inset(O, -.06), 2.79)):
                with K.at(M):
                    if k % 2 == 0:
                        slits(K, L * .86, .26, 3, "glow", "steel", d=.06)
                    else:
                        with K.at(UP):
                            cplate(K, cham(L * .9, .30, .07), .07, "plate", .03)
            clad(K, loops3(O, -.06, 2.99), loops3(O, .30, 3.30), 1, "plate", .07, .03, .03, .05)
            if i % 2 == 0:
                with K.at(T(0, 0, 3.26)):
                    stack(K, .36, K.hi.z - 3.27, "plate", 8, bands=0)
            else:
                K.revolve([(.62, 3.28), (.62, 3.42), (.48, 3.56), (.20, 3.62)], "steel", 8, start=22.5)
                K.cyl((0, 0, 3.6), (0, 0, 4.2), .04, "steel", n=6)
                K.ball((0, 0, 4.12), .09, "cyan", 8, 5)


def sides():
    """Small doors at the wings with an awning, coil cells beside them."""
    for a in (90, 270):
        with K.at(face(a, 6.60)), put(f"side{a}", .56, .62, (0, -.1, 1.2), (0, -1.8, 1.0)):
            K.box((0, .10, 1.15), (3.3, .9, 1.75), "deep", .1)
            with K.at(T(0, -.32, .40)):
                gate(K, 1.25, 1.22, .28, "plate", t=.24)
            with K.at(SIDE):
                K.prism([(.0, 2.05), (.62, 2.05), (.68, 2.14), (.30, 2.50), (.0, 2.50)], -1.55, 1.55, "suit", .05)
            for s in (-1, 1):
                with K.at(T(s * 1.36, -.36, 1.16), UP):
                    coil(K, .30, .085, 6, "steel", "glow", 2, "deep")
                    K.revolve([(.17, .0), (.17, .10), (.10, .16)], "steel", 6)


K.mat("glass", (66, 50, 42), high=(112, 88, 74), rough=.25, bump=0, wear=.5)        # skylights when nothing is made
with K.at(C):
    for name, a in (("lamp_tower", .935), ("lamp_wall", .95), ("lamp_hall", .96), ("lamp_gate", .965)):
        light(name, a, (0, 0, 1.2))
    with lamps("lamp_hall"):
        ground(); count(K, "ground")
        hall(); count(K, "hall")
    with lamps("lamp_wall"):
        body(); count(K, "body")
        with put("cornice", .585, .64, (0, 0, 2.4), (0, 0, 2.0)):
            cornice(); count(K, "cornice")
        sides(); count(K, "sides")
    with lamps("lamp_gate"):
        ends(); count(K, "ends")
    nave(); count(K, "nave")
    bars(); count(K, "bars")
    cells(); count(K, "cells")
    with lamps("lamp_tower"):
        corners(); count(K, "corners")
for name in K.movers:                                              # the panes that lie under their glass have nothing to lie under until then
    if name not in K.stages["build"]:
        K.key("build", name, (0, dict(size=NO)), (.94 * BT, dict(size=NO)), (.94 * BT + .05, {}))
K.key("build", "lamp_tower", (0, dict(size=NO)), (.935 * BT, dict(size=NO)), (.935 * BT + .05, {}), (BT, {}))     # the clip ends at the full length
for v in K.bm.verts:                                               # bevels below the ground: the lowest point sets the size in the game
    v.co.z = max(v.co.z, .015)
K.finish(tris=(2000, 45000))
