"""Shared parts of the Leagues of Votann buildings (own design): thick bevelled armour over a dark body, knot bands in bone,
hexagonal gates, coils, stacks, drills, cranes.

Wall parts are drawn in a wall frame: x to the right, z up, -y out of the wall, seen from outside. edges(outline) gives the
frame of every side of a plan. Plans run counter-clockwise and begin with the side at -y; sides of an eight-cornered plan:
0 = -y, 1, 2 = +x, 3, 4 = +y (door side), 5, 6 = -x, 7."""
import json
from kit import *
import kit as _kit

UP = rx(90)                                                   # outline (x, z) of a wall frame, pulled out of the wall
SIDE = Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))   # outline (outwards, z), pulled across
SOURCE = "inquisition"                                        # whose models give box and aim bones


class VKit(Kit):
    """Kit on the box of a stand-in. like = the stand-in (default: the same name); tall = factor on its height;
    guns = (yaw pivot, pitch pivot): own aim bones for a building whose stand-in has none."""
    lod = .30

    def __init__(self, model, like=None, tall=1.0, seed=1, guns=None, sway=0):
        self.race, self.model, like = "votann", model, like or model
        self.repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))       # out/remake/ of whichever checkout it was copied to
        self.out = f"{self.repo}/out/remake/{model}"
        os.makedirs(self.out, exist_ok=True)
        self.rng, self.t0 = random.Random(seed), time.time()
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.S = bpy.context.scene
        txt = re.sub(r"^\s*//.*$", "", open(f"{_kit.WS}/dow4-{SOURCE}/pack/mapping.json", encoding="utf-8").read(), flags=re.M)
        self.map = json.loads(txt)["models"][like]
        self.clips = [c for k in ("idle", "fire", "move", "melee", "die") for c in self.map.get(k, [])]
        self.aim = [b for a in self.map.get("aim", []) for b in [a["yaw"]] + list(a.get("pitch", []))]
        home, self.repo, self.model = self.repo, f"{_kit.WS}/dow4-{SOURCE}", like
        self._read_old()
        self.repo, self.model = home, model
        self.hi.z = self.lo.z + (self.hi.z - self.lo.z) * tall
        self.size, self.mid = self.hi - self.lo, (self.lo + self.hi) / 2
        self.mats, self.mat_index = [], {}
        self.bm = bmesh.new()
        self.lay = self.bm.verts.layers.int.new("bone")
        self.bones = ["remake_static"]
        self._bone, self._m = 0, Matrix()
        self.movers, self.childs, self.stages = {}, {}, {}
        if guns:
            self.mover("bone_aim_horiz", guns[0], sway=sway, seconds=14)
            self.mover("bone_aim_vert", guns[1], seconds=14)
            self.childs["bone_aim_vert"] = "bone_aim_horiz"
        palette(self)

    def _own_clip(self, arm):
        if self.childs:
            bpy.ops.object.mode_set(mode="EDIT")
            for a, b in self.childs.items():
                arm.data.edit_bones[a].parent = arm.data.edit_bones[b]
            bpy.ops.object.mode_set(mode="OBJECT")
        super()._own_clip(arm)

    def mover(self, name, pivot, **k):
        """As in the kit, but the pivot is given in the current frame."""
        return super().mover(name, self._m @ Vector(pivot), **k)

    def box(self, c, size, mat, bevel=.03, rot=None, seg=1, taper=1.0):
        super().box(c, size, mat, 0 if min(size) < self.lod else bevel, rot, seg, taper)


# ---- colours --------------------------------------------------------------------------------------------------------------
def soot(K, much):
    """Rain and soot runs on steep faces, stains on top faces."""
    def fn(n, l, col):
        def noise(sx, sz, scale, off):
            m, t = n.new("ShaderNodeMapping"), n.new("ShaderNodeTexNoise")
            m.inputs["Scale"].default_value, m.inputs["Location"].default_value = (sx, sx, sz), off
            t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = scale, 4
            l.new(co.outputs["Object"], m.inputs["Vector"]); l.new(m.outputs[0], t.inputs["Vector"])
            return t.outputs[0]

        def ramp(v, a, b, c=0.0, e=1.0):
            r = n.new("ShaderNodeMapRange")
            for i, q in enumerate((a, b, c, e)):
                r.inputs[i + 1].default_value = q
            l.new(v, r.inputs[0])
            return r.outputs[0]

        def mul(a, b):
            x = n.new("ShaderNodeMath"); x.operation = "MULTIPLY"
            l.new(a, x.inputs[0]); l.new(b, x.inputs[1])
            return x.outputs[0]

        def dark(f, c, q):
            x = n.new("ShaderNodeMix"); x.data_type, x.blend_type = "RGBA", "MULTIPLY"
            l.new(f, x.inputs[0]); l.new(c, x.inputs[6]); x.inputs[7].default_value = (*q, 1)
            return x.outputs[2]
        co, ge, sp, ab = (n.new("ShaderNode" + k) for k in ("TexCoord", "NewGeometry", "SeparateXYZ", "Math"))
        l.new(ge.outputs["Normal"], sp.inputs[0])
        ab.operation = "ABSOLUTE"; l.new(sp.outputs[2], ab.inputs[0])
        f = 40 / K.size.length
        col = dark(mul(ramp(ab.outputs[0], .9, .5), ramp(noise(1, .05, f * 1.6, (3, 1, 2)), .5, .68, 0, much)), col, (.45, .42, .40))
        return dark(mul(ramp(sp.outputs[2], .5, .8), ramp(noise(1, 1, f, (7, 2, 5)), .48, .66, 0, much)), col, (.55, .52, .50))
    return fn


