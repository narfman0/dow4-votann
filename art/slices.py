"""slices.py -- <file> <axis 0|1|2> <from> <to> <step>: outlines of a part cut across an axis: centre and size of every separate section"""
import bpy,sys,numpy as np
a=sys.argv[sys.argv.index('--')+1:]; f=a[0]; ax=int(a[1]); A,B,S=map(float,a[2:5]); bpy.ops.wm.stl_import(filepath=f); me=bpy.context.object.data; n=len(me.vertices); co=np.empty(n*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); t=np.empty(len(me.polygons)*3,int); me.polygons.foreach_get('vertices',t); t=t.reshape(-1,3); oth=[i for i in range(3) if i!=ax]
z=A
while z<=B+1e-6:
    h=co[:,ax][t]-z; s=(h>0); m=(s.any(1)&~s.all(1)); T=t[m]; H=h[m]; P=[]
    for i,j in ((0,1),(1,2),(2,0)):
        q=(H[:,i]>0)!=(H[:,j]>0); w=H[q,i]/(H[q,i]-H[q,j]); P.append(np.where(True,co[T[q,i]]+(co[T[q,j]]-co[T[q,i]])*w[:,None],0))
    P=np.concatenate(P)[:,oth]; k=.6; g=np.floor(P/k).astype(int); cells={tuple(c) for c in g}; out=[]
    while cells:
        st=[cells.pop()]; comp=[st[0]]
        while st:
            c=st.pop()
            for d in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
                e=(c[0]+d[0],c[1]+d[1])
                if e in cells: cells.remove(e); st.append(e); comp.append(e)
        c=(np.array(comp)+.5)*k; out.append((len(comp),((c.min(0)+c.max(0))/2).round(1).tolist(),np.ptp(c,0).round(1).tolist()))
    out.sort(reverse=True); print('PART %5.1f '%z,'  '.join(f'{c} {s}' for m_,c,s in out[:4] if m_>5)); z+=S
