#!/usr/bin/python3
"""cuts.py <out.png> <seated.stl> <z,z,z..> [half thickness]: the part cut at heights, seen from above (x right, front down), grid of 1, numbers every 5"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flats import tri
out, f, zs = sys.argv[1], sys.argv[2], [float(x) for x in sys.argv[3].split(",")]; t = tri(f); lo, hi = t.min((0, 1)), t.max((0, 1)); S = 20; w, h = int((hi[0] - lo[0] + 2) * S), int((hi[1] - lo[1] + 2) * S); ims = []
P = lambda x, y: ((x - lo[0] + 1) * S, (y - lo[1] + 1) * S)
for z in zs:
    im = Image.new("RGB", (w, h), (30, 30, 34)); d = ImageDraw.Draw(im)
    for x in range(int(lo[0]) - 1, int(hi[0]) + 2): d.line(P(x, lo[1] - 1) + P(x, hi[1] + 1), fill=(90, 90, 60) if x % 5 == 0 else (48, 48, 52)); (x % 5 == 0) and d.text(P(x, lo[1] - .9), str(x), fill=(255, 255, 0))
    for y in range(int(lo[1]) - 1, int(hi[1]) + 2): d.line(P(lo[0] - 1, y) + P(hi[0] + 1, y), fill=(90, 90, 60) if y % 5 == 0 else (48, 48, 52)); (y % 5 == 0) and d.text(P(lo[0] - .9, y), str(y), fill=(0, 255, 255))
    H = t[..., 2] - z; q = t[(H > 0).any(1) & (H <= 0).any(1)]; H = q[..., 2] - z
    for a, k in zip(q, H):
        s = [a[i] + (a[j] - a[i]) * (k[i] / (k[i] - k[j])) for i, j in ((0, 1), (1, 2), (2, 0)) if (k[i] > 0) != (k[j] > 0)]
        if len(s) == 2: d.line(P(*s[0][:2]) + P(*s[1][:2]), fill=(255, 170, 80), width=2)
    d.text((8, h - 16), f"z {z:g}", fill=(255, 255, 255)); ims.append(im)
c = min(3, len(ims)); o = Image.new("RGB", (w * c, h * ((len(ims) + c - 1) // c)))
for i, im in enumerate(ims): o.paste(im, ((i % c) * w, (i // c) * h))
o.save(out)