def palette(K):
    k = 9.0 / K.size.length
    def m(name, c, lo=.88, high=None, much=.42, **o):
        K.mat(name, c, low=tuple(x * lo for x in c), high=high or tuple(min(255, x * 1.25 + 12) for x in c),
              **{**dict(scale=k * 2, bump=.05, dirt=.66, wear=.95), **o}, extra=soot(K, much) if much else None)
    m("plate", (98, 105, 113), high=(158, 168, 176), rough=.42, metal=.35)            # first army colour
    m("suit", (200, 98, 30), high=(236, 156, 92), rough=.5, metal=.05)              # second
    m("bone", (204, 190, 162), high=(228, 218, 196), rough=.55, much=.35)           # third
    m("deep", (64, 69, 76), high=(104, 110, 118), rough=.5, metal=.35)              # body under the armour
    m("black", (46, 48, 53), high=(84, 88, 94), rough=.55, metal=.2, much=0, wear=.6)
    m("steel", (134, 140, 146), high=(196, 202, 208), rough=.34, metal=.55, much=.4)
    m("base", (92, 90, 86), high=(140, 136, 128), rough=.8, bump=.4, much=.7)       # poured foundation
    m("hot", (150, 82, 48), high=(196, 130, 84), rough=.45, metal=.45, much=.5)     # heat-stained metal by the fires
    K.mat("glow", (255, 134, 44), low=(255, 104, 24), high=(255, 170, 84), rough=.4, bump=0, scale=k * 5, glow=1.0, dirt=0, wear=0)
    K.mat("forge", (255, 76, 10), low=(255, 54, 4), high=(255, 104, 24), rough=.4, bump=0, scale=k * 5, glow=1.0, dirt=0, wear=0)      # glows redder than "glow", which is pale in the game
    K.mat("white", (255, 196, 120), low=(255, 170, 84), rough=.4, bump=0, scale=k * 5, glow=1.0, dirt=0, wear=0)
    K.mat("cyan", (104, 214, 232), low=(60, 170, 200), high=(190, 246, 255), rough=.3, bump=0, scale=k * 5, glow=1.0, dirt=0, wear=0)


def count(K, note=""):
    """Triangles by material into the log, and since the last call."""
    from collections import Counter
    c, n = Counter(), list(K.mat_index)
    for f in K.bm.faces:
        c[n[f.material_index]] += len(f.verts) - 2
    t = sum(c.values())
    print("NEW part", note, t - getattr(K, "_was", 0), "of", t)
    K._was = t


# ---- plans and frames --------------------------------------------------------------------------------------------------------
def cham(w, d, c, cx=0.0, cy=0.0):
    """Rectangle with its corners cut at 45 degrees."""
    x, y = w / 2, d / 2
    return [(cx + a, cy + b) for a, b in ((-x + c, -y), (x - c, -y), (x, -y + c), (x, y - c), (x - c, y), (-x + c, y), (-x, y - c), (-x, -y + c))]


def octa(a, cx=0.0, cy=0.0):
    r = a / cos(radians(22.5))
    return [(cx + x, cy + y) for x, y in ngon(8, r, -112.5)]


def hexa(a, cx=0.0, cy=0.0):
    """Hexagon with sides at -y and +y, a from the middle."""
    r = a / cos(radians(30))
    return [(cx + x, cy + y) for x, y in ngon(6, r, -120)]


def edges(poly, z=0.0):
    """[(wall frame in the middle of the side, its length)] for a counter-clockwise plan."""
    out = []
    for i in range(len(poly)):
        a, b = Vector(poly[i][:2]), Vector(poly[(i + 1) % len(poly)][:2])
        e = (b - a).normalized()
        m = (a + b) / 2
        out.append((Matrix(((e.x, -e.y, 0, m.x), (e.y, e.x, 0, m.y), (0, 0, 1, z), (0, 0, 0, 1))), (b - a).length))
    return out


def face(ang, r, z=0.0):
    return rz(ang) @ T(0, -r, z)


def loops3(poly, d, z):
    return [Vector((p[0], p[1], z)) for p in (inset(poly, d) if d else [Vector(q) for q in poly])]


def tiers(K, poly, steps, cap=True, foot=False):
    """Stepped solid: steps = [(inset, z, material of the band leading here), ...], sharp corners."""
    K.loft([loops3(poly, d, z) for d, z, *_ in steps], [s[2] for s in steps[1:]], caps=(foot, cap))


def cut(poly, c):
    """Every corner of a convex outline cut off by c."""
    out, n = [], len(poly)
    for i in range(n):
        a, b, e = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        out += [b + (a - b).normalized() * min(c, (a - b).length * .4), b + (e - b).normalized() * min(c, (e - b).length * .4)]
    return out


