#!/usr/bin/python3
"""flats.py <file.stl> [n]: the largest flat faces of a part: area, normal, middle, box (no Blender needed). Soles, wrist rims and peg ends show here."""
import sys
import numpy as np
D = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])


def tri(f): return np.fromfile(f, D, offset=84)["v"].astype(float)


def flats(t, top=8, deg=4, gap=.15):
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); a = np.linalg.norm(n, axis=1) / 2; ok = a > 1e-9; t, n, a = t[ok], n[ok] / a[ok, None] / 2, a[ok]; c = t.mean(1); left = np.ones(len(a), bool); out = []
    for _ in range(top):
        k = np.round(n * 12).astype(int); d = np.round((c * n).sum(1) / .4).astype(int); key = ((k[:, 0] + 20) * 50 + k[:, 1] + 20) * 50 + k[:, 2] + 20; key = key * 4000 + d + 2000
        u, inv = np.unique(key[left], return_inverse=True); s = np.bincount(inv, a[left]); i = np.nonzero(left)[0][inv == s.argmax()]; m = (n[i] * a[i, None]).sum(0); m /= np.linalg.norm(m); h = np.average((c[i] @ m), weights=a[i])
        q = left & (n @ m > np.cos(np.radians(deg))) & (np.abs(c @ m - h) < gap); m = (n[q] * a[q, None]).sum(0); m /= np.linalg.norm(m); out.append((a[q].sum(), m, np.average(c[q], axis=0, weights=a[q]), t[q].min((0, 1)), t[q].max((0, 1)))); left &= ~q
    return out


if __name__ == "__main__":
    for a, n, c, lo, hi in sorted(flats(tri(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 8), key=lambda x: -x[0]): print(f"{a:7.1f}  n {n.round(3).tolist()}  at {c.round(2).tolist()}  lo {lo.round(1).tolist()} hi {hi.round(1).tolist()}")
