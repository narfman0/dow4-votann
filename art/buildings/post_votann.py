"""Prospect Marker: survey pylon over a drill shaft. Tier 2 and 3 are tier 1 on a longer shaft, with guns and more armour.

Stage clips (dow4-factions docs/building-doors.md): "build" in the order footing, shaft, guns, head, ring, stone, lamps; "study" (the next tier) lights the
panes in the collar under the ring."""
from math import hypot
from common_votann import *

RISE = {1: 0.0, 2: 1.245, 3: 2.49}
Z0 = .11


def post(K, tier):
    up = RISE[tier]
    for name, a in (("lamp_a", .935), ("lamp_b", .955)):
        light(K, name, a, (0, 0, 1))
    with lamps(K, "lamp_a"):
        with pieces(K, "foot", .0, .28, lambda c: 9 if hypot(c.x, c.y) < .5 else sectors(4, start=45)(c)[1], out=.8, up=.8, dur=.06, order=lambda c, p: (c != 9, c)):
            footing(K, tier)
            count(K, "footing")
        with pieces(K, "shaft", .26, .46, lambda c: 0, sink=2.9 + up, dur=.20):
            shaft(K, tier, up)
            count(K, "shaft")
        with pieces(K, "gun", .46, .66, lambda c: (c.z > 2.9, sectors(4)(c)[1] if hypot(c.x, c.y) > .6 else 9), out=.9, up=.5, dur=.05):
            guns(K, tier)
    with lamps(K, "lamp_b"), pieces(K, "head", .64, .82, lambda c: sum(c.z - up > z for z in (2.82, 3.40)), out=0, up=1.1, dur=.06):
        head(K, tier, 2.30 + up)
        count(K, "head")
    hidden(K)


def guns(K, tier):
    if tier > 1:
        gunring(K, 2.02 if tier == 2 else 1.92, 2)
    if tier > 2:
        gunring(K, 3.32, 4)
        shields(K)
    if tier > 1:
        for a in ((45, 225) if tier == 2 else (45, 135, 225, 315)):   # smoke stacks on the anchors
            with K.at(face(a, 1.30, .92)):
                K.box((0, .10, .16), (.34, .40, .5), "deep", 0)
                stack(K, .125, {2: 1.75, 3: 2.35}[tier], "plate", 8, ribs=0, bands=2)
    count(K, "guns")


def footing(K, tier):
    P = cham(3.42, 3.42, 1.0)
    tiers(K, P, [(0, Z0, "base"), (0, .30, "base"), (.10, .40, "base"), (.22, .40, "deep"), (.22, .46, "deep")], foot=True)
    for i, (M, L) in enumerate(edges(inset(P, .22), .46)):       # deck plates
        with K.at(M):
            K.loft([[(-L / 2 + .04, .04, .0), (L / 2 - .04, .04, .0), (L / 2 - .30, .58, .0), (-L / 2 + .30, .58, .0)],
                    [(-L / 2 + .04, .04, .05), (L / 2 - .04, .04, .05), (L / 2 - .30, .58, .05), (-L / 2 + .30, .58, .05)]], "plate")
    for a in (45, 135, 225, 315):                                # ground anchors: wedge, piston, bolt
        with K.at(face(a, 0)):
            with K.at(SIDE):
                K.prism([(.70, .40), (1.80, .40), (1.80, .74), (1.62, .92), (1.34, .92), (.92, 1.52), (.70, 1.52)], -.24, .24, "plate", .05)
                K.prism([(1.02, .72), (1.26, .72), (1.26, .86), (.94, 1.34), (.80, 1.34)], -.265, .265, "suit", 0)
            K.cyl((0, -1.52, .84), (0, -1.52, 1.10), .17, "steel", n=8, bevel=.04)
            K.cyl((0, -1.52, 1.08), (0, -1.52, 1.16), .10, "black", n=8)
            bolts(K, [(x, -1.80, .58) for x in (-.14, .14)], .055)
    for a in (0, 90, 180, 270):                                  # hatches in the foot, lights
        with K.at(face(a, 1.72, .27)):
            slits(K, .62, .15, 4, d=.05)