# ---- armour ------------------------------------------------------------------------------------------------------------------
def cplate(K, poly, d, mat, b=.05, sink=.04):
    """Thick plate with one broad chamfer: convex outline in the local xy plane, growing along +z."""
    q = inset(poly, b)
    K.loft([[(p[0], p[1], -sink) for p in poly], [(p[0], p[1], d - b) for p in poly], [(p[0], p[1], d) for p in q]], mat)


def onquad(P):
    """Flat 3D outline -> (matrix with z = its outside, outline in that plane)."""
    P = [Vector(p) for p in P]
    o = sum(P, Vector()) / len(P)
    nrm = sum(((P[i] - o).cross(P[(i + 1) % len(P)] - o) for i in range(len(P))), Vector()).normalized()
    x = (P[1] - P[0]).normalized()
    y = nrm.cross(x)
    return Matrix.Translation(o) @ Matrix((x, y, nrm)).transposed().to_4x4(), [Vector(((p - o).dot(x), (p - o).dot(y))) for p in P]


def slab(K, P, mat, t=.15, gap=.06, b=.05, c=.12, bolts=0.0, sink=.04, at=.0):
    """Armour plate over a flat 3D field; bolts = radius of the bolts in its corners."""
    M, q = onquad(P)
    q = inset(q, gap)
    with K.at(M):
        cplate(K, cut(q, c) if c else q, t, mat, b, sink)
        if bolts:
            K_bolts(K, [(p.x, p.y, t) for p in inset(q, at or (c * .5 + bolts * 1.9))], bolts, "steel", (0, 0, 1))


def clad(K, lo, hi, n=1, mat="plate", t=.15, gap=.06, b=.05, c=.12, bolts=0.0, skip=()):
    """Armour on a ring of flat fields between two loops of 3D points. n = plates per side (number or list), mat = name or
    fn(side, plate) -> name or None."""
    N = len(lo)
    for i in range(N):
        if i in skip:
            continue
        j, k = (i + 1) % N, n[i] if isinstance(n, (list, tuple)) else n
        for s in range(k):
            m = mat(i, s) if callable(mat) else mat
            if m:
                u, v = s / k, (s + 1) / k
                slab(K, [lo[i].lerp(lo[j], u), lo[i].lerp(lo[j], v), hi[i].lerp(hi[j], v), hi[i].lerp(hi[j], u)], m, t, gap, b, c, bolts)


def frame(K, outer, inner, d0, d1, mat, b=.05):
    """Plate with a hole: two outlines with equally many corners, in the local xy plane, from d0 to d1."""
    def L(poly, e, z):
        return [(p[0], p[1], z) for p in (inset(poly, e) if e else poly)]
    a, c = L(inner, 0, d0), L(outer, 0, d0)
    K.loft([a, L(inner, 0, d1 - b), L(inner, -b, d1), L(outer, b, d1), L(outer, 0, d1 - b), c, a], mat, caps=(False, False))


def K_bolts(K, pts, r, mat="steel", normal=(0, -1, 0), n=6):
    """Heavy round bolts with a chamfered head."""
    for p in pts:
        with K.at(aim(p, Vector(p) + Vector(normal))):
            K.loft([[(q * cos(2 * pi * i / n), q * sin(2 * pi * i / n), z) for i in range(n)] for q, z in ((r, -r * .3), (r, r * .35), (r * .6, r * .7))], mat, caps=(False, True))


bolts = K_bolts


def pipe(K, pts, r, mat, n=8, cap=True):
    """Pipe along straight runs with mitred bends."""
    P = [Vector(p) for p in pts]
    d = (P[1] - P[0]).normalized()
    u = (Vector((0, 0, 1)).cross(d) if abs(d.z) < .9 else Vector((1, 0, 0)).cross(d)).normalized()
    w = d.cross(u)
    R = [P[0] + (u * cos(2 * pi * (k + .5) / n) + w * sin(2 * pi * (k + .5) / n)) * r for k in range(n)]
    L = [R]
    for i in range(1, len(P)):
        d = (P[i] - P[i - 1]).normalized()
        m = d if i == len(P) - 1 else (d + (P[i + 1] - P[i]).normalized()).normalized()
        R = [q + d * ((P[i] - q).dot(m) / d.dot(m)) for q in R]
        L.append(R)
    K.loft(L, mat, caps=(cap, cap))


def collar(K, a, b, t, r, mat="steel", w=.12, n=8):
    """Flange round a pipe that runs from a to b, at share t of it."""
    a, b = Vector(a), Vector(b)
    p, d = a.lerp(b, t), (b - a).normalized()
    with K.at(aim(p - d * w / 2, p + d)):
        K.loft([[(q * cos(2 * pi * (k + .5) / n), q * sin(2 * pi * (k + .5) / n), z) for k in range(n)] for q, z in ((r * .8, 0), (r, 0), (r, w), (r * .8, w))], mat)


# ---- wall ornaments (wall frame) ------------------------------------------------------------------------------------------------
def ribbon(K, pts, w, d, mat, closed=False, y=0.0):
    """Flat bar along a polyline (x, z) on the wall, w wide, standing out d."""
    P, n, L = [Vector(p) for p in pts], len(pts), []
    for i, c in enumerate(P):
        a = (c - P[i - 1]).normalized() if (closed or i) else None
        b = (P[(i + 1) % n] - c).normalized() if (closed or i < n - 1) else None
        a, b = a or b, b or a
        t = (a + b).normalized()
        s = Vector((t.y, -t.x)) * (w / 2) / max(sqrt((1 + a.dot(b)) / 2), .35)
        q, r = c + s, c - s
        L.append([(q.x, y + .02, q.y), (q.x, y - d, q.y), (r.x, y - d, r.y), (r.x, y + .02, r.y)])
    if closed:
        L.append(L[0])
    K.loft(L, mat, caps=(not closed, not closed))


