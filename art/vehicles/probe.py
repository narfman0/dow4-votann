"""probe.py -- <file> <axis> <side 1|-1> <u0,v0,u1,v1> <step>: heights of a part seen along an axis, as a table (to find sockets)"""
import bpy,sys,numpy as np
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.stl_import(filepath=a[0]); o=bpy.context.object
ax=int(a[1]); sg=float(a[2]); b=[float(x) for x in a[3].split(",")]; s=float(a[4])
u=[i for i in range(3) if i!=ax]; w=np.arange(b[3],b[1]-1e-6,-s)
for z in w:
    r=[]
    for y in np.arange(b[0],b[2]+1e-6,s):
        p=[0,0,0]; p[u[0]]=y; p[u[1]]=z; p[ax]=500*sg; d=[0,0,0]; d[ax]=-sg; h,l,n,i=o.ray_cast(Vector(p),Vector(d)); r.append("%6.1f"%l[ax] if h else "   .  ")
    print("PART %6.1f |"%z,"".join(r))
print("PART        ","".join("%6.1f"%y for y in np.arange(b[0],b[2]+1e-6,s)))
