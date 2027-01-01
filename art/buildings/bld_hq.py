"""Hearthhold: stepped fortress hall with a great gate, four bastions with smoke stacks, a reactor wheel in each flank and the
forge crown on top: an open furnace inside a ring of shield plates and a slowly turning coil.

The great gate (-y, clip "door") stands at the end of a vaulted gate tunnel, 14.6 m from the middle: in the game the first units of this building are
seen 4.5 to 7.5 m from the middle and walk, so a gate in the wall of the fortress (7.3 m) could not open in time. 1.70 m in the game for one unit. The
way out lies on the ground, as the game's own does (0.2 to 0.4 m).

Stage clips (dow4-factions docs/building-doors.md): "build" in the order slab, bastions, fortress, walls, gates, tunnel, drum, crown, lamps; "work" opens the
furnace grates of the drum and lights the tunnel, "make" fills the lamps beside the gate, "study" cyan."""
from math import hypot
from common_votann import *

K = VKit("bld_hq", seed=5)
C = T(0, .09, 0)
F = cham(9.0, 7.7, 2.2)                                          # the fortress
FL = .16                                                         # floor of the way out
SL, BK = 1.82, -1.3                                              # slot for it: to each side, back
GY = 8.68                                                        # the gate
GW, GH, GC = 2.9, 2.95, .62                                      # clear gate above the floor
HALL = port(3.34, 3.34, .70, .04)                                # section of the tunnel, inside


def ground():
    P = cham(11.80, 10.46, 3.1)
    slotted(K, P, [(0, -1.0, "base"), (0, .22, "base"), (.14, .34, "base"), (.42, .34, "deep"), (.42, .44, "deep")], SL, BK, foot=True)
    q = inset(P, .42)
    clad(K, loops3(q, 0, .44), loops3(q, .95, .44), [4, 2, 4, 2, 4, 2, 4, 2], "plate", .06, .04, .02, 0, skip=(0,))
    q = inset(P, 1.0)
    slotted(K, q, [(0, .40, "base"), (0, .86, "base"), (.08, .94, "base"), (.2, .94, "deep"), (.2, 1.0, "deep")], SL, BK)
    for i, (M, L) in enumerate(edges(q, .68)):
        if i not in (0, 4):
            with K.at(M):
                n = 4 if i % 2 == 0 else 2
                for s in range(n):
                    with K.at(T((s - (n - 1) / 2) * L / n, 0, 0)):
                        slits(K, L / n * .7, .20, 5, "glow", "steel", d=.06)


def lane():
    """Floor of the tunnel and the apron before the gate."""
    with K.at(SIDE):
        K.loft([[(GY + 1.15, -1, x), (GY + 1.15, .015, x), (GY + .55, FL, x), (-BK, FL, x), (-BK, -1, x)] for x in (-1.72, 1.72)], "black")
    for i in range(10):
        for s in (-1, 1):
            K.box((s * .82, -1.75 - i * .78, FL + .005), (1.54, .70, .03), "deep" if i % 2 else "black", 0)
    for s in (-1, 1):
        K.box((s * 1.86, -GY - .70, .06), (.20, .90, .26), "plate", 0)
        K.box((s * 1.86, -GY - .70, .20), (.10, .55, .03), "glow", 0)


OUTR = [(-2.28, .02), (2.28, .02), (2.28, 2.75), (1.32, 3.82), (-1.32, 3.82), (-2.28, 2.75)]       # section of the tunnel, outside


