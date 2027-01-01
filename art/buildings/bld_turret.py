"""Sentry Gun: sunken eight-sided armour ring with an ammunition block; a twin heavy gun turns in it on bones of its own and
looks to +y as the stand-in's does ("front": 180 in the mapping).

Stage clips (dow4-factions docs/building-doors.md): "build" in the order ring, block, gun carriage, barrels, lamps; "study" lights the ammunition block."""
from math import hypot
from common_votann import *

K = VKit("bld_turret", seed=19, guns=((0, 0, .64), (-.03, -.32, 1.36)), sway=14)
TOP = K.hi.z


def ring():
    P = octa(2.60)
    L3 = lambda a, z: loops3(octa(a), 0, z)
    K.loft([L3(2.36, K.lo.z), L3(2.60, -.62), L3(2.60, -.02), L3(2.50, .06), L3(2.12, .72), L3(2.12, .80), L3(1.72, .80), L3(1.66, .72), L3(1.60, .22), L3(.02, .22)],
           ["base", "base", "base", "deep", "deep", "deep", "deep", "black", "deep"], caps=(True, False))
    for i, (M, L) in enumerate(edges(P)):
        if i == 6:
            continue
        with K.at(M):                                            # sloping armour, orange every second side
            a, b = L / 2, L / 2 * 2.12 / 2.50
            slab(K, [(-a + .02, .07, .05), (a - .02, .07, .05), (b, .46, .74), (-b, .46, .74)], "suit" if i % 2 else "plate", .13, .035, .05, .12, bolts=.06)
            with K.at(T(0, 0, -.30)):
                slits(K, L * .5, .15, 4, d=.05)
    clad(K, L3(2.14, .80), L3(1.70, .80), 1, "plate", .10, .03, .035, 0, bolts=.05)
    for k in range(8):                                           # shield teeth on the rim
        if k != 2 and k != 6:
            with K.at(face(45 * k + 90, 1.92, .86)):
                K.box((0, 0, .06), (.62, .26, .16), "bone" if k % 2 == 0 else "steel", 0)


def block():
    """Ammunition and power block at the side."""
    P = cham(2.10, 2.70, .62, -3.17, 0)
    tiers(K, P, [(.12, K.lo.z, "base"), (0, -.62, "base"), (0, -.02, "base"), (.10, .06, "deep"), (.42, .70, "deep"), (.42, .82, "deep")], foot=True)
    clad(K, loops3(P, .09, .07), loops3(P, .41, .70), [2, 1, 1, 1, 2, 1, 2, 1], lambda i, s: "suit" if i % 2 else "plate", .12, .03, .045, .10, bolts=.05, skip=(2,))
    with K.at(T(-3.35, 0, .82)):
        fan(K, .52, 7, .16, "plate")
    with K.at(face(270, 4.22, -.32)):
        slits(K, 1.2, .16, 5, d=.04)
    for s in (-1, 1):
        with K.at(T(-2.45, s * .72, .74)):
            K.box((0, 0, .12), (.62, .52, .36), "suit", .05)
            K.box((0, 0, .32), (.40, .30, .10), "steel", 0)
        pipe(K, [(-2.45, s * .36, .92), (-2.0, s * .36, .92), (-1.75, s * .36, .72)], .08, "hot", 8)


