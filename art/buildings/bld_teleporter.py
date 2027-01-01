"""Teleport Crest Array: eight claw-shaped crests round a shining pad; they carry a fixed ring, a second ring turns inside it.

Stage clips (dow4-factions docs/building-doors.md): "build" in the order slab, approaches, crests, ring, inner ring, lamps; "work" and "study" draw rings of light
up from the pad into the turning ring."""
from common_votann import *

K = VKit("bld_teleporter", seed=13)
TOP = K.hi.z
C = T(0, -.02, 0)


def ground():
    K.revolve([(2.6, K.lo.z), (2.6, -.9), (3.6, -.5)], "base", 8, start=22.5)       # deep foundation, below the ground
    P = octa(5.78)
    tiers(K, P, [(.1, -.8, "base"), (0, -.3, "base"), (0, .22, "base"), (.14, .34, "base"), (.44, .34, "deep"), (.44, .44, "deep")], foot=True)
    q = inset(P, .44)
    clad(K, loops3(q, 0, .44), loops3(q, 1.12, .44), 3, "plate", .06, .035, .02, 0)
    q = inset(P, 1.62)
    tiers(K, q, [(0, .4, "base"), (0, .84, "base"), (.10, .94, "base"), (.26, .94, "deep"), (.26, 1.0, "deep")])
    for i, (M, L) in enumerate(edges(q, .66)):
        if i not in (0, 4):
            with K.at(M):
                with K.at(T(0, 0, -.18)):
                    knot(K, L * .98, .36, d=.05, period=2.2)
    for i, (M, L) in enumerate(edges(P, .02)):
        if i not in (0, 4):
            with K.at(M):
                slits(K, L * .5, .18, 7, "cyan", "steel", d=.05)
    a, b = loops3(octa(3.88), 0, 1.0), loops3(octa(2.72), 0, 1.0)
    clad(K, a, b, 2, lambda i, s: "plate", .07, .035, .025, .0, bolts=.045)
    # the pad
    K.revolve([(2.72, .95, "steel"), (2.72, 1.12, "steel"), (2.60, 1.20, "steel"), (2.42, 1.20, "steel"), (2.36, 1.12, "cyan"), (2.18, 1.12, "cyan"), (2.12, 1.20, "plate"), (1.62, 1.24, "plate"), (1.56, 1.16, "cyan"), (1.44, 1.16, "cyan"), (1.40, 1.24, "steel"), (.95, 1.26, "steel"), (.90, 1.18, "cyan"), (.02, 1.20, "cyan")], "steel", 24, caps=False)
    for k in range(8):
        with K.at(rz(45 * k)):
            K.box((0, -1.86, 1.235), (.12, .46, .03), "bone", 0)
            K.box((0, -1.18, 1.27), (.20, .30, .04), "suit", 0)
    for k in range(3):
        with K.at(rz(60 * k)):
            K.box((0, 0, 1.21), (.08, 1.8, .06), "steel", 0)


def approaches():
    for a in (0, 180):
        with K.at(face(a, 4.1)):
            K.box((0, -.55, .55), (2.9, 1.9, .9), "deep", .08)
            K.box((0, -.55, 1.0), (2.5, 1.85, .10), "steel", 0)
            ramp(K, 2.5, 1.18, 1.04, "base", 6, y=1.50, below=.7)
            for s in (-1, 1):                                    # blocks with capacitors beside the ramp
                with K.at(T(s * 1.72, -1.2, 0)):
                    K.box((0, 0, .72), (.86, 2.3, 1.5), "plate", .16)
                    for y in (-.72, 0, .72):
                        with K.at(T(0, y, 1.46)):
                            K.revolve([(.30, 0), (.30, .10), (.24, .16), (.24, .22)], "steel", 8, start=22.5)
                            K.revolve([(.19, .2), (.19, .44)], "cyan", 8, start=22.5)
                            K.revolve([(.24, .42), (.27, .47), (.27, .58), (.18, .66)], "steel", 8, start=22.5)
                    with K.at(T(0, -1.15, .80)):
                        crest(K, .62, "bone", .06)
                    with K.at(rz(90 * s), T(0, -.43, .72)):
                        with K.at(UP):
                            cplate(K, cham(1.9, .95, .18), .09, "suit", .04)
                        bolts(K, [(x, -.09, z) for x in (-.76, .76) for z in (-.3, .3)], .06)


