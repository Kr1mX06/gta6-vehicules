import numpy as np
from PIL import Image,ImageDraw
W='game/custom/i8v11/groups/';B=(-.7,-.35,.15,.62);Z=1500
def im(sel,titre):
    o=Image.new('RGB',(int((B[1]-B[0])*Z*1.6),int((B[3]-B[2])*Z)),'white');D=ImageDraw.Draw(o);R=[]
    for n,c in sel:
        d=np.load(W+n+'.npz');I=d['idx'].astype(int);P=d['pos'][I];N=d['nrm'][I].mean(1);t=np.array([str(x) for x in d['tags']])[d['tag'][I[:,0]]];q=P.mean(1)
        s=(q[:,2]>.6)&(N[:,2]>.2)&(q[:,0]<-.25)&(q[:,1]>.05)&(q[:,1]<.8)
        for p,x,nn in zip(P[s],t[s],N[s]):R.append((p[:,2].mean(),p,x,nn))
    R.sort(key=lambda r:r[0]);C={'paint':(200,60,60),'black':(70,70,70),'glass':(80,140,255),'cadre':(0,150,0),'plafond':(230,170,60),'garniture':(200,120,0)}
    for z,p,x,nn in R:
        k=C.get(x.split('@')[0],(160,0,160));D.polygon([((a-B[0])*Z*1.6,(B[3]-b)*Z) for a,b in p[:,:2]],fill=tuple(int(v*(.6+.4*nn[2])) for v in k),outline='yellow')
    return o
a=im((('paint',0),('paintdoor',0),('trim_b',0),('trimdoor',0),('int_a',0)),'sans verre');b=im((('paint',0),('paintdoor',0),('trim_b',0),('trimdoor',0),('int_a',0),('glass',0)),'avec')
o=Image.new('RGB',(a.width*2+10,a.height));o.paste(a,(0,0));o.paste(b,(a.width+10,0));o.save('game/custom/i8v14/dessus.png');print(o.size)
