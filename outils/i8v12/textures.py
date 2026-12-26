"""Atlas (white patch for plain parts) and clean Porsche crest (gold outside the shield)."""
import sys;sys.path.insert(0,'game/custom/i8v11/outils')
import numpy as np,symboles as Y
from PIL import Image,ImageDraw,ImageFilter
from numpy.lib.stride_tricks import sliding_window_view as S
im=Image.open('game/custom/i8glb/src/textures/gltf_embedded_4.png').convert('RGB');a=np.asarray(im).astype(int)
n=np.asarray(Image.open('game/custom/i8v12/o/494.png').convert('RGB').resize((512,512))).astype(int)
p,N,u=Y.dessins();u=u-np.floor(u.mean(1,keepdims=True)+1e-6);m=Image.new('L',(512,512));d=ImageDraw.Draw(m)
for t in u:d.polygon([tuple(x*512) for x in t],fill=255,outline=255)
libre=(np.asarray(m)==0)&(abs(n[...,:2]-128)<6).all(2)
k=S(libre,(24,24)).all((2,3));y,x=np.nonzero(k);assert len(y);i=len(y)//2;x,y=int(x[i]),int(y[i]);print('carre blanc',x,y,'BX,BY',(x+12)/512,(y+12)/512)
a=(a/255)**.85;a[y+2:y+22,x+2:x+22]=1
l=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);Image.fromarray(np.dstack([np.round(l*255),np.full((512,512),255)]).astype('u1'),'RGBA').save('game/custom/i8v12/tex/atlas_lin2.png')
f='game/custom/i8v11/outils/pose_symboles.py';s=open(f,encoding='utf8').read();import re
s=re.sub(r'BLANC=\(.*\)',f'BLANC=({(x+12)/512},{(y+12)/512})',s);open(f,'w',encoding='utf8').write(s)
# crest: shield polygon = outline of the badge mesh in UV, moved 3 px inward; outside is the rim's gold
import sys;sys.path.insert(0,'tools/research');import vehfmt as V
c=V.load('game/custom/porsche/fen/hi');g=[g for q in c.models if q.index==1 and not q.level for g in q.geometries if g.index==4][0]
uv=np.ascontiguousarray(g.elements(28)).view('<i2').reshape(-1,2)/8192;I=np.asarray(g.triangles).reshape(-1,3).astype(int)
m=Image.new('L',(1024,512));d=ImageDraw.Draw(m)
for t in uv[I]:d.polygon([(x*1024,y*512) for x,y in t],fill=255)
b=np.asarray(Image.open('game/custom/i8v12/o/601.png').convert('RGB')).astype(float);box=np.asarray(m)>0;print('maille',np.argwhere(box).min(0),np.argwhere(box).max(0))
dedans=np.asarray(m.filter(ImageFilter.MinFilter(9)))>0;w=np.asarray(Image.fromarray((dedans*255).astype('u1')).filter(ImageFilter.GaussianBlur(1)))/255.
o=b.copy();z=np.zeros((512,1024),bool);z[:420,:400]=True;OR=np.array([232,178,82.]);o[z]=(b*w[...,None]+OR*(1-w[...,None]))[z];Image.fromarray(o.round().astype('u1')).save('game/custom/i8v12/tex/blason.png')