def knot(K, L, h, mat="bone", ground="black", d=.05, rail=.16, period=2.5, w=.13):
    """Band of two straight-line strands plaited into a row of hexagons between two rails; z from 0 to h, L wide."""
    K.box((0, d * .1, h / 2), (L, d * 1.0, h * .96), ground, 0)
    for z in (h * rail / 2, h * (1 - rail / 2)):
        K.box((0, -d * .35, z), (L, d * 2.3, h * rail), mat, 0)
    n = max(1, round(L / (h * period)))
    p, lo, hi = L / n, h * (rail + .13), h * (1 - rail - .13)
    for s, dd in ((0, d * 1.25), (1, d * .95)):
        P, up = [(-L / 2, hi if s else lo)], bool(s)
        for i in range(2 * n):
            x = -L / 2 + p / 2 * i
            a, b = (hi, lo) if up else (lo, hi)
            P += [(x + p * .13, a), (x + p * .37, b)]
            up = not up
        P.append((L / 2, P[-1][1]))
        ribbon(K, P, h * w, dd, mat)


def fret(K, w, h, mat="bone", d=.05, bar=.13):
    """Square key pattern: two hooks facing each other in a rim, as on the gun plates of the infantry."""
    e = h * bar
    ribbon(K, [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)], e, d, mat, closed=True)
    n = max(1, round(w / (h * 1.5)))
    p = (w - e * 1.6) / n
    for i in range(n):
        x = -w / 2 + e * .8 + p * (i + .5)
        for s in (-1, 1):
            q = [(-.40, .0), (-.40, .74), (.14, .74), (.14, .40), (-.12, .40)]
            ribbon(K, [(x + s * a * p, (b * h) if s > 0 else h - b * h) for a, b in q], e * .8, d * .9, mat)


def crest(K, s, mat="bone", d=.06, ground=None):
    """Own sign of these holds: a hexagon with a mountain of two chevrons over a square core stone. Middle at the origin."""
    H = [(x * s / 2, z * s / 2) for x, z in ngon(6, 1, 90)]
    if ground:
        with K.at(UP):
            cplate(K, [(x * 1.12, z * 1.12) for x, z in H], d * .6, ground, d * .3)
    ribbon(K, H, s * .09, d * 1.2, mat, closed=True)
    for z, w in ((.16, .27), (-.02, .27)):
        ribbon(K, [(-w * s, (z - .16) * s), (0, z * s), (w * s, (z - .16) * s)], s * .085, d * 1.1, mat)
    with K.at(UP):
        cplate(K, [(x * s * .11, z * s * .11 - s * .27) for x, z in ngon(4, 1, 0)], d * 1.3, mat, d * .3)


def slits(K, w, h, n, glow="glow", rim="steel", upright=True, d=.08):
    """Row of glowing slots in a common rim, middle at the origin."""
    with K.at(UP):
        frame(K, cham(w, h, min(w, h) * .18), cham(w * .9, h - w * .1, min(w, h) * .13), -.05, d, rim, d * .4)
    K.box((0, .0, 0), (w * .94, .05, h * .94), glow, 0)
    for i in range(1, n):
        t = (i / n - .5)
        K.box((t * w * .92, -d * .35, 0) if upright else (0, -d * .35, t * h * .92), (w * .3 / n, d * .9, h * .9) if upright else (w * .9, d * .9, h * .3 / n), "deep", 0)


def louvre(K, w, h, n, rim="plate", blade="deep", d=.12, glow=None):
    """Framed vent with sloping blades; glow = material that shines out behind them."""
    with K.at(UP):
        frame(K, cham(w, h, min(w, h) * .16), cham(w - .16 * h, h * .84, min(w, h) * .11), -.05, d, rim, d * .35)
    K.box((0, .0, 0), (w * .93, .05, h * .92), glow or "black", 0)
    for i in range(n):
        K.box((0, -d * .4, ((i + .5) / n - .5) * h * .8), (w - .18 * h, d * .8, .025 + d * .12), blade, 0, rot=rx(38))


# ---- gate -------------------------------------------------------------------------------------------------------------------------
def port(w, h, c, foot=0.0):
    """Door outline from the floor up: straight jambs, 45-degree shoulders."""
    return [(-w / 2, foot), (w / 2, foot), (w / 2, h - c), (w / 2 - c, h), (-w / 2 + c, h), (-w / 2, h - c)]


