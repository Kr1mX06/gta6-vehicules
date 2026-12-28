"""f8_bord.py [ecrit] : F8, bord cache sous pare-brise (peinture tournee vers le bas + doublure noire) pris par le capot avant -> triangles retires. Paquets recoupes, totaux identiques."""
import sys,struct,numpy as np,paq,autres_capots
from capot_ile import lid,iles,cKDTree
from recoupe import coupe,bornes
E=sys.argv[-1]=='ecrit';N=['boot','boot_mesh'];W=[]
_,O=lid('furia','hi',N);a,b,g,t,P,l=[x for x in O if x[:2]==(1,1)][0];r=iles(P,t)
u=[u for u in set(r) if (lambda Q:Q[:,1].min()<1.12 and Q[:,1].max()<1.55 and np.ptp(Q[:,0])>1)(P[t[r==u]].reshape(-1,3))];assert len(u)==1;B=P[t[r==u[0]]];ref=[B.mean(1)]+[B[:,i] for i in range(3)]+[(B[:,i]+B[:,(i+1)%3])/2 for i in range(3)]+[(B[:,i]*2+B.mean(1))/3 for i in range(3)];K=cKDTree(np.concatenate(ref));noir={tuple(x) for x in t[r==u[0]].tolist()}
for q in('hi','mid'):
    c,O=lid('furia',q,N);_,_,base=paq.charge('furia',q);bo={y.index for y in c.bones if y.name in N}
    for a,b,g,t,P,l in O:
        T=P[t];n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(n,axis=1)/2;nz=n[:,2]/(2*A+1e-15);d=K.query(T.mean(1))[0]
        if (a,b)==(1,1):ot=np.array([tuple(x) in noir for x in t.tolist()]) if q=='hi' else np.zeros(len(t),bool)
        else:ot=(d<.022)&(nz<.15)&(T[:,:,1].max(1)<1.53)
        F={tuple(x) for x in t[ot].tolist()};Q=T[ot].reshape(-1,3);print(q,a,b,'retires',len(F),'aire %.3f'%A[ot].sum(),Q.min(0).round(2).tolist() if len(Q) else '',Q.max(0).round(2).tolist() if len(Q) else '')
        if not F:continue
        ks=[k for k,m in enumerate(g.meshlets) if m.bone_word in bo];assert ks==list(range(ks[0],ks[-1]+1));M=[g.meshlets[k] for k in ks]
        R=[tuple(x) for m in M for x in g.triangles[m.first_triangle:m.first_triangle+m.nt].tolist() if tuple(x) not in F];G=[[list(v),[list(x) for x in tr]] for v,tr,_ in coupe(R)];src=[s for *_,s in coupe(R)]
        while len(G)<len(ks):   # paquet en trop : un seul triangle a part
            i=max(range(len(G)),key=lambda i:len(src[i]));s=src[i];h=max(1,len(s)//2);src[i:i+1]=[s[:h],s[h:]];G[i:i+1]=[[list(coupe(s[:h])[0][0]),[list(x) for x in coupe(s[:h])[0][1]]],[list(coupe(s[h:])[0][0]),[list(x) for x in coupe(s[h:])[0][1]]]]
        assert len(G)==len(ks);nt=sum(m.nt for m in M);nv=sum(m.nv for m in M);nul=nt-sum(len(x[1]) for x in G);plus=nv-sum(len(x[0]) for x in G);assert plus>=0,(plus,'liste trop longue')
        for v,tr in G:   # triangles nuls, sommets de bourrage cites dans l'ordre
            while nul and len(tr)<128:
                e=[]
                for _ in range(3):
                    if plus and len(v)<128:v.append(v[-1]);plus-=1
                    e.append(len(v)-1)
                tr.append(e);nul-=1
        assert nul==0 and plus==0,(nul,plus);X=bytearray(g.index_data);nm,NT=len(g.meshlets),len(g.triangles);fv,ft=M[0].first_vertex,M[0].first_triangle
        for k,(v,tr) in zip(ks,G):
            for e in tr:
                if len({v[x] for x in e})==1:continue
            ra,cc,cz=bornes(P[np.array(v)]);struct.pack_into('<4I',X,12+16*k,(len(v)-1)|(len(tr)-1)<<7|ra<<16,(fv&0xffff)|(ft&0xffff)<<16,cc,cz)
            for i,z in enumerate(tr):struct.pack_into('<I',X,12+16*nm+4*(ft+i),z[0]|z[1]<<7|z[2]<<14|(k&0x7ff)<<21)
            struct.pack_into('<%dH'%len(v),X,12+16*nm+4*NT+2*fv,*v);fv+=len(v);ft+=len(tr)
        assert fv==M[-1].first_vertex+M[-1].nv and ft==M[-1].first_triangle+M[-1].nt;W.append((base+g.index_at,bytes(g.index_data),bytes(X)))
with open(paq.SU,'r+b' if E else 'rb') as f:
    for p,x,y in W:f.seek(p);assert f.read(len(x))==x and len(x)==len(y)
    if E:
        np.savez_compressed('avant_f8_bord.npz',**{f'{i}_{p}':np.frombuffer(x,np.uint8) for i,(p,x,_) in enumerate(W)})
        for p,_,y in W:f.seek(p);f.write(y)
        print('ECRIT',len(W))
