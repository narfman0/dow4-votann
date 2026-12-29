"""sect.py -- <out.png> <file:axis:at[:ops]>...: outlines of parts cut across an axis, side by side, same scale, with a grid (to match joints)"""
import bpy, sys, json, subprocess, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; R = []
for s in a[1:]:
    f, ax, at = s.split(":")[:3]; ax = int(ax); at = float(at); bpy.ops.wm.stl_import(filepath=f); me = bpy.context.object.data; n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); t = np.empty(len(me.polygons) * 3, int); me.polygons.foreach_get("vertices", t); t = t.reshape(-1, 3); h = co[:, ax][t] - at; u = [i for i in range(3) if i != ax]; seg = []
    m = (h > 0).any(1) & ~(h > 0).all(1)
    for T, H in zip(t[m], h[m]):
        p = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            if (H[i] > 0) != (H[j] > 0): w = H[i] / (H[i] - H[j]); p.append((co[T[i]] + (co[T[j]] - co[T[i]]) * w)[u].tolist())
        if len(p) == 2: seg.append(p)
    R.append((f.split("/")[-1] + " %s=%g" % ("xyz"[ax], at), seg)); q = np.array(seg).reshape(-1, 2); print("PART", R[-1][0], "box", q.min(0).round(2).tolist() if len(q) else None, q.max(0).round(2).tolist() if len(q) else None)
subprocess.run(["/usr/bin/python3", "-c", r'''
import json,sys
from PIL import Image,ImageDraw
R=json.load(sys.stdin); s=640; P=[p for r in R for g in r[1] for p in g]; S=max(max(max(p[i] for g in r[1] for p in g)-min(p[i] for g in r[1] for p in g) for i in (0,1)) for r in R)*1.08
im=Image.new("RGB",(s*len(R),s),(20,20,24)); D=ImageDraw.Draw(im)
for k,(n,seg) in enumerate(R):
    c=[(max(p[i] for g in seg for p in g)+min(p[i] for g in seg for p in g))/2 for i in (0,1)]; f=lambda p:(k*s+s/2+(p[0]-c[0])/S*s,s/2-(p[1]-c[1])/S*s); st=5
    for i in range(-60,60):
        for w in (0,1):
            v=(int(c[w]/st)+i)*st
            if abs(v-c[w])>S/2: continue
            a=f((v,c[1]) if w==0 else (c[0],v)); D.line(((a[0],0,a[0],s) if w==0 else (k*s,a[1],k*s+s,a[1])),fill=(50,50,60) if v%10 else (90,90,110))
            if v%10==0: D.text((a[0]+2,2) if w==0 else (k*s+2,a[1]+1),str(v),fill=(220,220,90))
    for g in seg: D.line([f(g[0]),f(g[1])],fill=(255,190,80),width=2)
    D.text((k*s+60,s-16),n,fill=(120,255,160))
im.save(sys.argv[1])''', out], input=json.dumps(R).encode(), env={"PATH": "/usr/bin"})
