#!/usr/bin/python3
"""round.py <file.stl> <axis> <lo,hi>: middle and radius of a wheel (points between lo and hi on the axis; its outer hull must be the tyre alone)"""
import sys, numpy as np
f, ax, r = sys.argv[1], int(sys.argv[2]), [float(x) for x in sys.argv[3].split(",")]
b = open(f, "rb").read(); n = int.from_bytes(b[80:84], "little"); p = np.frombuffer(b, np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), n, 84)["v"].reshape(-1, 3).astype(float); q = p[(p[:, ax] > r[0]) & (p[:, ax] < r[1])][:, [i for i in range(3) if i != ax]]
t = np.radians(np.arange(0, 360, 2.)); U = np.c_[np.cos(t), np.sin(t)]; h = np.array([(q @ u).max() for u in U]); A = np.c_[U, np.ones(len(U))]; s = np.linalg.lstsq(A, h, rcond=None)[0]
print("PART", f.split("/")[-1], "middle", s[:2].round(3).tolist(), "radius", s[2].round(2), "off by up to", np.abs(A @ s - h).max().round(2))