def tunnel_():
    y0, y1 = -GY + .05, BK
    tunnel(K, port(2 * SL - .02, 3.52, .75, .03), HALL, -4.3, y1 - .05)
    tunnel(K, OUTR, HALL, y0, -3.6)
    K.box((0, y1, 1.8), (3.6, .10, 3.5), "deep", 0)
    ribs_in(K, HALL, (-7.9, -6.3, -4.7, -3.1), .2, .05)
    for s in (-1, 1):
        for y in (-7.1, -5.5, -3.9, -2.3):
            K.box((s * 1.64, y, 1.75), (.07, .95, .50), "plate", 0)
            K.box((s * 1.60, y, 1.75), (.04, .78, .22), "white", 0)
    with K.at(T(0, y1 - .06, FL)):
        gate(K, 1.9, 2.1, .18, "suit", t=.26)
    Y = (-8.15, -6.75, -5.35)                                    # armour between ribs
    for y in Y + (-4.25,):
        with K.at(T(0, y, 0), UP):
            K.loft([[(x * (1 + .07 * o), z + (.15 * o if z > 1 else 0), e) for x, z in OUTR[1:] + OUTR[:1]] for o, e in ((0, -.19), (.7, -.19), (1, -.13), (1, .13), (.7, .19), (0, .19), (0, -.19))], "plate", caps=(False, False), closed=False)
    for i in range(2 + 1):
        a = Y[i] + .22
        b = Y[i + 1] - .22 if i < 2 else -4.5
        for s in (-1, 1):
            q = [(s * 2.28, a, .25), (s * 2.28, b, .25), (s * 2.28, b, 1.35), (s * 2.28, a, 1.35)]
            slab(K, q if s > 0 else q[::-1], "plate", .13, .04, .05, .10, bolts=.05)
            q = [(s * 2.28, a, 1.40), (s * 2.28, b, 1.40), (s * 2.28, b, 2.72), (s * 2.28, a, 2.72)]
            slab(K, q if s > 0 else q[::-1], "suit" if i == 1 else "plate", .11, .04, .05, .12)
            q = [(s * 2.28, a, 2.75), (s * 2.28, b, 2.75), (s * 1.32, b, 3.82), (s * 1.32, a, 3.82)]
            slab(K, q if s > 0 else q[::-1], "suit" if i != 1 else "plate", .13, .04, .05, .12, bolts=.045)
        if b - a > .7:
            skylight(K, f"sky{i}", [(-1.25, a, 3.84), (1.25, a, 3.84), (1.25, b, 3.84), (-1.25, b, 3.84)], i % 2, .08, 6, .10)


def portal():
    with K.at(face(0, GY)):
        with K.at(UP):
            frame(K, [(x * 1.12, z * 1.06 if z > 1 else z) for x, z in OUTR], port(GW, FL + GH, GC, .03), -.30, 0, "deep", 0)
        with K.at(T(0, 0, FL)):
            gate(K, GW, GH, .36, "suit", c=GC, t=.34, doors="gate")
            for side in "lr":
                put(K, "gate" + side, .90, .935, move=(0, -1.6, .2), new=False)
        for s in (-1, 1):
            with K.at(T(s * 2.28, 0, 0)):
                with K.at(UP):
                    K.prism([(-.34, .03), (.34, .03), (.34, 2.9), (.16, 3.2), (-.16, 3.2), (-.34, 2.9)], -.5, .34, "plate", .07)
                with K.at(T(0, -.35, 1.75)):
                    slits(K, .40, 1.3, 4, "glow", "steel", upright=False, d=.07)
        with K.at(T(0, -.06, 3.66)):
            knot(K, 3.9, .34, d=.06, period=2.3)
        with K.at(T(0, .05, 4.0)):
            merlon(K, 1.75, 1.05, .30, "plate", .42, "suit")
            with K.at(T(0, -.22, .53)):
                crest(K, .72, "bone", .05)
        for s in (-1, 1):
            with K.at(T(s * 1.45, .05, 3.98)):
                merlon(K, .68, .62, .26, "plate", .18)


def fortress():
    slotted(K, F, [(-.12, .9, "deep"), (-.12, 1.20, "deep"), (0, 1.34, "deep"), (.75, 5.30, "deep"), (.75, 5.5, "deep")], SL, BK)


def walls():
    A, B = loops3(F, 0, 1.36), loops3(F, .75, 5.28)
    m = lambda t: [a.lerp(b, t) for a, b in zip(A, B)]
    n = [3, 1, 3, 1]
    clad(K, A, m(.30), n * 2, "plate", .22, .04, .08, .18, bolts=.075, skip=(0, 4))
    clad(K, m(.30), m(.72), n * 2, lambda i, s: "plate", .17, .045, .06, .16, skip=(0, 4))
    for i in (2, 6):                                             # reactor wheels in the flanks
        a, b, lo, hi = i, (i + 1) % 8, m(.22), m(.95)
        q = [lo[a], lo[b], hi[b], hi[a]]
        M, _ = onquad(q)
        with K.at(M, T(0, -.10, .16)):
            cplate(K, octa(1.62), .26, "plate", .10, .1)
            K.revolve([(1.30, .25), (1.30, .32), (.02, .32)], "black", 8, start=22.5, caps=False)
            with K.at(T(0, 0, .42)):
                coil(K, 1.02, .19, 8, "plate", "glow", 3, "steel", start=22.5, accent="suit")
            K.revolve([(.62, .3), (.62, .50), (.50, .62), (.30, .62), (.24, .52)], "steel", 8, start=22.5, caps=False)
            K.revolve([(.30, .5), (.30, .55), (.02, .60)], "white", 8, start=22.5, caps=False)
            for R in radial(4, 45):
                with K.at(R):
                    K.box((.80, 0, .42), (.42, .16, .18), "steel", 0)
            bolts(K, [(1.46 * cos(radians(45 * k + 22.5)), 1.46 * sin(radians(45 * k + 22.5)), .26) for k in range(8)], .08, normal=(0, 0, 1))
    clad(K, m(.72), B, n * 2, lambda i, s: None if i in (2, 6) and s == 1 else ("suit" if i % 2 == 0 else "plate"), .17, .045, .06, .12, skip=(0, 4))