def gate(K, w, h, depth, leaf="suit", c=None, t=None, lock="glow", trim=True, lights=True, shut=.18, doors=None):
    """Great gate in a wall frame, floor at z=0: thick portal standing `depth` out of the wall, bone rim, armoured leaves
    with a round lock set back in it. shut = how far the leaves stand out of the wall. doors = a name: the leaves open inwards (K.door), and there has
    to be a hall behind them."""
    c = c or w * .27
    t = t or w * .17
    with K.at(UP):
        frame(K, port(w + 2 * t, h + t, c + t * .6), port(w, h, c), -.1, depth, "plate", t * .28)
        frame(K, port(w + .01, h + .005, c), port(w - t * .5, h - t * .25, c * .92), -.1, depth * .62, "deep", t * .1)
        if trim:
            e = t * .30
            frame(K, port(w + 2 * e + t * .52, h + e + t * .26, c + t * .28), port(w + t * .52, h + t * .26, c + t * .10), depth - .05, depth + t * .10, "bone", t * .04)
    q = t * .16
    for s in (-1, 1):
        for i in range(3):
            K_bolts(K, [(s * (w / 2 + t * .76), -depth, h * (.12 + i * .27))], q, "steel")
        if lights:
            K.box((s * (w / 2 - t * .12), -depth * .70, h * .36), (t * .16, depth * .10, h * .5), lock, 0)
    # leaves
    W, H = w - t * .4, h - t * .2
    g = w * .018
    if doors:
        for s in (-1, 1):
            K.door(f"{doors}{'lr'[s > 0]}", (s * W / 2, shut * .5, 0), turn=s * -86)
    else:
        K.box((0, .02, H / 2), (W, shut * .8, H), "black", 0)

    def on(s):
        return K.on(f"{doors}{'lr'[s > 0]}") if doors else K.at(Matrix())
    for s in (-1, 1):
      with on(s):
        if doors:                                                # a leaf is a plate of its own, with a back
            q = [(s * x, z) for x, z in ((.004, 0), (W / 2, 0), (W / 2, H - c), (W / 2 - c, H), (.004, H))]
            with K.at(UP):
                K.prism(q if s > 0 else q[::-1], -shut * .55, shut * .35, "deep", 0)
            for z in (.2, .5, .8):
                K.box((s * W * .24, shut * .62, H * z), (W * .42, shut * .3, H * .05), "steel", 0)

        def m(P):
            P = [(s * x, z) for x, z in P]
            return P if s > 0 else P[::-1]
        a, k = W / 2 - g, c * .86
        with K.at(T(0, -shut * .35, 0), UP):
            d = shut * .55
            cplate(K, m([(g, .03 * h), (a, .03 * h), (a, .30 * H), (g, .30 * H)]), d, "plate", d * .4)                       # foot plate
            cplate(K, m([(g, .325 * H), (a, .325 * H), (a, .52 * H), (g, .70 * H)]), d * .8, leaf, d * .35)                  # two slanting fields
            cplate(K, m([(g, .74 * H), (a, .56 * H), (a, H - k), (a - k, H - g), (g, H - g)]), d * .8, leaf, d * .35)
            K_bolts(K, [(s * x, z, d) for x, z in ((W * .10, .08 * H), (W * .42, .08 * H), (W * .42, .25 * H), (W * .10, .25 * H))], w * .022, "steel", (0, 0, 1))
        K.box((s * W * .30, -shut * .95, .165 * H), (W * .22, shut * .4, .05 * H), "steel", 0)
    with on(1), K.at(T(0, -shut * .5, .56 * H), UP):
        r = w * .135
        K.revolve([(r * 1.15, 0), (r * 1.15, shut * .8), (r, shut * 1.15), (r * .78, shut * 1.15), (r * .72, shut * .7)], "steel", 8, start=22.5, caps=False)
        K.revolve([(r * .75, shut * .72), (r * .30, shut * .74)], lock, 8, start=22.5, caps=False)
        K.revolve([(r * .36, shut * .5), (r * .36, shut * 1.2), (r * .22, shut * 1.4)], "steel", 8, start=22.5)
        for M in radial(4, 45):
            with K.at(M):
                K.box((r * .55, 0, shut * .9), (r * .55, r * .16, shut * .3), "steel", 0)


def ramp(K, w, run, h, mat="base", ribs=6, y=0.0, below=.3):
    """Sloping apron in front of a gate (wall frame), from height h down to 0."""
    with K.at(SIDE):
        K.loft([[(y - .1, -below, x), (y + run, -below, x), (y + run, .02, x), (y + .12, h, x), (y - .1, h, x)] for x in (-w / 2, w / 2)], mat)
        for s in (-1, 1):                                       # kerbs
            z = s * (w / 2 + w * .03)
            e = w * .035
            K.loft([[(y - .1, -below, x), (y + run + e, -below, x), (y + run + e, .02 + e * 1.3, x), (y + .12, h + e * 1.3, x), (y - .1, h + e * 1.3, x)] for x in (z - e, z + e)], "plate")
    sl = atan2(h - .02, run - .12)
    for i in range(ribs):
        u = (i + .5) / ribs
        K.box((0, -(y + .12 + (run - .12) * u), h - (h - .02) * u + .005), (w * .84, run / ribs * .3, .04), "steel", 0, rot=rx(degrees(sl)))


# ---- machines ------------------------------------------------------------------------------------------------------------------------
def arcblock(K, r0, r1, z0, z1, a0, a1, mat, seg=4, b=0.0):
    """Segment of a ring with end faces; b = chamfer of its outer edges."""
    S = [(r0, z0), (r1 - b, z0), (r1, z0 + b), (r1, z1 - b), (r1 - b, z1), (r0, z1)] if b else [(r0, z0), (r1, z0), (r1, z1), (r0, z1)]
    K.loft([[(r * cos(radians(a)), r * sin(radians(a)), z) for r, z in S] for a in (a0 + (a1 - a0) * i / seg for i in range(seg + 1))], mat)


