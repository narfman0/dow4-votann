"""over.py -- <out.png> <pixels> <folder of placed parts> <axis:at[:u0,v0,u1,v1]>...: cut outlines of all placed parts in one picture, each part its colour (gaps and overlaps at the joints)"""
import bpy, sys, os, glob, json, subprocess, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; out, sz, d = a[0], int(a[1]), a[2]; M = {}
for f in sorted(glob.glob(d + "/*.stl")):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.stl_import(filepath=f); me = bpy.context.object.data; co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); t = np.empty(len(me.polygons) * 3, int); me.polygons.foreach_get("vertices", t); M[os.path.basename(f)[:-4]] = co.reshape(-1, 3), t.reshape(-1, 3)
R = []
for s in a[3:]:
    w = s.split(":"); ax, at = int(w[0]), float(w[1]); box = [float(x) for x in w[2].split(",")] if len(w) > 2 else None; u = [i for i in range(3) if i != ax]; P = {}
    for n, (co, t) in M.items():
        h = co[:, ax][t] - at; m = (h > 0).any(1) & ~(h > 0).all(1); q = []
        for T, H in zip(t[m], h[m]):
            p = [(co[T[i]] + (co[T[j]] - co[T[i]]) * (H[i] / (H[i] - H[j])))[u].tolist() for i, j in ((0, 1), (1, 2), (2, 0)) if (H[i] > 0) != (H[j] > 0)]
            if len(p) == 2: q.append(p)
        if q: P[n] = q
    R.append(("%s=%g" % ("xyz"[ax], at), box, P))
subprocess.run(["/usr/bin/python3", "-c", r'''
import json,sys
from PIL import Image,ImageDraw
R=json.load(sys.stdin); s=int(sys.argv[2]); C=int(sys.argv[3]); im=Image.new("RGB",(s*min(C,len(R)),s*((len(R)+C-1)//C))); pal=[(255,190,80),(110,190,255),(130,255,130),(255,110,110),(230,130,255),(120,255,240),(255,255,120),(200,200,200),(255,150,200),(160,160,255)]
names=sorted({n for r in R for n in r[2]})
for k,(t,b,P) in enumerate(R):
    g=Image.new("RGB",(s,s),(16,16,20)); D=ImageDraw.Draw(g)
    if not b: q=[p for v in P.values() for e in v for p in e]; b=[min(p[0] for p in q),min(p[1] for p in q),max(p[0] for p in q),max(p[1] for p in q)]
    c=((b[0]+b[2])/2,(b[1]+b[3])/2); S=max(b[2]-b[0],b[3]-b[1])*1.04; st=1 if S<34 else 5 if S<170 else 10; f=lambda p:(s/2+(p[0]-c[0])/S*s,s/2-(p[1]-c[1])/S*s)
    for i in range(-200,200):
        for w in (0,1):
            v=(int(c[w]/st)+i)*st
            if abs(v-c[w])>S/2: continue
            x=f((v,c[1]) if w==0 else (c[0],v)); big=v%(st*5)==0; D.line((x[0],0,x[0],s) if w==0 else (0,x[1],s,x[1]),fill=(80,80,100) if big else (38,38,46))
            if big: D.text((x[0]+2,2) if w==0 else (2,x[1]+1),str(v),fill=(220,220,90))
    for n,v in P.items():
        for e in v: D.line([f(e[0]),f(e[1])],fill=pal[names.index(n)%10],width=2)
    for i,n in enumerate(sorted(P)): D.text((s-90,14+12*i),n,fill=pal[names.index(n)%10])
    D.text((s/2,s-14),t,fill=(255,255,255)); im.paste(g,((k%C)*s,(k//C)*s))
im.save(sys.argv[1])''', out, str(sz), os.environ.get("COLS", "3")], input=json.dumps(R).encode(), env={"PATH": "/usr/bin"})
print("PART", out)
