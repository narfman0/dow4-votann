"""Bulwark Emplacement: battered eight-sided bunker with firing slits; a low armoured turret with two heavy guns on top. It has a
yaw and a pitch bone of its own (bone_aim_horiz, bone_aim_vert); the guns look to -y.

Stage clips (dow4-factions docs/building-doors.md): "build" in the order slab, walls, deck, turret, guns, lamps; "study" lights the eyes at the spurs."""
from math import hypot
from common_votann import *

CX, CY = .075, .085
K = VKit("bld_bunker", seed=21, guns=((CX, CY, 3.0), (CX, CY - .55, 4.05)), sway=14)
TOP = K.hi.z
P = cham(6.40, 7.10, 1.95)


def bunker():
    tiers(K, P, [(0, K.lo.z, "base"), (0, .16, "base"), (.10, .28, "base"), (.22, .28, "deep"), (.22, .40, "deep"), (.78, 2.30, "deep"), (.78, 2.46, "deep")], foot=True)
    q = inset(P, .22)
    A, B = loops3(q, 0, .42), loops3(q, .55, 2.28)
    m = lambda t: [a.lerp(b, t) for a, b in zip(A, B)]
    n = [3, 1, 3, 1] * 2
    clad(K, A, m(.46), n, "plate", .20, .035, .07, .16, bolts=.065)
    clad(K, m(.74), B, n, lambda i, s: "suit" if s == n[i] // 2 else "plate", .20, .035, .06, .10, bolts=.05)
    lo, hi = m(.46), m(.74)
    for i in range(8):                                           # the ring of firing slits
        for s in range(n[i]):
            u, v = s / n[i], (s + 1) / n[i]
            j = (i + 1) % 8
            M, r = onquad([lo[i].lerp(lo[j], u), lo[i].lerp(lo[j], v), hi[i].lerp(hi[j], v), hi[i].lerp(hi[j], u)])
            w = r[1].x - r[0].x
            with K.at(M, rx(-90)):
                if s == n[i] // 2:
                    slits(K, w * .92, .46, 3, "glow", "plate", d=.20)
                    if i % 2 == 0:
                        for x in (-.18, .18):
                            K.cyl((x, 0, 0), (x, -.62, 0), .055, "steel", n=8)
                            K.cyl((x, -.50, 0), (x, -.66, 0), .08, "black", n=8)
                else:
                    with K.at(UP):
                        cplate(K, cham(w * .94, .46, .10), .12, "plate", .04)
                    bolts(K, [(x * w, -.12, 0) for x in (-.3, .3)], .06)
    for i in (1, 3, 5, 7):                                       # spurs at the corners
        M, L = edges(P)[i]
        with K.at(M, SIDE):
            K.prism([(-1.2, .1), (.10, .1), (.10, .80), (-.12, 1.05), (-.95, 2.62), (-1.2, 2.62)], -.36, .36, "plate", .07)
            K.prism([(-.75, 1.30), (-.17, 1.30), (-.72, 2.34), (-1.0, 2.34)], -.22, .22, "suit", .03)
        with K.at(M):
            study(K, f"eye{i}", (0, -.115, .56), (.44, .06, .22), (0, -.05, 0))
    with K.at(face(180, 3.55)):                                  # door at the back
        with K.at(T(0, .22, .30)):
            gate(K, 1.05, 1.30, .34, "suit", t=.24, shut=.12)


def deck():
    q = inset(P, .78)
    tiers(K, q, [(.02, 2.24, "plate"), (-.20, 2.40, "plate"), (-.20, 2.46, "plate"), (-.12, 2.50, "plate"), (-.12, 2.80, "plate"), (-.24, 2.86, "plate"), (-.24, 2.98, "plate"), (-.10, 3.08, "plate"), (.36, 3.08, "deep"), (.40, 2.98, "deep")])
    for M, L in edges(inset(q, -.125), 2.50):
        with K.at(M):
            knot(K, L + .02, .30, d=.05, period=2.3)
    clad(K, loops3(q, .02, 3.08), [Vector((p.x, p.y, 3.08)) for p in map(Vector, octa(1.92))], [2, 1, 2, 1] * 2, "plate", .06, .04, .025, 0, bolts=.045)
    for k in (45, 135, 225, 315):
        with K.at(rz(k), T(0, -2.42, 3.10)):
            merlon(K, 1.05, .52, .26, "plate", .20)
    K.revolve([(1.86, 2.96), (1.86, 3.14), (1.74, 3.22), (1.58, 3.22), (1.54, 3.10)], "steel", 16, start=11.25)


def turret():
    """Turning part, in a frame that looks to -y."""
    S = [(-.95, -1.55), (.95, -1.55), (1.62, -.88), (1.62, .80), (1.05, 1.50), (-1.05, 1.50), (-1.62, .80), (-1.62, -.88)]
    tiers(K, S, [(.35, 3.16, "deep"), (.0, 3.42, "deep"), (.0, 3.86, "deep"), (.52, 4.66, "deep"), (.58, 4.70, "deep")], foot=True)
    clad(K, loops3(S, .34, 3.18), loops3(S, .01, 3.41), 1, "steel", .05, .03, .02, 0)
    clad(K, loops3(S, 0, 3.44), loops3(S, 0, 3.85), 1, "plate", .13, .03, .05, .08, bolts=.05, skip=(0,))
    clad(K, loops3(S, 0, 3.87), loops3(S, .51, 4.65), 1, lambda i, s: "suit" if i in (2, 6, 4) else "plate", .13, .03, .05, .12, bolts=.05, skip=(0,))
    with K.at(face(180, 1.50, 4.30), T(0, .26, 0), rx(-33)):
        crest(K, .56, "bone", .19)
    K.box((0, -1.32, 4.05), (1.0, .60, .92), "deep", .10)        # mantlet housing
    for s in (-1, 1):
        with K.at(SIDE):
            K.prism([(.4, 3.4), (1.46, 3.4), (1.62, 3.75), (1.46, 4.55), (.9, 4.72), (.4, 4.72)], s * .62 - .10, s * .62 + .10, "plate", .04)
    # hatch, sight, rangefinder and stacks at the back
    with K.at(T(.42, .25, 4.70)):
        K.revolve([(.42, 0), (.42, .14), (.32, .24), (.12, .26)], "plate", 8, start=22.5)
        K.box((0, 0, .27), (.30, .07, .06), "steel", 0)
    K.box((-.55, -.35, 4.84), (.36, .50, .32), "black", 0)
    K.box((-.55, -.61, 4.86), (.26, .05, .16), "cyan", 0)
    for s in (-1, 1):
        with K.at(T(s * .72, 1.02, 4.45)):
            stack(K, .23, 1.35, "plate", 8, ribs=0, bands=2)
    with K.at(T(0, .92, 0)):                                     # mast with the ranging ring
        K.revolve([(.30, 4.6), (.30, 4.9), (.16, 5.02), (.13, 5.55), (.22, 5.62), (.22, 5.74), (.10, 5.80)], "steel", 8, start=22.5)
        z = TOP - .50
        with K.at(T(0, 0, z), UP):
            hoop(K, .34, .50, -.08, .08, "bone", 8, .03, 22.5)
            hoop(K, .29, .36, -.05, .05, "cyan", 8, 0, 22.5)
            K.revolve([(.12, -.10), (.15, 0), (.12, .10)], "steel", 8)
            for M in radial(4):
                with K.at(M):
                    K.box((.22, 0, 0), (.24, .05, .06), "steel", 0)
        K.box((0, 0, z - .55), (.12, .12, .20), "steel", 0)


def guns():
    """Pitching part: two long guns in a common mantlet."""
    with K.at(T(0, -.55, 4.05)):
        K.cyl((-.52, -.55, 0), (.52, -.55, 0), .36, "steel", n=12, bevel=.05)
        for s in (-1, 1):
            with K.at(T(s * .27, 0, 0), rz(180)):
                K.box((0, .86, 0), (.44, .62, .50), "plate", .08)
                K.box((0, .92, .27), (.22, .40, .08), "bone", 0)
                barrel(K, (0, 1.10, 0), 2.10, .135, n=10)
                for k in range(3):                               # accelerator rings
                    with K.at(T(0, 1.72 + .27 * k, 0), rx(90)):
                        hoop(K, .12, .225, -.045, .045, "suit" if k % 2 else "deep", 8, 0, 22.5)
                    with K.at(T(0, 1.855 + .27 * k, 0), rx(90)):
                        hoop(K, .10, .155, -.05, .05, "glow", 8, 0, 22.5)


for name, a in (("lamp_a", .935), ("lamp_b", .955)):
    light(K, name, a, (0, 0, 1))
one = lambda c: 0
with K.at(T(CX, CY, 0)):
    with lamps(K, "lamp_a"), pieces(K, "wall", .0, .46, lambda c: (-1, 0) if hypot(c.x - CX, c.y - CY) < .8 and c.z < 2.4 else (c.z > 1.45, sectors(8)(c)[1]), out=1.3, up=.8, dur=.06):
        bunker(); count(K, "bunker")
    with lamps(K, "lamp_b"), pieces(K, "deck", .46, .66, lambda c: 9 if hypot(c.x - CX, c.y - CY) < .9 else sectors(4, start=45)(c)[1], out=.8, up=1.4, dur=.06, order=lambda c, p: (c != 9, c)):
        deck(); count(K, "deck")
    put(K, "bone_aim_horiz", .67, .77, move=(0, 0, 2.4), new=False)
    put(K, "bone_aim_vert", .80, .90, move=(0, -2.0, .3), new=False)
    with K.on("bone_aim_horiz"):
        turret(); count(K, "turret")
    with K.on("bone_aim_vert"):
        guns(); count(K, "guns")
hidden(K)
K.finish(tris=(2000, 25000))