def body():
    K.revolve([(1.28, .24), (1.28, .36), (1.10, .46), (.90, .46), (.80, .62), (.80, .74)], "steel", 16, start=11.25)
    for k in range(8):
        with K.at(rz(45 * k)):
            bolts(K, [(1.18, 0, .42)], .06, normal=(0, 0, 1))
    P = [(-.62, -.95), (.62, -.95), (.86, -.62), (.86, .20), (.52, .72), (-.52, .72), (-.86, .20), (-.86, -.62)]
    tiers(K, P, [(.10, .70, "deep"), (.0, .80, "deep"), (.0, 1.05, "deep"), (.26, 1.62, "deep"), (.32, 1.66, "deep")], foot=True)
    lo, hi = loops3(P, 0, 1.04), loops3(P, .25, 1.60)
    clad(K, lo, hi, 1, lambda i, s: "suit" if i in (0, 2, 6) else "plate", .10, .025, .04, .08, bolts=.04, skip=(4,))
    with K.at(rz(0), T(0, -.95, 1.32), rx(-24)):                 # sign on the back
        crest(K, .40, "bone", .14)
    with K.at(T(0, -.42, 1.64)):                                 # hatch and sight
        K.revolve([(.34, 0), (.34, .10), (.26, .17), (.10, .19)], "plate", 8, start=22.5)
        K.box((0, 0, .20), (.26, .06, .05), "steel", 0)
    K.box((0, .16, 1.74), (.34, .40, .22), "black", 0)
    K.box((0, .37, 1.76), (.24, .04, .10), "cyan", 0)
    K.cyl((.0, -.72, 1.6), (.0, -.72, TOP), .028, "steel", n=6, bevel=0)
    for s in (-1, 1):                                            # trunnion arms, feed drums
        with K.at(SIDE):
            K.prism([(.62, .80), (.62, 1.30), (.38, 1.62), (.10, 1.62), (-.25, 1.35), (-.25, .80)], s * .98 - .13, s * .98 + .13, "plate", .05)
        K.cyl((s * .84, -.32, 1.36), (s * 1.16, -.32, 1.36), .20, "steel", n=8, bevel=.04)
        with K.at(T(s * .98, -.80, 1.22)):
            K.revolve([(.22, -.30), (.27, -.25), (.27, .25), (.22, .30)], "suit", 8, start=22.5)
            hoop(K, .25, .29, -.06, .06, "steel", 8, 0, 22.5)


def guns():
    with K.at(T(-.03, -.32, 1.36), scale(1.18, 1.18, 1.22)):
        for s in (-1, 1):
            with K.at(T(s * .50, 0, 0)):
                with K.at(SIDE):                                 # outline (-y, z): receiver
                    K.loft([[(.34, -.18, x), (.34, .12, x), (.18, .24, x), (-.62, .24, x), (-.98, .12, x), (-.98, -.16, x), (-.70, -.26, x), (.14, -.26, x)] for x in (-.20, .20)], "plate")
                    K.loft([[(.10, -.10, x), (.10, .10, x), (-.52, .10, x), (-.62, .02, x), (-.62, -.10, x)] for x in (-.235, .235)], "suit")
                for x in (-.105, .105):
                    barrel(K, (x, .92, 0), 1.42, .074, n=8)
                K.box((0, .30, .27), (.18, .56, .07), "bone", 0)
                K.box((0, 1.16, -.17), (.24, .56, .10), "deep", 0)
        K.cyl((-.95, 0, 0), (.95, 0, 0), .13, "steel", n=8, bevel=.02)
        with K.at(T(0, .52, 0)):                                 # shield between the guns
            K.box((0, 0, 0), (.62, .16, .44), "plate", 0)
            K.box((0, .10, .04), (.30, .05, .12), "cyan", 0)


for name, a in (("lamp_a", .935), ("lamp_b", .955)):
    light(K, name, a, (0, 0, 1))
one = lambda c: 0
with lamps(K, "lamp_a"):
    with pieces(K, "ring", .0, .40, lambda c: 9 if hypot(c.x, c.y) < .6 else sectors(8)(c)[1], out=1.0, up=.9, dur=.06, order=lambda c, p: (c != 9, -p.y)):
        ring(); count(K, "ring")
    with pieces(K, "block", .40, .54, lambda c: c.z > .7, out=1.0, up=1.2, dur=.07):
        block(); count(K, "block")
        with K.at(T(-3.35, 0, .55)):
            study(K, "eye0", (0, -1.14, 0), (.62, .06, .20), (0, -.05, 0))
            study(K, "eye1", (0, 1.14, 0), (.62, .06, .20), (0, .05, 0))
put(K, "bone_aim_horiz", .56, .68, move=(0, 0, 1.6), new=False)
put(K, "bone_aim_vert", .72, .84, move=(0, 1.3, .5), new=False)
with K.on("bone_aim_horiz"), K.at(scale(1.18, 1.18, 1.0)):
    body(); count(K, "body")
with K.on("bone_aim_vert"):
    guns(); count(K, "guns")
hidden(K)
K.finish(tris=(2000, 25000))
