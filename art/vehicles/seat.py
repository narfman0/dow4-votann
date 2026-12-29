"""seat.py -- <moving.stl> <fixed.stl> [dx,dy,dz start]: shift that lays one part on another one (nearest points, trimmed), prints the residual."""
import bpy, sys, numpy as np
from mathutils.kdtree import KDTree
a = sys.argv[sys.argv.index("--") + 1:]
def pts(f):
    bpy.ops.wm.stl_import(filepath=f); me = bpy.context.object.data; q = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", q); return q.reshape(-1, 3)
M, F = pts(a[0]), pts(a[1]); rng = np.random.default_rng(0); F = F[rng.permutation(len(F))[:200000]]; M = M[rng.permutation(len(M))[:6000]]
kd = KDTree(len(F)); [kd.insert(p, i) for i, p in enumerate(F)]; kd.balance()
def run(t, n, trim=.6):
    for _ in range(n):
        r = [kd.find(p + t) for p in M]; d = np.array([x[2] for x in r]); q = np.array([x[0] for x in r]); k = d <= np.quantile(d, trim); s = np.median((q - M)[k], 0) if d[k].mean() < .5 else (q - M)[k].mean(0); e = np.abs(s - t).max(); t = s
        if e < 1e-4: break
    return t, d
starts = [np.array([float(x) for x in a[2].split(",")])] if len(a) > 2 else [F.min(0) - M.min(0), F.max(0) - M.max(0), F.mean(0) - M.mean(0)]
best = min((run(s, 40) for s in starts), key=lambda x: np.median(x[1])); t, d = best
print("PART shift", t.round(3).tolist(), "distance 25/50/75/95 %", np.quantile(d, (.25, .5, .75, .95)).round(3).tolist())
