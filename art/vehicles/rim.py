"""rim.py -- <file> <cx,cy,cz> <radius> <ax,ay,az>: points near a place, layered along an axis: value, count, centre, spread (finds peg ends and socket rims)"""
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.stl_import(filepath=a[0]); me = bpy.context.object.data; q = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", q); q = q.reshape(-1, 3)
c, r, u = np.array([float(x) for x in a[1].split(",")]), float(a[2]), np.array([float(x) for x in a[3].split(",")]); u /= np.linalg.norm(u); d = q - c; t = d @ u; k = np.linalg.norm(d - t[:, None] * u, axis=1) < r; q, t = q[k], t[k]; b = (t / .25).round().astype(int)
for i in np.unique(b)[::-1]:
    m = b == i
    if m.sum() > 7: p = q[m]; o = p - p.mean(0); o -= (o @ u)[:, None] * u; print("PART %7.2f n %4d mid %s spread %.2f" % (t[m].mean(), m.sum(), ((p.min(0) + p.max(0)) / 2).round(2).tolist(), np.linalg.norm(o, axis=1).max()))
