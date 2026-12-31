"""Hard-edged pieces for the walkers: bevelled blocks, plates cut from an outline, drums, hoses, knot-work, and pieces of the print kits enlarged.
Every piece = dict(v, f, paint, bone, low): "low" pieces make the outline of the game model, all of them are baked into its maps.
Metres, the walker looks to -Y, its left is +X."""
import math, os
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
KITS = os.path.join(os.environ.get("KITS", os.path.expanduser("~/.cache/votann")), "kits")
rad = math.radians


def M(loc=(0, 0, 0), rx=0, ry=0, rz=0): return Matrix.Translation(loc) @ Matrix.Rotation(rad(rz), 4, "Z") @ Matrix.Rotation(rad(ry), 4, "Y") @ Matrix.Rotation(rad(rx), 4, "X")


def done(bm, m, bevel, seg):
    """bevel all hard edges and hand over points and triangles"""
    if bevel:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update(); e = [x for x in bm.edges if len(x.link_faces) == 2 and x.calc_face_angle(0) > rad(24)]; bmesh.ops.bevel(bm, geom=e, offset=bevel, offset_type="OFFSET", segments=seg, profile=.5, affect="EDGES", clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.index_update(); v = np.array([m @ x.co for x in bm.verts]); f = np.array([[l.vert.index for l in p.loops] for p in bm.faces]); bm.free(); return v, f


def block(size, loc, rot=(0, 0, 0), top=(1, 1), shift=(0, 0), bevel=.03):
    """box; top = the upper face scaled in x, y, shift = pushed aside"""
    def make(seg):
        bm = bmesh.new(); x, y, z = (s / 2 for s in size); q = [bm.verts.new((sx * x * (top[0] if sz > 0 else 1) + (shift[0] if sz > 0 else 0), sy * y * (top[1] if sz > 0 else 1) + (shift[1] if sz > 0 else 0), sz * z)) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
        for a in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): bm.faces.new([q[i] for i in a])
        return done(bm, M(loc, *rot), bevel, seg)
    return make


def plate(outline, thick, loc, rot=(0, 0, 0), bevel=.02, rim=.9):
    """a plate from its outline in x, z, seen from the front (-Y); its outer face a little smaller than the inner one"""
    def make(seg):
        bm = bmesh.new(); o = np.array(outline, float); c = (o.min(0) + o.max(0)) / 2; n = len(o); w = o.max(0) - o.min(0); k = 1 - (1 - rim) * w.min() / w; b = [bm.verts.new((x, thick / 2, z)) for x, z in o]; f = [bm.verts.new((c[0] + (x - c[0]) * k[0], -thick / 2, c[1] + (z - c[1]) * k[1])) for x, z in o]
        bm.faces.new(b); bm.faces.new(f[::-1]); [bm.faces.new((b[i], f[i], f[(i + 1) % n], b[(i + 1) % n])) for i in range(n)]
        return done(bm, M(loc, *rot), bevel, seg)
    return make


def side_cut(outline, width, x=0., bevel=.05, narrow=1.):
    """a hull from its outline in y, z, "width" across; narrow = how much slimmer the outline is at the flanks"""
    def make(seg):
        bm = bmesh.new(); o = np.array(outline, float); c = (o.min(0) + o.max(0)) / 2; n = len(o); rows = [(-width / 2, narrow), (-width / 2 * .78, 1), (width / 2 * .78, 1), (width / 2, narrow)] if narrow < 1 else [(-width / 2, 1), (width / 2, 1)]; R = [[bm.verts.new((x + a, *(c + (p - c) * k))) for p in o] for a, k in rows]
        bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); [bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i])) for A, B in zip(R, R[1:]) for i in range(n)]
        return done(bm, Matrix(), bevel, seg)
    return make


def drum(r, h, loc, axis="Z", r2=None, bevel=.015, n=20):
    def make(seg):
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n if seg > 1 else min(n, 16), radius1=r, radius2=r if r2 is None else r2, depth=h); return done(bm, M(loc) @ {"Z": Matrix(), "X": Matrix.Rotation(rad(90), 4, "Y"), "Y": Matrix.Rotation(rad(90), 4, "X")}[axis], bevel, seg)
    return make


def rod(a, b, r, n=12):
    a, b = Vector(a), Vector(b)
    def make(seg):
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n if seg > 1 else 8, radius1=r, radius2=r, depth=(b - a).length); return done(bm, Matrix.Translation((a + b) / 2) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4(), .004, 1)
    return make


