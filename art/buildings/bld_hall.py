"""Einhyr Armoury: strongroom keep; a round vault door in front, the great gate at the back, suits of heavy armour in lit niches,
eight wedge buttresses and a vault lid with a turning ring on the roof.

The vault door (-y, clip "door") sinks into the ground; behind it is a hall, wide and high enough for the 4.2 m walker, and a causeway leads out of it.
One unit is one metre in the game. The floor follows the game's own: 0.6 m in the hall, 0.7 m from 9 m to 13.6 m, down at 15.4 m.

Stage clips (dow4-factions docs/building-doors.md): "build" in the order slab, buttresses, keep, walls with their niches, fronts, cornice, roof, lid, vault door, lamps;
"work" lights the roof and the buttresses, "make" fills the lamps at the causeway, "study" cyan."""
from common_votann import *

K = VKit("bld_hall", seed=9)
C = T(0, .10, 0)
F = cham(16.6, 14.4, 4.4)
TOP = 7.9
BAT = 1.1
FL = .60                                                         # floor of the hall
SL, BK = 3.34, .9                                                # slot for it: to each side, back
VR, VZ = 3.35, 2.75                                              # vault door: radius, height of its middle
HALL = port(6.2, 5.95, 1.3, .1)


def ground():
    P = cham(22.1, 19.6, 6.2)
    slotted(K, P, [(0, -1.0, "base"), (0, .25, "base"), (.22, .45, "base"), (.7, .45, "deep"), (.7, .58, "deep")], SL, BK, foot=True)
    q = inset(P, .7)
    clad(K, loops3(q, 0, .58), loops3(q, 1.5, .58), [5, 3, 4, 3, 5, 3, 4, 3], "plate", .08, .06, .03, 0, skip=(0,))
    beside(K, loops3(q, 0, .58), loops3(q, 1.0, .58), SL + .1, "plate", .08, .04, .03, 0)
    q = inset(P, 1.75)
    slotted(K, q, [(0, .5, "base"), (0, .95, "base"), (.14, 1.08, "base"), (.3, 1.08, "deep"), (.3, 1.16, "deep")], SL, BK)
    for i, (M, L) in enumerate(edges(P, -.02)):
        if i % 2:
            with K.at(M):
                for x in (-.27, .27):
                    with K.at(T(x * L, 0, 0)):
                        slits(K, L * .34, .28, 6, d=.08)


def lane():
    """Floor of the hall and the causeway."""
    with K.at(SIDE):
        K.loft([[(15.4, -1, x), (15.4, .02, x), (13.6, .72, x), (9.0, .62, x), (8.0, FL, x), (-BK, FL, x), (-BK, -1, x)] for x in (-3.15, 3.15)], "black")
        for s in (-1, 1):
            x = s * 3.36
            K.loft([[(15.5, -1, x + e), (15.5, .14, x + e), (13.7, .90, x + e), (9.5, .80, x + e), (9.5, -1, x + e)] for e in (-.22, .22)], "plate")
    for i in range(13):                                          # floor plates
        y = .3 - i * 1.06
        z = FL if y > -8 else FL + .02 + (-y - 9) * .022 if y < -9 else FL + .01
        for s in (-1, 1):
            K.box((s * 1.56, y, z + .01), (2.96, .95, .04), "deep" if i % 2 else "black", 0)
    for i in range(4):                                           # treads
        y = -13.85 - i * .42
        K.box((0, y, .72 + (y + 13.6) * .389 + .02), (5.9, .12, .05), "steel", 0, rot=rx(21))
    for s in (-1, 1):
        for y in (-10.1, -12.9):
            K.box((s * 3.36, y, .86 + (-y - 9.5) * .024), (.16, .5, .06), "glow", 0)


def inside():
    """The hall behind the vault door."""
    tunnel(K, port(2 * SL - .04, 6.15, 1.35, .05), HALL, -6.2, BK - .1)
    K.box((0, BK - .04, 3.2), (6.6, .12, 5.9), "deep", 0)
    ribs_in(K, HALL, (-5.4, -3.4, -1.4, .5), .30, .05)
    for s in (-1, 1):
        for y in (-4.4, -2.4, -.45):
            K.box((s * 3.05, y, 2.9), (.10, 1.3, .8), "plate", 0)
            for z in (2.7, 3.1):
                K.box((s * 2.98, y, z), (.05, 1.1, .18), "white", 0)
    with K.at(T(0, BK - .10, FL)):
        gate(K, 2.9, 3.2, .25, "suit", t=.36)


def keep():
    slotted(K, F, [(-.2, 1.0, "deep"), (-.2, 1.6, "deep"), (0, 1.85, "deep"), (BAT, TOP, "deep"), (BAT, TOP + .2, "deep")], SL, BK)


def walls():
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


def cornice():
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