def shaft(K, tier, up):
    A = [(p.x, p.y) for p in map(Vector, octa(.86))]
    h1 = 2.18 + up
    tiers(K, A, [(-.10, .42, "deep"), (-.10, .62, "deep"), (.0, .70, "deep"), (.14, h1, "deep"), (.14, h1 + .10, "deep")])
    lo, hi = loops3(A, .0, .74), loops3(A, .14, h1)
    n = {1: 1, 2: 2, 3: 3}[tier]
    for k in range(n):                                           # armour in storeys
        a = [p.lerp(q, k / n) for p, q in zip(lo, hi)]
        b = [p.lerp(q, (k + 1) / n) for p, q in zip(lo, hi)]
        clad(K, a, b, 1, lambda i, s: None if i % 2 == 0 else "plate", .11, .03, .035, .10)
    for i, (M, L) in enumerate(edges(A)):
        if i % 2:
            continue
        with K.at(M, rx(-degrees(atan2(.14, h1 - .74)))):
            if i in (0, 4):                                      # the core sample shines in front and at the back
                z0, z1 = .92, h1 - .30
                with K.at(UP):
                    frame(K, [(x, z + (z0 + z1) / 2) for x, z in cham(.60, z1 - z0 + .26, .14)], [(x, z + (z0 + z1) / 2) for x, z in cham(.34, z1 - z0, .10)], -.06, .15, "plate", .04)
                K.box((0, .02, (z0 + z1) / 2), (.36, .04, z1 - z0), "black", 0)
                K.cyl((0, -.02, z0), (0, -.02, z1), .095, "glow", n=8)
                m = max(3, round((z1 - z0) / .30))
                for q in range(m):
                    hoop_z = z0 + (z1 - z0) * (q + .5) / m
                    with K.at(T(0, -.02, hoop_z)):
                        hoop(K, .08, .135, -.035, .035, "steel", 8)
                bolts(K, [(x, -.15, z) for x in (-.235, .235) for z in (z0 + .02, z1 - .02)], .032)
            else:                                                # orange access plates with a sign
                with K.at(T(0, 0, 0), UP):
                    cplate(K, [(-.27, .80), (.27, .80), (.27, 1.20), (.22, 1.26), (-.22, 1.26), (-.27, 1.20)], .13, "plate", .04)
                    cplate(K, [(-.27, 1.31), (.27, 1.31), (.26, h1 - .20), (.18, h1 - .10), (-.18, h1 - .10), (-.26, h1 - .20)], .13, "suit", .04)
                with K.at(T(0, -.12, h1 - .46)):
                    crest(K, .34, "bone", .03)
                with K.at(T(0, -.12, 1.03)):
                    louvre(K, .38, .26, 3, "steel", "deep", .06)
    # bone band under the head
    B = inset(A, .06)
    tiers(K, B, [(.10, h1 - .02, "steel"), (-.02, h1 + .04, "steel"), (-.02, h1 + .32, "steel"), (.10, h1 + .38, "steel")])
    for M, L in edges(inset(A, .04), h1 + .055):
        with K.at(M):
            knot(K, L + .02, .25, d=.035, period=2.2)
    for i in (1, 3, 5, 7):                                       # clamps and bolts on the corner plates
        M, L = edges(A)[i]
        for k in range(n):
            z = .74 + (h1 - .74) * (k + .78) / n
            with K.at(M, T(0, .14 * (z - .74) / (h1 - .74), z)):
                K.box((0, -.13, 0), (L * .62, .08, .13), "steel", 0)
                bolts(K, [(x, -.17, 0) for x in (-L * .2, L * .2)], .04)
                K.box((0, -.115, -.26), (L * .30, .05, .20), "black", 0)
                K.box((0, -.13, -.26), (L * .20, .05, .05), "cyan" if k == n - 1 else "glow", 0)
    # core pipes up two corners
    for a in (157.5, 337.5):
        with K.at(rz(a)):
            pipe(K, [(1.18, 0, .46), (1.18, 0, .95), (.93, 0, 1.25), (.86, 0, h1 - .10), (.60, 0, h1 + .14)], .075, "hot", 8)


def gunring(K, z, n):
    """Collar with n twin gun pods on short arms."""
    A = octa(.80)
    tiers(K, A, [(.18, z - .16, "steel"), (-.10, z - .08, "steel"), (-.10, z + .10, "steel"), (.16, z + .20, "steel")])
    for i in range(n):
        x = 1 if i % 2 else -1
        a = {2: (90, 270), 4: (90, 270, 0, 180)}[n][i]
        with K.at(rz(a)):
            K.box((0, -.98, z), (.34, .36, .26), "deep", .04)
            K.cyl((-.24, -1.18, z + .02), (.24, -1.18, z + .02), .17, "steel", n=8, bevel=.04)
        c = Vector((0, -1.30, z + .04))
        c = rz(a) @ c
        if n == 4 and a in (0, 180):
            continue
        with K.at(T(*c), rz(180)):                               # guns look to -y like the front of the post
            pod(K)