def cornice():
    """With the great band."""
    q = inset(F, .75)
    tiers(K, q, [(.02, 5.24, "plate"), (-.30, 5.46, "plate"), (-.30, 5.56, "plate"), (-.18, 5.60, "plate"), (-.18, 6.10, "plate"), (-.36, 6.16, "plate"), (-.36, 6.36, "plate"), (-.20, 6.52, "plate"), (.55, 6.52, "plate")])
    for M, L in edges(inset(q, -.185), 5.60):
        with K.at(M):
            knot(K, L + .03, .50, d=.055, period=2.2)
    for i, (M, L) in enumerate(edges(inset(q, -.20), 6.50)):     # low battlements
        if i % 2 == 0:
            with K.at(M):
                for x in ((-.36, 0, .36) if i in (0, 4) else (-.33, .33)):
                    with K.at(T(x * L, .20, 0)):
                        merlon(K, L * .25, .62, .26, "plate", .20)


def bastions():
    for i, (sx, sy) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))):
        with K.at(T(sx * 3.78, sy * 3.16, 0)):
            O = octa(1.30)
            tiers(K, O, [(-.18, .4, "deep"), (-.18, 1.05, "deep"), (0, 1.25, "deep"), (.22, 5.55, "deep"), (.0, 5.80, "deep"), (.0, 6.25, "deep"), (.22, 6.45, "deep")])
            A, B = loops3(O, 0, 1.30), loops3(O, .22, 5.52)
            out = {(1, -1): (0, 1, 2), (1, 1): (2, 3, 4), (-1, 1): (4, 5, 6), (-1, -1): (6, 7, 0)}[(sx, sy)]
            hid = [(k + 4) % 8 for k in out]                     # inside the fortress
            for t0, t1, mt, th in ((0, .24, "plate", .17), (.24, .78, None, .13), (.78, 1, "plate", .17)):
                a, b = [p.lerp(q, t0) for p, q in zip(A, B)], [p.lerp(q, t1) for p, q in zip(A, B)]
                clad(K, a, b, 1, lambda k, s: mt or ("suit" if k == out[1] else "plate"), th, .035, .05, .14, bolts=.055 if mt else 0, skip=hid)
            clad(K, loops3(O, .20, 5.56), loops3(O, 0, 5.78), 1, "steel", .05, .03, .02, .04, skip=hid)
            for k, (M, L) in enumerate(edges(O, 6.02)):
                if k in hid:
                    continue
                with K.at(M):
                    slits(K, L * .80, .32, 3, "glow", "plate", d=.07)
            a = degrees(atan2(sy, sx))                           # sign on the outer orange plate
            with K.at(rz(a + 90), T(0, -1.30, 3.55), rx(-2.9)):
                crest(K, .62, "bone", .19)
            with K.at(T(0, 0, 6.40)):
                h = 3.0 if sy > 0 else 2.3
                stack(K, .52, h, "plate", 8, ribs=4, bands=2)
            for k in range(4):
                with K.at(face(45 + 90 * k, .93, 6.38)):
                    merlon(K, .62, .52, .22, "plate", .16)


