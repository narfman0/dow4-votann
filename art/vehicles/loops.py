"""loops.py -- <file:axis:at>...: every closed outline of a cut on its own: length, box, middle (rims of pads and recesses, round sockets)"""
import bpy, sys, numpy as np
seen = {}
for s in sys.argv[sys.argv.index("--") + 1:]:
    f, ax, at = s.split(":"); ax = int(ax); at = float(at)
    if f not in seen:
        bpy.ops.wm.stl_import(filepath=f); me = bpy.context.object.data; co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); t = np.empty(len(me.polygons) * 3, int); me.polygons.foreach_get("vertices", t); seen[f] = co.reshape(-1, 3), t.reshape(-1, 3)
    co, t = seen[f]; h = co[:, ax] - at; u = [i for i in range(3) if i != ax]; H = h[t] > 0; m = H.any(1) & ~H.all(1); par = {}; pt = {}
    def find(a):
        while par.setdefault(a, a) != a: par[a] = par[par[a]]; a = par[a]
        return a
    length = {}; seg = []
    for T in t[m]:
        e = [tuple(sorted((int(T[i]), int(T[j])))) for i, j in ((0, 1), (1, 2), (2, 0)) if (h[T[i]] > 0) != (h[T[j]] > 0)]
        for a, b in e:
            if (a, b) not in pt: w = h[a] / (h[a] - h[b]); pt[(a, b)] = (co[a] + (co[b] - co[a]) * w)[u]
        par[find(e[0])] = find(e[1]); seg.append(e)
    G = {}
    for e in seg: G.setdefault(find(e[0]), []).append(e)
    print("PART ==", f.split("/")[-1], "%s=%g" % ("xyz"[ax], at))
    for g in sorted(G.values(), key=lambda g: -sum(np.linalg.norm(pt[a] - pt[b]) for a, b in g))[:12]:
        q = np.array([pt[x] for e in g for x in e]); l = sum(np.linalg.norm(pt[a] - pt[b]) for a, b in g)
        if l > 2: print("PART   length %6.1f lo %s hi %s mid %s" % (l, q.min(0).round(2).tolist(), q.max(0).round(2).tolist(), ((q.min(0) + q.max(0)) / 2).round(2).tolist()))
