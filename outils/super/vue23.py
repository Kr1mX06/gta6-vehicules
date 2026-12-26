import sys;sys.path[:0]=['tools/research','game/custom/super'];import numpy as np,vehfmt as V;from PIL import Image,ImageDraw;import ouvre as O
PAL=[(230,60,60),(60,200,80),(70,120,255),(240,200,40),(200,80,230),(60,220,220),(255,140,40),(160,255,140)]
R=[]
for v in sys.argv[2:]:
    c=V.load(f'game/custom/super/{v}/fen/hi');T,b,s=O.tris(c,{});C=np.zeros((len(T),3))+(60,62,70);k=0;off=0;leg=[];gl=np.zeros(len(T),bool);parts=[]
    for M in c.models:
        if M.level:continue
        for g in M.geometries:
            if g.count<4 or g.joints() is None:continue
            t=np.array(g.triangles).reshape(-1,3);n=len(t)
            if (g.shader_hash>>16)==0xfa9c:gl[off:off+n]=True
            if 25 in g.channels and (g.shader_hash>>16)==0x4aa3:
                z=g.elements(24)[t[:,0],3]==23
                if z.sum()>30:C[off:off+n][z]=PAL[k%8];leg.append((f'{M.index}.{g.index} {int(z.sum())}',PAL[k%8]));k+=1
            off+=n
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);L=[]
    for e,at in(((2.6,-4.2,2.0),(0,-.6,.25)),((-2.9,4.4,1.3),(0,.5,.2)),((.6,-1.6,-3.5),(0,0,0))):
        e=np.array(e);q=((T.mean(1)-e)*n).sum(1)<0;L.append(O.raster(T[~gl&q],C[~gl&q],e,at,42,560,340))
    im=Image.fromarray(np.hstack(L));d=ImageDraw.Draw(im);d.text((4,4),v,fill=(255,255,255))
    for i,(t,q) in enumerate(leg):d.text((4,18+12*i),t,fill=q)
    R.append(np.array(im))
Image.fromarray(np.vstack(R)).save(sys.argv[1])