def hoop(K, r0, r1, z0, z1, mat, n=24, b=0.0, start=0.0):
    """Closed ring with a rectangular section, all four edges chamfered by b."""
    S = [(r0 + b, z0), (r1 - b, z0), (r1, z0 + b), (r1, z1 - b), (r1 - b, z1), (r0 + b, z1), (r0, z1 - b), (r0, z0 + b)] if b else [(r0, z0), (r1, z0), (r1, z1), (r0, z1)]
    K.revolve(S + [S[0]], mat, n, start=start, caps=False)


def coil(K, R, r, n=8, mat="plate", glow="glow", seg=3, clamp="steel", start=0.0, gap=9.0, accent=None):
    """Reactor ring in the local xy plane: a glowing core that shows between armoured shells and clamps."""
    hoop(K, R - r * .55, R + r * .62, -r * .6, r * .6, glow, n * seg)
    for i in range(n):
        a, w = start + 360 * i / n, 360 / n
        m = accent if accent and i % 2 else mat
        arcblock(K, R - r, R + r, -r, r, a + gap / 2, a + w - gap / 2, m, seg, r * .32)
        with K.at(rz(a + w / 2)):
            K.box((R, 0, 0), (r * 2.5, r * .55, r * 2.4), clamp, r * .2)


def stack(K, r, h, mat="plate", n=8, tip="hot", glow="glow", ribs=4, bands=2):
    """Exhaust stack on the local origin, open at the top with fire in it."""
    s = 180 / n
    P = [(r * 1.45, 0, "deep"), (r * 1.45, r * .5, "deep"), (r * 1.12, r * .85, "deep"), (r, r * .9, "deep"), (r, h - r * 1.6, mat)]
    P += [(r * 1.22, h - r * 1.4, tip), (r * 1.22, h - r * .25, tip), (r * 1.05, h, tip), (r * .82, h, tip), (r * .74, h - r * 1.0, "black"), (.02, h - r * 1.05, glow)]
    K.revolve(P, mat, n, start=s, caps=False)
    for i in range(bands):
        z = r * .9 + (h - r * 2.6) * (i + 1) / (bands + 1)
        hoop(K, r * .9, r * 1.16, z - r * .13, z + r * .13, "steel", n, 0, s)
    for M in radial(ribs, s if n == ribs * 2 else 0):
        with K.at(M):
            K.box((r * 1.12, 0, r * 1.5), (r * .5, r * .28, r * 1.9), mat, 0)


def fan(K, r, blades=7, d=.2, rim="plate", on=None, hub="suit"):
    """Fan in an eight-cornered housing, local xy plane, looking up +z. on = mover of the wheel."""
    K.revolve([(r * 1.32, -d * .2, rim), (r * 1.32, d * .8, rim), (r * 1.22, d * 1.1, rim), (r * 1.06, d * 1.1, rim), (r, d * .8, rim), (r, .02, "black"), (.02, .025, "black")], rim, 8, start=22.5, caps=False)
    K_bolts(K, [(r * 1.24 * cos(radians(45 * i)), r * 1.24 * sin(radians(45 * i)), d * .98) for i in range(8)], r * .06, "steel", (0, 0, 1))

    def wheel():
        for M in radial(blades):
            with K.at(M, T(r * .57, 0, d * .5), rx(32)):
                K.box((0, 0, 0), (r * .74, r * .34, d * .10), "steel", 0)
        K.revolve([(r * .24, d * .15), (r * .24, d * .8), (r * .14, d * 1.05)], hub, 8, caps=False)
    if on:
        with K.on(on):
            wheel()
    else:
        wheel()
    for M in radial(2, 22.5):                                    # guard bars
        with K.at(M):
            K.box((0, 0, d * 1.12), (r * 2.1, r * .07, d * .14), "deep", 0)


def drill(K, r, h, mat="steel", n=12, teeth=5, tip="hot"):
    """Drill head, point down at the origin, its shank at height h: stepped cone with cutting edges in three spirals."""
    P = [(.01, 0, tip), (r * .22, h * .16, tip)]
    for i in range(3):
        a, b = .16 + .24 * i, .16 + .24 * (i + 1)
        P += [(r * (.36 + .27 * i), h * (a + .03), "deep"), (r * (.46 + .27 * i), h * b, mat)]
    P += [(r * 1.0, h * .92, mat), (r * .7, h, "deep")]
    K.revolve(P, mat, n, caps=False)
    for s in range(3):
        for i in range(teeth):
            t = (i + .5) / teeth
            with K.at(rz(120 * s + 150 * t), T(r * (.20 + .84 * t), 0, h * (.10 + .80 * t)), ry(-32)):
                K.box((0, 0, 0), (r * .22, r * .30, h * .15), tip if i < 2 else mat, 0)