def gatehouse(a, w, h, W, top):
    """Block in the middle of a long side with the gate, a band and the sign of the hold over it. In front the tunnel takes the place of the gate."""
    with K.at(face(a, 3.85)):
        with K.at(SIDE):
            z = .9 if a else 3.55
            K.prism([(-1.5, z), (.42, z), (.42, top - .55), (.0, top), (-1.5, top)], -W / 2, W / 2, "deep", .06)
            for s in (-1, 1) if not a else ():
                K.prism([(-.9, .9), (.42, .9), (.42, 3.6), (-.9, 3.6)], *sorted((s * 1.84, s * W / 2)), "deep", 0)
        with K.at(T(0, -.42, 1.0)) if a else K.at(T(0, 9, -9)):
          if a:
              gate(K, w, h, .50, "suit", t=.50, shut=.20)
              for s in (-1, 1):
                  x = s * (w / 2 + .50 + (W / 2 - w / 2 - .50) / 2)
                  e = W / 2 - w / 2 - .50
                  with K.at(UP):
                      cplate(K, [(x + p, z + 1.02) for p, z in cham(e * .92, 2.0, .10)], .26, "plate", .06)
                      cplate(K, [(x + p, z + 2.84) for p, z in cham(e * .92, 1.5, .10)], .20, "plate", .06)
                  bolts(K, [(x + p * e * .28, -.26, z) for p in (-1, 1) for z in (.24, 1.80)], .06)
                  with K.at(T(x, -.20, 2.84)):
                      slits(K, e * .60, 1.0, 3, "glow", "steel", upright=False, d=.07)
        cheeks(K, W / 2, -.36, .8, 1.05, 4.5, 2, bolts=.06)
        z = 1.0 + h + .56
        with K.at(T(0, -.46, z)):
            knot(K, W * .97, .40, d=.06, period=2.3)
        with K.at(T(0, -.30, z + .42)):                          # big sign shield
            merlon(K, 2.5, 1.72, .36, "plate", .62, "suit")
            with K.at(T(0, -.26, .84)):
                crest(K, 1.12, "bone", .06)
        with K.at(T(0, -1.0, 0)):
          if a:
            K.box((0, .22, .97), (w + 1.1, .55, .10), "steel", 0)


def stairs():
    with K.at(face(180, 4.60)):
        ramp(K, 3.6, .72, 1.0, "base", 5, below=.6)


def drum():
    O = octa(2.95)
    tiers(K, O, [(-.25, 6.45, "deep"), (-.25, 6.70, "deep"), (0, 6.90, "deep"), (.22, 8.55, "deep"), (-.42, 9.05, "deep"), (-.42, 9.35, "deep")])
    A, B = loops3(O, 0, 6.92), loops3(O, .22, 8.55)
    for i, (M, L) in enumerate(edges(O, 7.73)):
        with K.at(M, T(0, .11, 0), rx(-degrees(atan2(.22, 1.65)))):
            with K.at(UP):
                frame(K, cham(L * .80, 1.50, .28), cham(L * .52, 1.12, .20), -.05, .24, "plate", .07)
            K.box((0, .02, 0), (L * .54, .08, 1.14), "glass", 0)
            forge_pane(K, f"grate{i}", (0, .09, 0), (L * .52, .05, 1.10), (0, -.13, 0), i % 2)
            for z in (-.38, -.13, .13, .38):
                K.box((0, -.10, z), (L * .56, .10, .10), "hot", 0, rot=rx(35))
        with K.at(rz(45 * i + 22.5)):                            # piers on the corners
            with K.at(rz(90), SIDE):
                K.prism([(2.7, 6.6), (3.62, 6.6), (3.62, 7.4), (3.28, 7.9), (3.28, 8.5), (3.62, 8.95), (2.7, 8.95)], -.20, .20, "plate", .05)
                K.prism([(3.2, 6.75), (3.68, 6.75), (3.68, 7.3), (3.40, 7.62), (3.2, 7.62)], -.12, .12, "suit", 0)
    clad(K, loops3(O, .20, 8.57), loops3(O, -.42, 9.05), 1, "plate", .07, .05, .03, .06)
    for i, (M, L) in enumerate(edges(inset(O, -.42), 9.05)):
        with K.at(M):
            knot(K, L + .02, .30, d=.045, period=2.4)
    clad(K, loops3(O, -.44, 9.37), loops3(O, .34, 10.05), 1, lambda i, s: "plate", .16, .05, .06, .16, bolts=.07)
    tiers(K, O, [(-.40, 9.34, "deep"), (.36, 10.03, "deep"), (.42, 10.03, "deep")], cap=False)


