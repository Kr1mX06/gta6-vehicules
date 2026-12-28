"""recoupe.py <voiture> <hi|mid> <m.g> <os couvercle> [ecrit] : iles noires fixes prises par un couvercle (auvent, moteur) -> os bodyshell.
Paquets du couvercle recoupes sans melange d'os : memes totaux de paquets, triangles et liste de sommets ; ordre et fenetre 31 respectes."""
import sys,struct,numpy as np,paq,autres_capots
from pose_plaque import place,bornes
from capot_ile import lid,iles,cKDTree
CRIT={'rs6':lambda d,lo,hi:lo[1]<1.0 and hi[1]<1.5,'italirsx':lambda d,lo,hi:lo[1]>1.15 and hi[1]<1.6,'furia':lambda d,lo,hi:lo[1]<1.12 and hi[1]<1.55}
def coupe(T,lim=128):
    O=[];v,tr,src=[],[],[]
    for t in T:
        nv,at=place(v,t)
        if len(tr)==128 or len(nv)>lim:O.append((v,tr,src));v,tr,src=[],[],[];nv,at=place([],t)
        v=nv;tr.append(at);src.append(t)
    if tr:O.append((v,tr,src))
    return O
def gonfle(M,plus):
    """ajoute exactement plus entrees a la liste : sommet relu au lieu de reutilise"""
    M=[list(x) for x in M]
    for i,(v,tr,src) in enumerate(M):
        for essai in range(400):
            if not plus or len(v)>=128:break
            fait=False
            for k in range(1,len(src)):
                # relister 1 sommet du triangle k
                for c in range(3):
                    nv,nt=[],[];ok=True
                    F=FORCE.setdefault((id(src),),set());F2=F|{(k,c)}
                    if (k,c) in F:continue
                    for a,t in enumerate(src):
                        ag={b for b in range(3) if (a,b) in F2}
                        while True:
                            w=list(nv);at=[]
                            for b,y in enumerate(t):   # coins dans l'ordre : aucun numero saute
                                p=None if b in ag else next((i for i in range(len(w)-1,-1,-1) if w[i]==y),None)
                                if p is None:w.append(y);p=len(w)-1
                                at.append(p)
                            loin=[b for b in range(3) if len(w)-1-at[b]>31]
                            if not loin:break
                            ag.add(loin[0])
                        nv=w;nt.append(at)
                    if ok and len(nv)==len(v)+1 and len(nv)<=128:F.add((k,c));v,tr=nv,nt;plus-=1;fait=True;break
                if fait:break
            if not fait:break
        M[i]=[v,tr,src]
    return M,plus