def boom(K, a, b, w, mat="suit", n=5, up=(0, 0, 1)):
    """Lattice beam from a to b: four corner bars and zigzag bracing."""
    L = (Vector(b) - Vector(a)).length
    with K.at(aim(a, b, up)):
        for x in (-1, 1):
            for y in (-1, 1):
                K.box((x * w / 2, y * w / 2, L / 2), (w * .2, w * .2, L), mat, 0)
        for i in range(n):
            z0, z1 = L * i / n, L * (i + 1) / n
            s = 1 if i % 2 else -1
            for q in (-1, 1):
                pipe(K, [(q * w / 2, -s * w / 2, z0), (q * w / 2, s * w / 2, z1)], w * .07, mat, 4)
                pipe(K, [(-s * w / 2, q * w / 2, z0), (s * w / 2, q * w / 2, z1)], w * .07, mat, 4)
        for z in (0, L):
            K.box((0, 0, z), (w * 1.3, w * 1.3, w * .25), "steel", 0)


def merlon(K, w, h, t, mat="plate", c=None, face_=None):
    """Upright shield plate with cut shoulders, foot at the origin, broad side in the wall plane."""
    c = c or w * .28
    with K.at(UP):
        K.prism([(-w / 2, 0), (w / 2, 0), (w / 2, h - c), (w / 2 - c, h), (-w / 2 + c, h), (-w / 2, h - c)], -t / 2, t / 2, mat, t * .25)
        if face_:
            q = [(-w * .34, h * .12), (w * .34, h * .12), (w * .34, h - c * 1.05), (w * .34 - c * .7, h * .92), (-w * .34 + c * .7, h * .92), (-w * .34, h - c * 1.05)]
            cplate(K, q, t / 2 + t * .22, face_, t * .10, sink=-t * .3)
            with K.at(ry(180)):                                  # its back
                cplate(K, q, t / 2 + t * .18, mat, t * .10, sink=-t * .3)


def barrel(K, p, L, r, mat="steel", brake="black", n=10):
    """Gun barrel from p along local +y with cooling rings and a slotted brake."""
    p = Vector(p)
    with K.at(aim(p, p + Vector((0, 1, 0)))):
        K.revolve([(r * 1.7, 0, "deep"), (r * 1.7, L * .18, "deep"), (r * 1.3, L * .22, "deep"), (r, L * .24, mat), (r * .92, L * .78, mat), (r * 1.45, L * .80, brake),
                   (r * 1.45, L * .98, brake), (r * 1.25, L, brake), (r * .7, L, brake), (r * .62, L * .93, "black"), (.01, L * .93, "black")], mat, n, caps=False)
        for i in range(3):
            hoop(K, r * .85, r * 1.32, L * (.32 + .12 * i), L * (.36 + .12 * i), mat, n)


# ---- larger pieces ---------------------------------------------------------------------------------------------------------------
def chimney(K, r, z0, z1, rings=4, accent=(1,)):
    """Tall smoke stack from z0 to z1 on the local axis: ribbed foot, armoured shaft in lengths, fire in its mouth."""
    h = z1 - z0
    with K.at(T(0, 0, z0)):
        K.revolve([(r * 1.55, 0, "plate"), (r * 1.55, r * .8, "plate"), (r * 1.2, r * 1.25, "plate"), (r * .92, r * 1.3, "deep"), (r * .92, h - r * 1.9, "deep")], "deep", 8, start=22.5, caps=False)
        s0, s1 = r * 1.4, h - r * 1.95
        for i in range(rings):
            a, b = s0 + (s1 - s0) * i / rings, s0 + (s1 - s0) * (i + 1) / rings
            K.revolve([(r * .9, a), (r * 1.05, a + r * .08), (r * 1.05, b - r * .42), (r * .9, b - r * .34)], "suit" if i in accent else "plate", 8, start=22.5, caps=False)
            hoop(K, r * .85, r * 1.17, b - r * .28, b - r * .06, "steel", 8, 0, 22.5)
        K.revolve([(r * .9, h - r * 1.95, "hot"), (r * 1.22, h - r * 1.7, "hot"), (r * 1.22, h - r * .55, "hot"), (r * 1.34, h - r * .45, "hot"), (r * 1.34, h - r * .1, "hot"), (r * 1.2, h, "hot"), (r * .92, h, "hot"), (r * .84, h - r * 1.2, "black"), (.02, h - r * 1.25, "glow")], "hot", 8, start=22.5, caps=False)
        for M in radial(4, 45):
            with K.at(M, SIDE):
                K.prism([(r * .8, 0), (r * 1.9, 0), (r * 1.9, r * .5), (r * 1.02, r * 2.6), (r * .8, r * 2.6)], -r * .16, r * .16, "plate", 0)


def exo(K, s=1.0, coat="plate"):
    """Suit of heavy armour on its stand, 3 m x s high, looking to -y."""
    with K.at(scale(s)):
        for x in (-1, 1):
            K.box((x * .34, -.10, .16), (.40, .66, .32), "steel", .06)
            K.box((x * .33, .02, .72), (.36, .42, .80), coat, .07)
            K.box((x * .33, -.20, .78), (.26, .10, .34), "bone", 0)
            K.ball((x * .82, .02, 2.18), (.36, .42, .40), coat, 8, 5)
            K.box((x * .86, .02, 1.62), (.26, .32, .56), "deep", 0)
            K.box((x * .88, -.10, 1.12), (.38, .52, .50), coat, .07)
            K.box((x * .88, -.38, 1.10), (.28, .10, .30), "steel", 0)
            K.cyl((x * .34, .46, 1.40), (x * .34, .46, 2.62), .17, "steel", n=8)
        K.box((0, .02, 1.20), (.78, .56, .34), "deep", .06)
        with K.at(SIDE):
            K.loft([[(.36, 1.34, x), (.52, 1.80, x), (.40, 2.32, x), (.10, 2.52, x), (-.36, 2.48, x), (-.42, 1.40, x)] for x in (-.56, .56)], coat)
        K.box((0, -.49, 1.82), (.44, .12, .36), "suit", 0)
        K.box((0, -.535, 1.84), (.14, .10, .24), "bone", 0)
        K.ball((0, -.08, 2.56), (.25, .28, .30), "steel", 8, 5)
        K.box((0, -.33, 2.60), (.30, .08, .08), "cyan", 0)


