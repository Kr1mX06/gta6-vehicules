"""egaux.py <voiture...> [ecrit] : triangles de bourrage a sommets identiques (jamais vus sur voitures d'origine) -> copie du dernier vrai triangle du paquet"""
import sys,struct,numpy as np,paq,autres_capots
E=sys.argv[-1]=='ecrit';tot={}
for v in sys.argv[1:len(sys.argv)-E]:
    for q in('hi','mid'):
        c,_,base=paq.charge(v,q);W=[];n=0
        for m in c.models:
            for g in m.geometries:
                if g.count<10:continue
                X=bytearray(g.index_data);nm=len(g.meshlets);o0=12+16*nm;ch=0
                for k in g.meshlets:
                    t=[struct.unpack_from('<I',X,o0+4*(k.first_triangle+i))[0] for i in range(k.nt)];f=lambda x:(x&127,x>>7&127,x>>14&127);bon=None;h=-1
                    for i,x in enumerate(t):
                        a=f(x)
                        if len(set(a))==3:bon=x;h=max(h,*a);continue
                        assert bon is not None;h2=max(h,*a)
                        if h2>h:   # cite un sommet de bourrage neuf : garder ce sommet, deux autres distincts juste avant
                            b=(h2-2,h2-1,h2);P=g.positions();p=P[[k.vertices[z] for z in b]];assert h2-h<=3 and np.linalg.norm(np.cross(p[1]-p[0],p[2]-p[0]))<1e-9,('bourrage',v,q,b);y=b[0]|b[1]<<7|b[2]<<14|x&~0x1fffff;h=h2
                        else:assert h-min(f(bon))<=31;y=bon
                        struct.pack_into('<I',X,o0+4*(k.first_triangle+i),y);ch+=1
                if ch:W.append((base+g.index_at,bytes(g.index_data),bytes(X)));n+=ch
        print(v,q,'corriges',n)
        with open(paq.VO[v][0],'r+b' if E else 'rb') as F:
            for p,x,y in W:F.seek(p);assert F.read(len(x))==x
            if E:
                for p,_,y in W:F.seek(p);F.write(y)