def pod(K):
    with K.at(SIDE):
        K.loft([[(-.42, -.19, x), (.30, -.19, x), (.46, -.05, x), (.46, .10, x), (.24, .24, x), (-.36, .24, x), (-.46, .12, x), (-.46, -.10, x)] for x in (-.22, .22)], "plate")
        K.loft([[(-.30, -.10, x), (.18, -.10, x), (.18, .10, x), (.08, .17, x), (-.24, .17, x), (-.30, .10, x)] for x in (-.25, .25)], "suit")
    for x in (-.105, .105):
        barrel(K, (x, .10, .02), .66, .052, n=8)
    K.box((0, -.10, .27), (.16, .34, .08), "black", 0)
    K.box((0, .075, .28), (.10, .02, .05), "cyan", 0)


def shields(K):
    """Upright armour in front of the four sides of the footing."""
    for a in (0, 90, 180, 270):
        with K.at(face(a, 1.50, .44), rx(-9)):
            merlon(K, 1.06, .92, .16, "plate", .26, "suit")
            bolts(K, [(x, -.09, .16) for x in (-.44, .44)], .05)
        with K.at(face(a, 1.24, .44)):
            for x in (-.34, .34):
                K.box((x, -.06, .26), (.10, .40, .16), "steel", 0, rot=rx(35))


def head(K, tier, z):
    top = K.hi.z
    A = octa(.98)
    tiers(K, A, [(.34, z + .10, "deep"), (.02, z + .34, "deep"), (.02, z + .62, "deep"), (.30, z + .84, "deep"), (.50, z + .84, "deep")])
    clad(K, loops3(A, .32, z + .12), loops3(A, .02, z + .335), 1, "plate", .06, .03, .02, .05)
    clad(K, loops3(A, .02, z + .63), loops3(A, .30, z + .84), 1, lambda i, s: "suit" if i % 2 == 0 else "plate", .07, .025, .025, .05)
    for i, (M, L) in enumerate(edges(A, z + .48)):
        with K.at(M):
            if i % 2 == 0:
                slits(K, L * .92, .26, 3, "cyan" if i % 4 == 0 else "glass", "steel", d=.09)
                if i % 4:
                    ice(K, f"eye{i}", (0, .04, 0), (L * .84, .04, .20), (0, -.075, 0))
            else:
                with K.at(UP):
                    cplate(K, cham(L * .94, .27, .06), .08, "plate", .03)
                bolts(K, [(x, -.08, 0) for x in (-L * .32, L * .32)], .045)
    for i in (1, 3, 5, 7):                                       # brackets that carry the ring
        with K.at(rz(45 * i)):
            K.box((0, -.60, z + .93), (.16, .26, .24), "steel", 0)
    K.revolve([(.62, z + .82), (.62, z + .92), (.40, z + 1.02), (.34, z + 1.02), (.30, z + 1.20)], "deep", 8, start=22.5)
    zr = z + 1.14
    K.mover("ring", (0, 0, zr), turns=1, seconds=16)
    put(K, "ring", .82, .88, move=(0, 0, 1.3), new=False)
    with K.on("ring"), K.at(T(0, 0, zr)):
        coil(K, .80, .105, 6, "plate", "cyan", 3, "bone", gap=12)
        for M in radial(3):
            with K.at(M):
                K.box((.46, 0, 0), (.62, .08, .07), "steel", 0)
        K.revolve([(.20, -.08), (.24, -.03), (.24, .06), (.17, .11)], "steel", 8)
    if tier > 2:                                                 # upper battery: four shields and a second ring
        for k in (45, 135, 225, 315):
            with K.at(face(k, 1.10, z + .60)):
                merlon(K, .66, .74, .14, "plate", .18, "suit")
    # crest: beacon stone between four fins
    zc = z + 1.26
    K.revolve([(.13, zc - .10), (.13, zc + .02), (.20, zc + .06), (.20, zc + .13), (.10, zc + .17)], "steel", 8)
    for a in (45, 135, 225, 315):
        with K.at(rz(a), SIDE):
            K.prism([(.08, zc + .06), (.30, zc + .06), (.36, zc + .16), (.36, top - .22), (.22, top - .02), (.16, top - .02), (.25, top - .28), (.25, zc + .22), (.08, zc + .16)], -.035, .035, "bone", 0)
    K.mover("stone", (0, 0, zc + .3), turns=1, bob=.05, seconds=16)
    put(K, "stone", .89, .93, move=(0, 0, 1.0), new=False)
    with K.on("stone"):
        m = (zc + .17 + top) / 2
        K.revolve([(.004, zc + .20), (.115, m - .06), (.115, m + .02), (.004, top - .03)], "cyan", 6, caps=False)
    K.cyl((0, 0, zc), (0, 0, zc + .18), .05, "steel", n=6)
    for a in (22.5, 202.5):                                      # antennas
        with K.at(rz(a)):
            K.cyl((.72, 0, z + .80), (.72, 0, top), .026, "steel", r2=.014, n=6, bevel=0)
            K.cyl((.72, 0, z + .80), (.72, 0, z + 1.0), .06, "black", n=6)