def crown():
    # furnace bowl
    K.revolve([(2.62, 9.9, "plate"), (2.62, 10.30, "plate"), (2.46, 10.44, "plate"), (2.22, 10.44, "plate"), (2.05, 10.20, "hot"), (1.60, 10.02, "hot"), (1.20, 9.98, "glow"), (.02, 10.06, "white")], "plate", 16, start=11.25, caps=False)
    for k in range(8):                                           # shield plates that lean outwards
        with K.at(rz(45 * k)):
            with K.at(SIDE):
                K.prism([(2.10, 9.95), (2.62, 9.95), (3.02, 10.75), (3.02, 11.85), (2.62, 12.35), (2.46, 12.35), (2.62, 11.70), (2.62, 10.90)], -.60, .60, "plate", .06)
                K.prism([(2.7, 10.72), (3.10, 10.92), (3.10, 11.72), (2.85, 11.95), (2.7, 11.95)], -.36, .36, "suit", 0)
            with K.at(T(0, -3.03, 11.32)):
                bolts(K, [(x, 0, z) for x in (-.48, .48) for z in (-.44, .44)], .065)
    for k in range(8):                                           # fire irons between them
        with K.at(rz(45 * k + 22.5), SIDE):
            K.prism([(2.2, 10.2), (2.72, 10.2), (2.86, 10.6), (2.86, 11.0), (2.68, 11.2), (2.60, 10.7), (2.2, 10.5)], -.10, .10, "hot", 0)
    zr = 11.45
    K.mover("crownring", (0, 0, zr), turns=1, seconds=24)
    put(K, "crownring", .865, .905, move=(0, 0, 2.2), new=False)
    with K.on("crownring"), K.at(T(0, 0, zr)):
        coil(K, 1.86, .24, 8, "plate", "glow", 3, "bone", gap=10)
        for M in radial(4):
            with K.at(M):
                K.box((1.14, 0, 0), (1.20, .20, .16), "steel", 0)
    # the hearth column: caged fire under a heavy cap
    K.revolve([(.85, 9.98, "hot"), (.85, 10.35, "hot"), (.62, 10.60, "hot"), (.62, 10.75, "hot"), (.40, 10.75, "deep"), (.40, 12.20, "white"), (.62, 12.20, "deep"), (.74, 12.32, "plate"), (.74, 12.62, "plate"), (.52, 12.86, "plate"), (.34, 12.86, "steel"), (.30, 12.985, "steel"), (.02, 12.985, "steel")], "plate", 8, start=22.5, caps=False)
    for M in radial(4, 22.5):
        with K.at(M):
            K.box((.56, 0, 11.45), (.14, .20, 1.6), "deep", 0)
    hoop(K, .38, .70, 11.28, 11.62, "steel", 8, 0, 22.5)


for name, a in (("lamp_hall", .945), ("lamp_wall", .955), ("lamp_gate", .97), ("lamp_bastion", .935), ("lamp_crown", .962)):
    light(K, name, a, (0, 0, 2))
with K.at(C):
    one = lambda c: 0
    with lamps(K, "lamp_hall"):
        ground(); count(K, "ground")
        with pieces(K, "lane", .14, .19, one, sink=1.0, dur=.05):
            lane(); count(K, "lane")
        with pieces(K, "tunnel", .50, .60, lambda c: c.y < -4.5, out=0, sink=4.6, dur=.06):
            tunnel_(); count(K, "tunnel")
    with lamps(K, "lamp_bastion"), pieces(K, "bastion", .02, .18, sectors(4, start=45), sink=10, dur=.08):
        bastions(); count(K, "bastions")
    with lamps(K, "lamp_wall"):
        with pieces(K, "fortress", .17, .27, one, sink=5.8, dur=.10):
            fortress()
        with pieces(K, "wall", .27, .46, sectors(8, (3.6,)), out=1.6, up=.7):
            walls(); count(K, "walls")
        with pieces(K, "stairs", .47, .50, one, out=1, up=1, dur=.03):
            stairs(); count(K, "stairs")
    with lamps(K, "lamp_gate"):
        with pieces(K, "house", .44, .53, lambda c: (c.y > 0, c.z > 4.4), out=1.8, up=.8, dur=.05):
            gatehouse(180, 2.7, 2.75, 5.0, 5.15)
            gatehouse(0, 2.7, 2.75, 5.0, 5.15); count(K, "gatehouses")
        with pieces(K, "portal", .60, .68, lambda c: c.z > 3.6, out=1.5, up=.8, dur=.05):
            portal(); count(K, "portal")
    with pieces(K, "cornice", .52, .60, sectors(4), out=1, up=1.5):
        cornice(); count(K, "cornice")
    with lamps(K, "lamp_crown"):
        with pieces(K, "drum", .62, .76, sectors(4, (8.9,)), out=.8, up=1.8):
            drum(); count(K, "drum")
        with pieces(K, "crown", .75, .865, lambda c: 9 if hypot(c.x, c.y) < 1.5 else sectors(4)(c)[1], out=.8, up=1.8, order=lambda c, p: c):
            crown(); count(K, "crown")
    for s, side in ((-1, "l"), (1, "r")):
        with pieces(K, "desk" + side, .91, .945, one, out=1, up=1.2, dur=.035), K.at(T(s * 3.05, -GY + .35, 0)):
            desk(K, "bar" + side, w=.66, lo=-.3, hi=1.55, d=.80)
hidden(K)
K.finish(tris=(2000, 45000), box_tol=.45)