def vaultdoor(K, r, glow="glow"):
    """Round strongroom door in a wall frame, middle at the origin."""
    with K.at(UP):
        K.revolve([(r * 1.34, -.1), (r * 1.34, r * .16), (r * 1.27, r * .22), (r * 1.12, r * .22), (r * 1.08, r * .17), (r * 1.08, -.05)], "plate", 16, start=11.25, caps=False)
        K.revolve([(r * 1.10, r * .03), (r * .98, r * .03)], glow, 16, start=11.25, caps=False)
        K.revolve([(r * 1.0, 0), (r * 1.0, r * .10), (r * .94, r * .15), (r * .74, r * .15), (r * .72, r * .10), (r * .56, r * .10), (r * .52, r * .20), (r * .40, r * .24), (r * .02, r * .24)], "steel", 16, start=11.25, caps=False)
        for k in range(8):
            with K.at(rz(45 * k)):
                K.box((r * .97, 0, r * .17), (r * .40, r * .15, r * .10), "steel", 0)
                K.box((r * 1.20, 0, r * .24), (r * .20, r * .27, r * .10), "bone", 0)
            with K.at(rz(45 * k + 22.5)):
                cplate(K, [(r * .57, -r * .15), (r * .70, -r * .21), (r * .70, r * .21), (r * .57, r * .15)], r * .15, "suit", r * .02)
                bolts(K, [(r * .85, 0, r * .15), (r * 1.20, 0, r * .22)], r * .05, normal=(0, 0, 1))
        hoop(K, r * .30, r * .37, r * .30, r * .37, "bone", 16)     # hand wheel
        for M in radial(4):
            with K.at(M):
                K.box((r * .215, 0, r * .335), (r * .31, r * .05, r * .05), "bone", 0)
        K.revolve([(r * .10, r * .2), (r * .10, r * .42), (r * .05, r * .46)], "steel", 8)


def gear(K, r, w, mat="steel", teeth=12, hub="suit"):
    """Gear wheel in the local xy plane, w thick, with spokes."""
    hoop(K, r * .74, r, -w / 2, w / 2, mat, teeth * 2)
    for M in radial(teeth):
        with K.at(M):
            K.box((r * 1.06, 0, 0), (r * .22, r * .24, w * .9), mat, 0)
    for M in radial(4):
        with K.at(M):
            K.box((r * .45, 0, 0), (r * .66, r * .16, w * .6), mat, 0)
    K.revolve([(r * .26, -w * .6), (r * .26, w * .6), (r * .16, w * .8)], hub, 8)


def ingots(K, n=3, glow=True):
    """Pile of cast bars on a skid, foot at the origin."""
    K.box((0, 0, .07), (1.0, .86, .14), "black", 0)
    for z in range(n):
        for i in range(3 - z % 2):
            p = ((i - (2 - z % 2) / 2) * .30, 0)
            q = (p[0], 0, .24 + .20 * z) if z % 2 == 0 else (0, p[0] * .92, .24 + .20 * z)
            K.box(q, (.26, .80, .19) if z % 2 == 0 else (.92, .24, .19), "white" if glow and z == n - 1 and i == 0 else "steel" if z % 2 else "hot", 0, taper=.86)


def drum_tank(K, r, L, mat="suit", n=10):
    """Lying tank along local x with straps and end caps, resting on z=0."""
    with K.at(T(-L / 2, 0, r * 1.12), ry(90)):
        K.revolve([(r * .5, -r * .22, "steel"), (r * .8, -r * .08, "steel"), (r, r * .16, "steel"), (r, L - r * .16, mat), (r * .8, L + r * .08, "steel"), (r * .5, L + r * .22, "steel")], mat, n)
        for t in (.2, .5, .8):
            hoop(K, r * .96, r * 1.08, L * t - r * .12, L * t + r * .12, "deep", n)
    for x in (-.3, .3):
        K.box((x * L, 0, r * .3), (r * .4, r * 1.7, r * .6), "deep", 0)


def cheeks(K, x, y0, y1, z0, z1, n=2, mat="plate", t=.12, b=.05, c=.12, bolts=0.0):
    """Armour on both side walls (at +-x) of a block that stands out of a wall from y0 (front) to y1."""
    for s in (-1, 1):
        for i in range(n):
            a, e = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
            q = [(s * x, y0, a), (s * x, y1, a), (s * x, y1, e), (s * x, y0, e)]
            slab(K, q if s > 0 else q[::-1], mat, t, .04, b, c, bolts)
