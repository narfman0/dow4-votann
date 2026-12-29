#!/usr/bin/python3
"""pegs.py: seats of ball joints and wrists by numbers. ball(tri, near, r): sphere (centre, radius, share) fitted to the surface around a point.
rim(tri, at, axis, r): middle and direction of the ring of a cuff; ring(...): the same for a forearm (cylinder axis from its normals). No Blender needed."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flats import tri


def norm(t): n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); a = np.linalg.norm(n, axis=1); return n / np.maximum(a, 1e-12)[:, None], a / 2, t.mean(1)


def ball(t, near, r, tol=.06, rounds=600, rmin=.5, rmax=6, seed=1):
    """best sphere through the faces within r of near, outward or inward: (centre, radius, area on it, +1 ball / -1 socket)"""
    n, a, c = norm(t); q = (np.linalg.norm(c - near, axis=1) < r) & (a > 1e-7); n, a, c = n[q], a[q], c[q]; g = np.random.default_rng(seed); best = (0,)
    p = a / a.sum(); I = g.choice(len(a), (rounds, 2), p=p)
    for i, j in I:
        d = n[i] - n[j]; dd = d @ d
        if dd < .05: continue
        R = (c[i] - c[j]) @ d / dd                                       # c - R n is the same point for both
        if not rmin < abs(R) < rmax: continue
        m = ((c[i] - R * n[i]) + (c[j] - R * n[j])) / 2; e = c - R * n - m; k = np.linalg.norm(e, axis=1) < tol * 4
        s = a[k].sum() / R ** 2
        if s > best[0]: best = (s, m, R, k)
    if best[0] == 0: return None
    _, m, R, k = best
    for _ in range(5):
        x = c[k]; A = np.c_[2 * x, np.ones(len(x))] * a[k, None] ** .5; b = (x ** 2).sum(1) * a[k] ** .5; s = np.linalg.lstsq(A, b, rcond=None)[0]; m = s[:3]; rr = np.sqrt(s[3] + m @ m); k = (np.abs(np.linalg.norm(c - m, axis=1) - rr) < tol) & (((c - m) * n).sum(1) * np.sign(R) > .9 * rr)
    return m, rr, a[k].sum(), int(np.sign(R))


def axis(t, near, r, guess, wide=.35):
    """direction and middle line of a round limb around a point: the direction its normals avoid"""
    n, a, c = norm(t); q = (np.linalg.norm(c - near, axis=1) < r) & (np.abs(n @ (np.asarray(guess, float) / np.linalg.norm(guess))) < wide); n, a, c = n[q], a[q], c[q]; w, v = np.linalg.eigh((n * a[:, None]).T @ n); u = v[:, 0] * np.sign(v[:, 0] @ guess)
    P = np.eye(3) - np.outer(u, u); A = sum(0 for _ in ()) if False else None
    # lines through the faces along their normals meet near the middle line
    N = np.eye(3)[None] - n[:, :, None] * n[:, None, :]; M = (N * a[:, None, None]).sum(0) + np.outer(u, u) * a.sum(); b = ((N @ c[:, :, None])[..., 0] * a[:, None]).sum(0) + u * (u @ np.asarray(near)) * a.sum(); return u, np.linalg.solve(M, b)


if __name__ == "__main__":
    a = [float(x) for x in sys.argv[2:]]; m = ball(tri(sys.argv[1]), np.array(a[:3]), a[3], rmin=a[4] if len(a) > 4 else .5, rmax=a[5] if len(a) > 5 else 6); print("centre", m[0].round(2).tolist(), "radius", round(m[1], 3), "area", round(m[2], 1), "ball" if m[3] > 0 else "socket")
