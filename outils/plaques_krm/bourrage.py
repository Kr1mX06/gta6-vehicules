"""bourrage.py [ecrit] : triangles nuls i8 + M5 : citent sommets de bourrage dans l'ordre (trou = gel graphique)"""
import sys,struct,numpy as np,paq
from ordre import saut
E=sys.argv[-1]=='ecrit'
for v in('bmw','m5'):
    for q in('hi','mid'):
        c,g,base=paq.charge(v,q);X=bytearray(g.index_data);nm=len(g.meshlets)
        for k,*_ in saut(g):
            m=g.meshlets[k];o=12+16*nm+4*m.first_triangle;w=[struct.unpack_from('<I',X,o+4*i)[0] for i in range(m.nt)];t=[[x>>s&127 for s in(0,7,14)] for x in w];z=[i for i in range(m.nt) if t[i]==[m.nv-1]*3];n0=max(max(a) for i,a in enumerate(t) if i not in z)+1;assert z==list(range(m.nt-len(z),m.nt)) and len(set(m.vertices[n0-1:]))==1
            P=list(range(n0,m.nv));assert len(P)<=3*len(z);P+=[m.nv-1]*(3*len(z)-len(P))
            for j,i in enumerate(z):a=P[3*j:3*j+3];struct.pack_into('<I',X,o+4*i,a[0]|a[1]<<7|a[2]<<14|w[i]&~0x1fffff)
            print(v,q,'paquet',k,'bourrage',n0,'a',m.nv-1,'triangles nuls',len(z))
        with open(paq.VO[v][0],'r+b' if E else 'rb') as f:
            f.seek(base+g.index_at);assert f.read(len(X))==bytes(g.index_data)
            if E:f.seek(base+g.index_at);f.write(X)
