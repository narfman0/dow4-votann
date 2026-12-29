"""grid.py (copy with a view U from below, COLS pictures in a row; NEAR=<mm from the middle> cuts away what lies nearer to the eye) -- <out.png> <pixels> <views> <dir or file>...: all parts together, each its colour, ortho, with a grid in kit units"""
import bpy, sys, os, glob, json, subprocess
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; out,sz,vw,fs=a[0],int(a[1]),a[2].split(','),a[3:]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='OBJECT'; sh.show_cavity=True; sh.cavity_type='BOTH'
sc.render.resolution_x=sc.render.resolution_y=sz; sc.view_settings.view_transform='Standard'
c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c; c.data.type='ORTHO'; c.data.clip_end=9000
P=[(.8,.62,.2,1),(.75,.25,.2,1),(.3,.5,.8,1),(.35,.7,.35,1),(.7,.4,.75,1),(.3,.7,.7,1),(.85,.85,.8,1),(.5,.4,.3,1)]
files=[]
for f in fs: files+=sorted(glob.glob(f+'/*')) if os.path.isdir(f) else [f]
obs=[]
for k,f in enumerate(files):
    if f.endswith('.glb'):
        bpy.ops.import_scene.gltf(filepath=f)
        for o in list(bpy.data.objects):
            if o.type=='ARMATURE': o.data.pose_position='REST'
            if o.type=='MESH':
                if o.name.startswith('Icosphere'): bpy.data.objects.remove(o); continue
                g=o.vertex_groups; o.color=P[len(obs)%8]; obs.append(o); print('PART',o.name,(len(obs)-1)%8)
        continue
    bpy.ops.wm.stl_import(filepath=f); o=bpy.context.object; o.color=P[k%8]; obs.append(o); print('PART',os.path.basename(f),k%8)
b=[o.matrix_world@Vector(x) for o in obs for x in o.bound_box]
B=os.environ.get('BOX'); lo=[min(p[i] for p in b) for i in range(3)]; hi=[max(p[i] for p in b) for i in range(3)]
if B: B=[float(x) for x in B.split(',')]; lo,hi=B[:3],B[3:]
mid=[(lo[i]+hi[i])/2 for i in range(3)]; S=max(hi[i]-lo[i] for i in range(3))*1.04; c.data.ortho_scale=S
D=dict(F=((0,-1,0),(1,0,0),(0,0,1)),B=((0,1,0),(-1,0,0),(0,0,1)),R=((1,0,0),(0,1,0),(0,0,1)),L=((-1,0,0),(0,-1,0),(0,0,1)),T=((0,0,1),(-1,0,0),(0,-1,0)),U=((0,0,-1),(1,0,0),(0,-1,0)))
rows=[]
for j,v in enumerate(vw):
    d=Vector(D[v][0]); c.location=Vector(mid)+d*3000; c.data.clip_start=3000-float(os.environ['NEAR']) if os.environ.get('NEAR') else .1; c.rotation_euler=(3.14159265,0,0) if v=='U' else (-d).to_track_quat('-Z','Y').to_euler(); p=f'{out}_{j}.png'; sc.render.filepath=p; bpy.ops.render.render(write_still=True)
    u,w=D[v][1],D[v][2]; rows.append((p,v,sum(mid[i]*u[i] for i in range(3)),sum(mid[i]*w[i] for i in range(3)),u,w))
json.dump(dict(rows=rows,S=S,sz=sz,step=float(os.environ.get('STEP','5')),cols=int(os.environ.get('COLS','2'))),open(out+'.json','w'))
subprocess.run(['/usr/bin/python3','-c',r'''
import json,sys
from PIL import Image,ImageDraw
import math,os
o=sys.argv[1]; J=json.load(open(o+".json")); s=J["sz"]; S=J["S"]; st=J["step"]; C=J["cols"]; N=len(J["rows"]); big=Image.new("RGB",(s*min(C,N),s*((N+C-1)//C)),(60,60,60))
for j_,(p,v,mu,mw,u,w) in enumerate(J["rows"]):
    j=0; im=Image.new("RGB",(s,s)); D=ImageDraw.Draw(im,"RGBA")
    a=Image.open(p).convert("RGBA"); im.paste(a,(j*s,0),a); os.remove(p); su=[x for x in u if x][0]
    k=math.ceil((mu-S/2)/st)
    while k*st<mu+S/2:
        x=j*s+(k*st-mu+S/2)/S*s; D.line((x,0,x,s),fill=(255,255,255,90 if k%2==0 else 36)); 
        if k%2==0: D.text((x+2,2),"%g"%(k*st*su),fill=(255,255,0,255))
        k+=1
    k=math.ceil((mw-S/2)/st)
    while k*st<mw+S/2:
        y=s-(k*st-mw+S/2)/S*s; D.line((j*s,y,j*s+s,y),fill=(255,255,255,90 if k%2==0 else 36))
        if k%2==0: D.text((j*s+2,y-11),"%g"%(k*st),fill=(0,255,255,255))
        k+=1
    D.text((j*s+s-24,s-16),v,fill=(255,120,120,255)); big.paste(im,(j_%C*s,j_//C*s))
big.save(o)''',out],env={'PATH':'/usr/bin'})