def claws():
    out = [(3.85, .5), (5.15, .5), (5.55, 1.25), (5.62, 2.55), (5.10, 3.95), (4.15, 4.95), (3.35, TOP), (3.15, TOP - .22), (3.80, 4.45), (4.40, 3.40), (4.52, 2.35), (4.20, 1.55), (3.85, 1.3)]
    for k in range(8):
        with K.at(rz(45 * k + 22.5)):
            with K.at(SIDE):
                K.prism(out, -.36, .36, "plate", .07)
                K.prism([(5.0, 1.35), (5.70, 1.40), (5.76, 2.52), (5.28, 3.78), (4.75, 3.40), (5.0, 2.45)], -.23, .23, "suit", .04)
                K.prism([(4.85, .42), (5.45, .42), (5.62, .75), (5.62, 1.10), (4.85, 1.10)], -.46, .46, "steel", .06)
                K.prism([(4.30, 2.0), (4.58, 2.0), (4.62, 2.5), (4.34, 3.36), (4.16, 3.30), (4.36, 2.5)], -.14, .14, "cyan", 0)
                K.prism([(4.42, 3.98), (4.72, 4.30), (4.10, 4.90), (3.90, 4.62)], -.41, .41, "bone", .03)
            with K.at(T(0, -3.16, TOP - .30), rx(38)):           # emitter
                K.revolve([(.20, -.34), (.24, -.20), (.24, .02)], "steel", 8, start=22.5)
                K.revolve([(.15, -.52), (.17, -.30)], "cyan", 8, start=22.5)
            for s in (-1, 1):
                bolts(K, [(s * .36, -u, z) for u, z in ((4.62, .95), (5.18, 1.32), (5.05, 3.55))], .085, normal=(s, 0, 0))


def rings():
    z = 3.05
    with K.at(T(0, 0, z)):
        coil.__wrapped__(K, 3.98, .27, 16, "plate", "cyan", 2, "steel", start=11.25, gap=5)
    K.mover("inner", (0, 0, z), turns=1, seconds=24)
    put(K, "inner", .74, .82, move=(0, 0, 3), new=False)
    with K.on("inner"), K.at(T(0, 0, z + .02)):
        coil(K, 3.05, .19, 12, "steel", "cyan", 2, "bone", gap=8, accent="suit")
        for M in radial(4):                                      # inner crests that point at the pad
            with K.at(M, SIDE):
                K.prism([(2.9, .16), (2.9, -.16), (2.1, -.62), (1.95, -.56), (2.5, .10)], -.13, .13, "plate", 0)
                K.prism([(2.12, -.56), (1.98, -.50), (1.72, -.86)], -.06, .06, "cyan", 0)


def beam():
    for k in range(3):                                           # under the pad when idle
        K.part(f"beam{k}", (0, 0, .7))
        for clip, secs in (("work", 1.2), ("study", 3.0)):
            f = lambda u: dict(move=(0, 0, .35 + 2.3 * u), size=(1.25 - .55 * u, 1.25 - .55 * u, 1 if u < .98 else NO))
            a = k / 3
            K.key(clip, f"beam{k}", (0, f(a)), ((1 - a) * secs - .04, f(.99)), ((1 - a) * secs, dict(move=(0, 0, -.1), size=NO)), ((1 - a) * secs + .04, f(0)), (secs + .08, f(a)), ease=False)
        with K.on(f"beam{k}"), K.at(T(0, 0, .7)):
            hoop(K, 1.50, 1.66, -.05, .05, "cyan", 24)


for name, a in (("lamp_a", .935), ("lamp_b", .955)):
    light(K, name, a, (0, 0, 1))
one = lambda c: 0
with K.at(C):
    with lamps(K, "lamp_a"):
        ground(); count(K, "ground")
        with pieces(K, "way", .05, .20, lambda c: (c.y < 0, c.x > 0), out=1.5, up=1.5, dur=.06):
            approaches(); count(K, "approaches")
    with lamps(K, "lamp_b"):
        with pieces(K, "claw", .18, .58, sectors(8, start=22.5), sink=K.hi.z + .2, dur=.10):
            claws(); count(K, "claws")
        with pieces(K, "ring", .58, .74, sectors(4), out=2.5, up=2, dur=.08):
            rings(); count(K, "rings")
    beam()
hidden(K)
K.finish(tris=(2000, 45000))