def hose(points, r, rings=True):
    """a ribbed hose through the points (Catmull-Rom)"""
    P = [Vector(p) for p in points]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    def make(seg):
        k, n = (14, 12) if seg > 1 else (5, 7); C = []
        for i in range(1, len(P) - 2):
            for j in range(k): t = j / k; a, b, c, d = P[i - 1:i + 3]; C.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        C.append(P[-2]); bm = bmesh.new(); R = []; up = Vector((.31, .2, 1)).normalized()
        for i, c in enumerate(C): d = (C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]).normalized(); x = d.cross(up).normalized(); y = d.cross(x); q = r * (1 + (.12 if i % 2 else -.08) * (rings and seg > 1)); R.append([bm.verts.new(c + (x * math.cos(2 * math.pi * u / n) + y * math.sin(2 * math.pi * u / n)) * q) for u in range(n)])
        [bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i])) for A, B in zip(R, R[1:]) for i in range(n)]; bm.faces.new(R[0]); bm.faces.new(R[-1][::-1]); return done(bm, Matrix(), 0, 1)
    return make


KNOT = ((0, 0, 6, 1), (0, 0, 1, 5), (0, 4, 4, 1), (3, 2, 1, 3), (5, 0, 1, 7), (0, 6, 6, 1))        # bars of an angular spiral on a grid of 6 by 7


def knot(size, loc, rot=(0, 0, 0), h=.012, flip=False):
    """angular spiral in relief, as a list of bars; lies on a face that looks to -Y"""
    u = size / 7; out = []
    for x, z, w, d in KNOT: x0 = (x + w / 2 - 3) * u * (-1 if flip else 1); m = M(loc, *rot) @ Matrix.Translation((x0, 0, (z + d / 2 - 3.5) * u)); out.append((lambda m, w, d: lambda seg: (lambda bm: (bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((w * u, h * 2, d * u, 1))), done(bm, m, .003, 1))[1])(bmesh.new()))(m, w, d))
    return out


def rivets(points, r=.022): return [(lambda c: lambda seg: (lambda bm: (bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r, matrix=Matrix.Translation(c)), done(bm, Matrix(), 0, 1))[1])(bmesh.new()))(c) for c in points]


def mirror(v, f): return v * np.array((-1., 1, 1)), f[:, ::-1]


def chamfered(w, h, c, d=None):
    """outline of a plate w by h with its corners cut by c (upper) and d (lower)"""
    d = c if d is None else d; w, h = w / 2, h / 2; return [(-w + d, -h), (w - d, -h), (w, -h + d), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + d)]


def shells(v, f):
    lab = np.arange(len(v)); e = np.concatenate([f[:, :2], f[:, 1:]])
    while True:
        l = lab.copy(); np.minimum.at(l, e[:, 0], lab[e[:, 1]]); np.minimum.at(l, e[:, 1], lab[e[:, 0]]); l = l[l]; l = l[l]
        if (l == lab).all(): break
        lab = l
    u, inv, c = np.unique(lab, return_inverse=True, return_counts=True); r = np.empty(len(u), int); r[np.argsort(-c, kind="stable")] = np.arange(len(u)); return r[inv.ravel()]


def sculpt(file, place, m, keep=None, faces=160000, low=3000, voxel=.012):
    """a piece of a print kit: place (points as printed -> seated mm), then m (4x4, mm -> metres). Gives (dense mesh, its shells), low mesh; the low one is
    skinned over first, so loose shells become one surface."""
    bpy.ops.wm.stl_import(filepath=f"{KITS}/{file}"); o = bpy.context.object; o.matrix_world = Matrix.Identity(4); me = o.data
    def get(): v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); f = np.empty(len(me.polygons) * 3, int); me.polygons.foreach_get("vertices", f); return v.reshape(-1, 3), f.reshape(-1, 3)
    v, f = get(); r = shells(v, f)
    if keep is not None: q = np.isin(r, list(keep(v, r) if callable(keep) else keep)); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(~q)[0]], context="VERTS"); bm.to_mesh(me); bm.free(); old = r[q]; v, f = get()
    else: old = r
    p = place(v); A = np.array(m); p = p @ A[:3, :3].T + A[:3, 3]; me.vertices.foreach_set("co", p.ravel()); me.update(); bpy.context.view_layer.objects.active = o
    def mod(kind, **k):
        x = o.modifiers.new("x", kind); [setattr(x, a, b) for a, b in k.items()]; bpy.ops.object.modifier_apply(modifier="x")
    at = me.attributes.new("piece", "FLOAT", "POINT"); at.data.foreach_set("value", old.astype(np.float32))
    if len(me.polygons) > faces: mod("DECIMATE", ratio=faces / len(me.polygons), use_collapse_triangulate=True)
    v, f = get(); s = np.empty(len(me.vertices), np.float32); me.attributes["piece"].data.foreach_get("value", s); mod("REMESH", mode="VOXEL", voxel_size=voxel); mod("TRIANGULATE"); mod("DECIMATE", ratio=min(1, low / len(me.polygons)), use_collapse_triangulate=True); lv, lf = get(); bpy.data.objects.remove(o)
    def out(v, f): c = v.mean(0); q = v[f] - c; return f if np.einsum("ij,ij->i", q[:, 0], np.cross(q[:, 1], q[:, 2])).sum() > 0 else f[:, ::-1]       # mirrored places turn a mesh inside out, the skin of REMESH not always with it
    f, lf = out(v, f), out(lv, lf)
    return (v, f, s.round().astype(int)), (lv, lf)
