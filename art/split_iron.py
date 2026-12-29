#!/usr/bin/python3
"""split_iron.py: the Iron-master's body file holds closed pieces that only touch (arms with what they carry, legs, coat, vest, pack): one STL each, still as printed.
Pieces are told by their boxes in the file; the rock under the foot is left out."""
import os, sys
import numpy as np
D = os.path.join(os.environ.get("KITS", os.path.expanduser("~/.cache/votann")), "kits/iron/")
WANT = {"p_armR": [(-19.7, -1., 24.3)], "p_armL": [(5., -20.1, 12.2)], "p_legs": [(-7.2, -14.7, 5.), (4.5, -9.4, 15.6)], "p_coat": [(-11.9, -7.3, 5.5), (-5.1, -2.6, 30.7), (-5.6, -3.1, 29.1), (-5.7, -3., 27.3)], "p_vest": [(-5.8, -9.4, 15.9), (1.6, -9.8, 17.5), (5.9, -3., 29.1)], "rock": [(2.7, -17.4, 5.8)]}
T = np.fromfile(D + "Body.stl", np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), offset=84)
v = T["v"].reshape(-1, 3); k = np.ascontiguousarray(v).view("V12").ravel(); _, i = np.unique(k, return_inverse=True); i = i.reshape(-1, 3); n = i.max() + 1
lab = np.arange(n)
while True:
    l = lab.copy(); m = lab[i].min(1)
    for j in range(3): np.minimum.at(l, i[:, j], m)
    np.minimum.at(l, lab, l.copy())
    for _ in range(3): l = l[l]
    if (l == lab).all(): break
    lab = l
f = lab[i[:, 0]]
o = np.argsort(f, kind="stable"); u, s, c = np.unique(f[o], return_index=True, return_counts=True); lo = np.minimum.reduceat(T["v"].min(1)[o], s); hi = np.maximum.reduceat(T["v"].max(1)[o], s); out = {}
for a, b, h, m in zip(u, lo, hi, c):
    if m < 60: continue
    best = min((np.abs(b - w).max(), t) for t, ws in WANT.items() for w in ws); out.setdefault(best[1] if best[0] < .35 else "p_pack", []).append(a); print(m, b.round(1), h.round(1), best[1] if best[0] < .35 else "p_pack")
for t, ls in out.items():
    if t == "rock": continue
    q = T[np.isin(f, ls)]
    with open(D + t + ".stl", "wb") as g: g.write(b" " * 80 + np.uint32(len(q)).tobytes()); q.tofile(g)
    print(t, len(q))
