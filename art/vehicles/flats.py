"""flats.py -- <file.stl> [min area] [lo.x,lo.y,lo.z,hi.x,hi.y,hi.z]: large flat faces of a part: normal, plane, area, centre, box (for pegs and sockets)"""
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; mn = float(a[1]) if len(a) > 1 else 20
bpy.ops.wm.stl_import(filepath=a[0]); me = bpy.context.object.data; n = len(me.polygons); N = np.empty(n * 3); me.polygons.foreach_get("normal", N); N = N.reshape(-1, 3); A = np.empty(n); me.polygons.foreach_get("area", A); C = np.empty(n * 3); me.polygons.foreach_get("center", C); C = C.reshape(-1, 3)
if len(a) > 2: B = np.array([float(x) for x in a[2].split(",")]); k = ((C >= B[:3]) & (C <= B[3:])).all(1); N, A, C = N[k], A[k], C[k]
key = np.concatenate([(N * 25).round(), ((N * C).sum(1) * 5).round()[:, None]], 1).astype(int); u, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); s = np.bincount(inv, A)
for i in np.argsort(-s)[:40]:
    if s[i] < mn: break
    q = inv == i; w = A[q][:, None]; nn = (N[q] * w).sum(0) / w.sum(); cc = (C[q] * w).sum(0) / w.sum(); print("PART area %6.1f n %s d %.2f c %s box %s %s" % (s[i], nn.round(2).tolist(), float(nn @ cc), cc.round(2).tolist(), C[q].min(0).round(1).tolist(), C[q].max(0).round(1).tolist()))