niche = whole(niche)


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
                        louvre(K, .9, .8, 4, "steel", "hot", .20)
                        forge_pane(K, f"foot{sx}{sy}", (0, .08, 0), (.66, .05, .60), (0, -.11, 0), sx > 0)
                    with K.at(T(0, -7.6, 9.25)):
                        stack(K, .55, 2.5, "plate", 8, ribs=4, bands=1)


def around(r, zc, w, z0, z1, n=16):
    """A circle of n corners and the corner points of the rectangle round it, matching."""
    C, R = [], []
    for k in range(n):
        a = radians(360 / n * (k + .5) - 90)
        x, z = cos(a), sin(a)
        C.append((x * r, zc + z * r))
        t = min(w / abs(x), ((z1 - zc) if z > 0 else (zc - z0)) / abs(z))
        R.append([x * t, zc + z * t])
    for cx in (-w, w):
        for cz in (z0, z1):
            k = min(range(n), key=lambda k: (R[k][0] - cx) ** 2 + (R[k][1] - cz) ** 2)
            R[k] = [cx, cz]
    return [tuple(p) for p in R], C


def front(a, vault):
    W = 4.35 if vault else 3.95
    with K.at(face(a, 7.2)):
        if vault:
            with K.at(UP):
                R, O = around(VR * 1.0, VZ, W, .3, 6.9)
                frame(K, R, O, -1.2, .95, "deep", 0)
            with K.at(SIDE):
                K.prism([(-1.6, 6.88), (.95, 6.88), (.95, 8.1), (.2, 8.9), (-1.6, 8.9)], -W, W, "deep", 0)
        else:
            with K.at(SIDE):
                K.prism([(-1.6, 1.0), (.95, 1.0), (.95, 8.1), (.2, 8.9), (-1.6, 8.9)], -W, W, "deep", .1)
        if vault:
            r = VR
            with K.at(T(0, -.95, VZ), UP):                       # the ring that stays
                K.revolve([(r * 1.24, -.1), (r * 1.24, .34), (r * 1.19, .50), (r * 1.08, .50), (r * 1.02, .36), (r * 1.0, .30), (r * 1.0, -.6)], "plate", 16, start=11.25, caps=False)
                K.revolve([(r * 1.07, .505), (r * 1.03, .40)], "glow", 16, start=11.25, caps=False)
                for k in range(16):
                    with K.at(rz(22.5 * k)):
                        if k % 2 == 0:
                            K.box((r * 1.13, 0, .54), (r * .15, r * .22, .22), "bone", 0)
                        else:
                            bolts(K, [(r * 1.13, 0, .50)], .13, normal=(0, 0, 1))
            with K.at(T(0, 0, 0)):
                K.door("vault", (0, 0, 0), move=(0, 0, -6.8), seconds=.9)
                put(K, "vault", .88, .925, move=(0, -2.4, 0), turn=-90, new=False)
                with K.at(T(0, -.78, VZ), Matrix.Diagonal((1, .55, 1, 1))):
                    vaultdoor(K, r * .995, door="vault", ring=False)
                with K.on("vault"), K.at(T(0, -.78, VZ), UP):    # its back
                    K.revolve([(r * .99, 0), (r * .99, -.12), (r * .2, -.16)], "deep", 16, start=11.25, caps=False)
                    K.revolve([(r * .2, -.16), (.01, -.16)], "steel", 16, start=11.25, caps=False)
            for s in (-1, 1):
                with K.at(T(s * 3.75, -.96, 5.95)):
                    slits(K, .95, .62, 3, "glow", "steel", d=.10)
        else:
            with K.at(T(0, -.95, 1.16)):
                gate(K, 4.3, 4.5, .62, "suit", t=.72, shut=.28)
                for s in (-1, 1):
                    x = s * 3.62
                    with K.at(UP):
                        cplate(K, [(x + p, z + 1.4) for p, z in cham(.72, 2.6, .18)], .40, "plate", .08)
                    with K.at(T(x, -.06, 4.1)):
                        slits(K, .56, 2.4, 6, "glow", "steel", upright=False, d=.16)
        cheeks(K, W, -.80, 1.1, 1.2, 7.1, 2, t=.22, b=.08, c=.25, bolts=.10)
        with K.at(T(0, -1.02, 7.30)):
            knot(K, 2 * W - .2, .70, d=.09, period=2.3)
        with K.at(T(0, -.55, 8.02)):
            merlon(K, 4.0, 2.75, .55, "plate", .95, "suit")
            with K.at(T(0, -.40, 1.38)):
                crest(K, 1.85, "bone", .10)
        for s in (-1, 1):
            with K.at(T(s * 3.05, -.40, 8.02)):
                merlon(K, 1.5, 1.5, .5, "plate", .42)
        if not vault:
            K.box((0, -1.35, 1.10), (6.2, 1.0, .16), "steel", 0)
            ramp(K, 5.4, .95, 1.10, "base", 5, y=1.80, below=1.0)


