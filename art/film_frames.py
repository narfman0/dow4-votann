"""frames.py <run> <out.jpg> scene:sec ... : film frames enlarged (centre 60 %)"""
import sys,glob,re,zlib
from PIL import Image,ImageDraw
run,out,*w=sys.argv[1:]
L=lambda p: Image.frombytes('RGB',(1280,720),zlib.decompress(open(p,'rb').read())).transpose(Image.FLIP_TOP_BOTTOM)
im=Image.new('RGB',(1620,540*((len(w)+1)//2)))
for i,x in enumerate(w):
    s,t=x.split(':')[:2]; f=glob.glob(f'{run}/factions/uf_{int(s):02d}_*.rgbz') or glob.glob(f'{run}/factions/uf_{s}_*.rgbz')
    p=min(f,key=lambda q:abs(int(re.search(r'_(\d+)\.rgbz',q)[1])-float(t)*1000)); a=L(p).crop((230,170,1040,710)); ImageDraw.Draw(a).text((5,5),x,fill=(255,255,0)); im.paste(a,(i%2*810,i//2*540))
im.save(out,quality=88)
