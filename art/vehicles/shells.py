"""shells.py -- <dir or file>...: connected pieces of every part (welded): number, faces, box"""
import bpy,sys,os,glob,numpy as np
fs=[]
for f in sys.argv[sys.argv.index('--')+1:]: fs+=sorted(glob.glob(f+'/*')) if os.path.isdir(f) else [f]
for f in fs:
    (bpy.ops.wm.obj_import(filepath=f,forward_axis='Y',up_axis='Z') if f.endswith('.obj') else bpy.ops.wm.stl_import(filepath=f)); o=bpy.context.object; me=o.data; n=len(me.vertices); co=np.empty(n*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); e=np.empty(len(me.edges)*2,int); me.edges.foreach_get('vertices',e); e=e.reshape(-1,2); lab=np.arange(n)
    while True:
        l2=lab.copy(); np.minimum.at(l2,e[:,0],lab[e[:,1]]); np.minimum.at(l2,e[:,1],lab[e[:,0]]); l2=l2[l2]; l2=l2[l2]
        if (l2==lab).all(): break
        lab=l2
    u,inv,c=np.unique(lab,return_inverse=True,return_counts=True); r=np.argsort(-c); print('PART ##',os.path.basename(f),'verts',n,'shells',len(u))
    for k,i in enumerate(r[:14]):
        p=co[inv.ravel()==i]; print('PART   ',k,c[i],'lo',p.min(0).round(1).tolist(),'hi',p.max(0).round(1).tolist())
    bpy.data.objects.remove(o)