def roof():
    q = inset(F, BAT + .8)
    z0, z1 = TOP + 1.55, 11.0
    hi = [Vector((p.x, p.y, z1)) for p in map(Vector, octa(3.7))]
    lo = loops3(q, 0, z0)
    K.loft([lo, hi], "deep", caps=(False, True))
    clad(K, lo, hi, [3, 2, 3, 2] * 2, lambda i, s: "suit" if i % 2 else None if s == 1 else "plate", .24, .07, .10, .26, bolts=.09)
    for i in (0, 2, 4, 6):                                       # skylights in the middle fields
        j = i + 1
        skylight(K, f"sky{i}", [lo[i].lerp(lo[j], 1 / 3), lo[i].lerp(lo[j], 2 / 3), hi[i].lerp(hi[j], 2 / 3), hi[i].lerp(hi[j], 1 / 3)], i // 2 % 2, .14, 5, .14)


def lid():
    z1 = 11.0
    K.revolve([(3.75, z1 - .15), (3.75, z1 + .25), (3.45, z1 + .5), (3.0, z1 + .5), (2.9, z1 + .3), (.02, z1 + .3)], "plate", 16, start=11.25, caps=False)
    for k in range(16):
        a = radians(22.5 * k)
        bolts(K, [(3.24 * cos(a), 3.24 * sin(a), z1 + .5)], .10, normal=(0, 0, 1))
    z = z1 + .72
    K.mover("lid", (0, 0, z), turns=1, seconds=30)
    put(K, "lid", .84, .88, move=(0, 0, 2.5), new=False)
    with K.on("lid"), K.at(T(0, 0, z)):
        coil(K, 2.25, .32, 8, "plate", "glow", 3, "bone", gap=8, accent="suit")
        for M in radial(4, 22.5):
            with K.at(M):
                K.box((1.45, 0, 0), (1.2, .30, .26), "steel", 0)
    top = K.hi.z
    K.revolve([(1.55, z1 + .2), (1.55, z1 + .85), (1.25, z1 + 1.15), (.95, z1 + 1.15), (.85, z1 + .95), (.55, z1 + .95)], "plate", 8, start=22.5, caps=False)
    K.revolve([(.58, z1 + .9), (.58, top - .45), (.75, top - .38), (.75, top - .12), (.55, top), (.02, top)], "steel", 8, start=22.5, caps=False)
    K.revolve([(1.0, z1 + .98), (.5, z1 + 1.0)], "white", 8, start=22.5, caps=False)


for name, a in (("lamp_hall", .945), ("lamp_wall", .955), ("lamp_gate", .965), ("lamp_roof", .935)):
    light(K, name, a, (0, 0, 2))
with K.at(C):
    one = lambda c: 0
    with lamps(K, "lamp_hall"):
        ground(); count(K, "ground")
        with pieces(K, "lane", .13, .19, one, sink=1.6, dur=.06):
            lane(); count(K, "lane")
        with pieces(K, "inside", .19, .28, one, sink=7, dur=.09):
            inside(); count(K, "inside")
    with lamps(K, "lamp_wall"):
        with pieces(K, "buttress", .02, .20, sectors(4, start=45), sink=12.5, dur=.09):
            buttresses(); count(K, "buttresses")
        with pieces(K, "keep", .22, .32, one, sink=8.5, dur=.10):
            keep()
        with pieces(K, "wall", .32, .54, sectors(8, (5.2,)), out=2.6, up=1.2):
            walls(); count(K, "walls")
    with lamps(K, "lamp_gate"):
        with pieces(K, "front", .54, .64, lambda c: (c.z > 6.6,), out=2.8, up=1.0, dur=.06):
            front(0, True); count(K, "front")
        with pieces(K, "rear", .52, .60, lambda c: (c.z > 6.6,), out=2.8, up=1.0, dur=.06):
            front(180, False); count(K, "rear")
    with pieces(K, "cornice", .62, .70, sectors(4), out=1.2, up=2):
        cornice(); count(K, "cornice")
    with lamps(K, "lamp_roof"):
        with pieces(K, "roof", .69, .81, sectors(8), out=1.2, up=2.4):
            roof(); count(K, "roof")
        with pieces(K, "lid", .81, .86, one, up=2.6, dur=.05):
            lid(); count(K, "lid")
    for s, side in ((-1, "l"), (1, "r")):
        with pieces(K, "desk" + side, .90, .94, one, out=1, up=1.5, dur=.04), K.at(T(s * 3.95, -10.6, 0)):
            desk(K, "bar" + side, w=1.05, lo=-.4, hi=2.5, d=1.25)
hidden(K)
K.finish(tris=(2000, 45000), box_tol=.45)