FORCE={}
def main(v,q,sl,noms,E):
    c,O=lid(v,q,noms);_,_,base=paq.charge(v,q);mi,gi=map(int,sl.split('.'));tole=[]
    for a,b,g,t,P,l in O:
        s=l[t[:,0]]==0
        if s.any():T=P[t[s]];tole+=[T.mean(1)]+[T[:,i] for i in range(3)]+[(T[:,i]+T[:,(i+1)%3])/2 for i in range(3)]
    K=cKDTree(np.concatenate(tole));a,b,g,t,P,l=[x for x in O if x[:2]==(mi,gi)][0];r=iles(P,t);fix=set();n=0
    for u in set(r):
        s=r==u;Q=P[t[s]];lo,hi=Q.reshape(-1,3).min(0),Q.reshape(-1,3).max(0);d=K.query(Q.mean(1))[0].mean()
        if ((l[t[s]]!=0).all() or v=='furia') and CRIT[v](d,lo,hi):fix|={tuple(x) for x in t[s].tolist()};n+=1
    bo={y.index for y in c.bones if y.name in noms};ks=[k for k,m in enumerate(g.meshlets) if m.bone_word in bo];assert ks==list(range(ks[0],ks[-1]+1)),ks
    M=[g.meshlets[k] for k in ks];tt=[tuple(x) for m in M for x in g.triangles[m.first_triangle:m.first_triangle+m.nt].tolist()];F=[x for x in tt if x in fix];R=[x for x in tt if x not in fix]
    NV=sum(m.nv for m in M);aire=lambda x:float(np.linalg.norm(np.cross(P[x[1]]-P[x[0]],P[x[2]]-P[x[0]]))/2);petits=sorted(set(R+F),key=aire);ot=0
    print(v,q,sl,'iles rendues',n,'tri',len(F),'restent',len(R),'paquets',len(ks),'liste',NV,flush=True)
    if not F:return
    while True:
        o_=set(petits[:ot]);G=[(x,0) for x in coupe([x for x in R if x not in o_])]+[(x,1) for x in coupe([x for x in F if x not in o_])]
        while len(G)<len(ks):
            i=max(range(len(G)),key=lambda i:len(G[i][0][2]));(x,f)=G.pop(i);h=min(range(1,len(x[2])),key=lambda h:sum(len(p[0]) for y in(x[2][:h],x[2][h:]) for p in coupe(y)));G[i:i]=[(coupe(x[2][:h])[0],f),(coupe(x[2][h:])[0],f)]
        tot=sum(len(x[0]) for x,_ in G);nul=len(tt)-sum(len(x[1]) for x,_ in G)
        if len(G)==len(ks) and tot<=NV and sum(128-len(x[1]) for x,_ in G)>=nul:break
        ot+=1 if ot<12 else 6;assert ot<120,'trop a retirer'
    if ot:print('   triangles minuscules retires',ot,'plus grand mm2 %.1f'%(aire(petits[ot-1])*1e6))
    H,rest=gonfle([x for x,_ in G],NV-tot);assert rest==0,('reste',rest)
    for x in H:
        z=min(nul,128-len(x[1]));x[1]=list(x[1])+[[len(x[0])-1]*3]*z;nul-=z
    assert nul==0;bs=c.bone_by_name['bodyshell'].index
    X=bytearray(g.index_data);nm,nt=len(g.meshlets),len(g.triangles);lst=struct.unpack_from('<I',X,8)[0];fv,ft=M[0].first_vertex,M[0].first_triangle;bw=4*(3+4*nm+nt+(lst+1)//2)
    for k,(vl,tr,src),(_,f) in zip(ks,H,G):
        ra,cc,cz=bornes(P[np.array(vl)]);struct.pack_into('<4I',X,12+16*k,(len(vl)-1)|(len(tr)-1)<<7|ra<<16,(fv&0xffff)|(ft&0xffff)<<16,cc,cz)
        for i,z in enumerate(tr):struct.pack_into('<I',X,12+16*nm+4*(ft+i),z[0]|z[1]<<7|z[2]<<14|(k&0x7ff)<<21)
        struct.pack_into('<%dH'%len(vl),X,12+16*nm+4*nt+2*fv,*vl);struct.pack_into('<H',X,bw+2*k,bs if f else M[0].bone_word);fv+=len(vl);ft+=len(tr)
    assert fv==M[-1].first_vertex+M[-1].nv and ft==M[-1].first_triangle+M[-1].nt and len(X)==len(g.index_data)
    I=np.array(sorted({x for y in F for x in y}));D=bytearray(g.data);C=g.channels;e=np.array(g.elements(20)).reshape(g.count,-1).copy();dt='<u2' if C[20].code in(0x39,0xc) else 'u1';e.view(dt).reshape(g.count,-1)[I,0]=bs
    assert not set(I)&{x for y in R for x in y} and (16 not in C or (g.weights(16)[I,1:]==0).all());h=g.ch33().astype('<u2').copy();h[I,0]=0x8000|bs;h[I,1:]=np.clip(np.rint(P[I]*8192+32768),0,65535)
    D[C[20].offset:C[20].offset+e.size]=e.tobytes();D[C[33].offset:C[33].offset+8*g.count]=h.tobytes();W=[(base+g.data_at,bytes(g.data),bytes(D)),(base+g.index_at,bytes(g.index_data),bytes(X))]
    with open(paq.VO[v][0],'r+b' if E else 'rb') as f:
        for p,x,y in W:f.seek(p);assert f.read(len(x))==x
        if E:
            np.savez_compressed(f'avant_recoupe_{v}_{q}_{sl}_{noms[0]}.npz',**{f'{i}_{p}':np.frombuffer(x,np.uint8) for i,(p,x,_) in enumerate(W)})
            for p,_,y in W:f.seek(p);f.write(y)
            print('   ECRIT')
if __name__=='__main__':
    E=sys.argv[-1]=='ecrit';A=sys.argv[1:len(sys.argv)-E];main(A[0],A[1],A[2],A[3:],E)
