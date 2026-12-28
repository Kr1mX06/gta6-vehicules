"""pose_plaque.py <voiture...> [ecrit] : plaque KRM 06 arriere (520 x 110 mm) dans emplacement ecusson de l'archive FINIE, en place, hi + mid.
4 sommets liberes en fusionnant les plus petites aretes d'un paquet du meme os ; paquets, tailles et compteurs inchanges. Image : dessins existants tasses dans 0..H, plaque dans H..1."""
import sys,struct,numpy as np;import paq,surf;from pathlib import Path
sys.path.insert(0,paq.R+'tools/import');sys.path.insert(0,paq.R+'tools/research')
_s=open(paq.R+'tools/import/fix_reuse_window.py',encoding='utf8').read();exec(_s[_s.index('WINDOW, LIMIT'):_s.index('def recut')])
ZC=dict(rs6=.335,m5=.19,tempesta=.06,bmw=.20,porsche=-.045);OS=dict(rs6='boot_mesh',m5='boot_mesh',tempesta='bodyshell',bmw='bodyshell',porsche='bodyshell');H=.8;L2,H2=.26,.055;JEU=.005
def bornes(P):
    c=(P.min(0)+P.max(0))/2;f=np.floor(c*16)+2048;s=(f-2048)/16;r=np.sqrt(((P-s)**2).sum(1)).max();h=np.array([r],'<f4').astype('<f2').view('<u2')[0]
    while float(np.array([h],'<u2').view('<f2')[0])<r:h+=1
    f=f.astype(int);return int(h),int(f[0]|f[1]<<12),int(f[2])
def plan(c,v):
    T,K=surf.tout(c);T=T[(T[...,1].min(1)<-1.2)&(abs(T[...,0]).min(1)<.5)];K=np.array(['']*len(T));z=ZC[v];S=np.array([(x,zz,surf.ray(T,K,x,zz)[0]) for x in np.linspace(-L2,L2,9) for zz in np.linspace(z-H2,z+H2,9)]);assert np.isfinite(S).all()
    m=abs(S[:,0])<.1;b=np.clip(np.polyfit(S[m,1],S[m,2],1)[0],-.35,.35);a=(S[:,2]-b*(S[:,1]-z)).min()-JEU
    ec=S[:,2]-(a+b*(S[:,1]-z));return np.array([[x,a+b*k,z+k] for k in(-H2,H2) for x in(-L2,L2)]),b,ec
def fait(v,q,W):
    c,g,base=paq.charge(v,q);P=g.positions();n=g.count;C=g.channels;f8=C[28].size==8;uv=(g.elements(28).copy().view('<f4') if f8 else g.elements(28).copy().view('<i2')).reshape(n,-1)
    U=uv[:,:2].astype(float)/(1 if f8 else 8192)
    J=g.joints(20)[:,0]&0xFFF;Q,b,ec=plan(c,v);oi=c.bone_by_name[OS[v]].index
    H_=1 if v=='porsche' else H;R_=(.42,.30,.98,.54) if v=='porsche' else (.004,H+.012,.996,.996)
    if any(abs(U-np.array(R_[2:])).max(1)<.002):print(v,q,'deja fait');return
    use={}
    for k,m in enumerate(g.meshlets):
        for x in set(m.vertices):use.setdefault(x,set()).add(k)
    # arriere d'abord : meme os, face arriere la plus proche de la plaque
    best=None
    for k,m in enumerate(g.meshlets):
        if J[m.vertices[0]]!=oi or len(set(J[m.vertices]))>1:continue
        T=[tuple(int(x) for x in t) for t in g.triangles[m.first_triangle:m.first_triangle+m.nt]];lib=[];cout=0
        while len(lib)<4 or sum(len(set(t))==3 for t in T)>m.nt-2:
            E=[]
            for t in T:
                if len(set(t))<3:continue
                for i in range(3):
                    for s,d in((t[i],t[(i+1)%3]),(t[(i+1)%3],t[i])):
                        if use[s]=={k} and s not in lib:E.append((np.linalg.norm(P[s]-P[d])+.02*np.linalg.norm(U[s]-U[d]),s,d))
            if not E:break
            e,s,d=min(E);cout=max(cout,np.linalg.norm(P[s]-P[d]));lib.append(s);T=[tuple(d if x==s else x for x in t) for t in T]
        T=[t for t in T if len(set(t))==3]
        if len(lib)<4 or len(T)>m.nt-2:continue
        a=lib[:4];vl,tr=[],[]
        # plaque en 1er dans le paquet, puis dessins, puis triangles nuls
        for t in [(a[0],a[1],a[3]),(a[0],a[3],a[2])]+T:
            vl,at=place(vl,t);tr.append(at)
        if len(vl)>m.nv:continue
        ar=np.array(m.vertices);y=P[ar,1].mean();note=(cout,)
        if best is None or note<best[0]:best=(note,k,a,vl,tr,cout)
    assert best,'aucun paquet';_,k,a,vl,tr,cout=best;m=g.meshlets[k];print(v,q,'paquet',k,'nv',len(vl),'/',m.nv,'nt',len(tr),'/',m.nt,'deplacement max %.2f mm'%(cout*1000),'pente %.2f'%b,'jeu derriere plaque %.0f a %.0f mm'%(ec.min()*1000,ec.max()*1000))
    n0=len(vl);vl=vl+[vl[-1]]*(m.nv-n0);P_=list(range(n0,m.nv));R0=m.nt-len(tr);assert 3*R0>=len(P_)   # sommets de bourrage cites dans l'ordre, sinon processeur graphique fige (i8, 28/12)
    P_+=[m.nv-1]*(3*R0-len(P_));tr=tr+[P_[3*i:3*i+3] for i in range(R0)]
    haut=-1
    for t in tr:
        haut=max(haut,*t);assert haut-min(t)<=31
    # positions : nouvelle boite si plaque sort de l'ancienne
    N=P.copy();N[a]=Q;h=bytearray(g.data[:0x80]);o=np.array(struct.unpack_from('<3f',h,0x60));s=np.array(struct.unpack_from('<3f',h,0x70));assert struct.unpack_from('<I',h,0x6C)[0]==2
    lim=np.array([2**24-1,2**24-1,2**16-1]);qq=np.rint((N-o)/s);neuve=(qq<0).any() or (qq>lim).any()
    if neuve:
        o=np.float32(N.min(0)-1e-5).astype(float);s=np.float32((N.max(0)+2e-5-o)/lim).astype(float);qq=np.rint((N-o)/s);struct.pack_into('<3f',h,0x60,*o);struct.pack_into('<3f',h,0x70,*s)
    assert (qq>=0).all() and (qq<=lim).all();print('   boite',('refaite' if neuve else 'gardee'),'erreur max mm %.3f'%(abs(o+qq*s-N).max()*1000));qq=qq.astype(np.uint64)
    D=bytearray(g.data);D[:0x80]=h
    e=np.zeros((n,2),'<u4');e[:,0]=(qq[:,0]<<np.uint64(8)|qq[:,1]&np.uint64(255)).astype('<u4');e[:,1]=((qq[:,1]>>np.uint64(8))|(qq[:,2]<<np.uint64(16))).astype('<u4');D[C[0].offset:C[0].offset+8*n]=e.tobytes()
    # attributs : ceux du sommet qui regarde le plus vers l'arriere
    I=np.array(g.triangles).reshape(-1,3);nn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-15;ok=nn@np.array([0,-1,b])/np.hypot(1,b)
    don=None
    if ok.max()>.8:don=int(I[ok.argmax(),0])
    for ch,x in C.items():
        if ch in(0,20,28):continue
        for w in a:
            if don is not None:D[x.offset+x.size*w:x.offset+x.size*(w+1)]=g.data[x.offset+x.size*don:x.offset+x.size*(don+1)]
    print('   sommet modele',don,'accord normale %.2f'%ok.max())
    M=U.copy();M[:,1]*=H_;x0,y0,x1,y1=R_;M[a]=[(x0,y0),(x1,y0),(x0,y1),(x1,y1)]
    uv=uv.copy();uv[:,:2]=M if f8 else np.rint(M*8192);D[C[28].offset:C[28].offset+C[28].size*n]=uv.tobytes()
    X=bytearray(g.index_data);nm=len(g.meshlets);nt=len(g.triangles);r,cc,cz=bornes(N[vl]);w=struct.unpack_from('<4I',X,12+16*k);struct.pack_into('<4I',X,12+16*k,w[0]&0x3FFF|r<<16,w[1],cc,cz)
    assert w[3]>>12==0
    tag=(k&0x7FF)<<21
    for i,t in enumerate(tr):struct.pack_into('<I',X,12+16*nm+4*(m.first_triangle+i),t[0]|t[1]<<7|t[2]<<14|tag)
    l=12+16*nm+4*nt+2*m.first_vertex;struct.pack_into('<%dH'%len(vl),X,l,*vl)
    lo,hi=np.minimum(g.box[0],N.min(0)),np.maximum(g.box[1],N.max(0));R=[(base+g.data_at,bytes(g.data),bytes(D)),(base+g.index_at,bytes(g.index_data),bytes(X))]
    # boite de l'emplacement (partie virtuelle)
    mi,gi=map(int,paq.SL[v][q].split('.'));mo=[x for x in c.models if (x.level,x.index)==(0,mi)][0];vb=paq.V.ptr(c.v,mo.at+0x18);first=1 if len(mo.geometries)>1 else 0;bv=base-len(c.v);places=[vb+32*(gi+first)]+([vb] if first else [])
    for p in places:
        A=np.array(struct.unpack_from('<3f',c.v,p));B=np.array(struct.unpack_from('<3f',c.v,p+16));nv=bytearray(c.v[p:p+32]);struct.pack_into('<3f',nv,0,*np.minimum(A,N.min(0)-1e-4));struct.pack_into('<3f',nv,16,*np.maximum(B,N.max(0)+1e-4));R.append((bv+p,bytes(c.v[p:p+32]),bytes(nv)))
    print('   boite voiture',np.round(c.box,3).tolist(),'plaque y',Q[:,1].round(3).tolist())
    with open(paq.VO[v][0],'r+b' if W else 'rb') as f:
        for p,av,ap in R:
            f.seek(p);assert f.read(len(av))==av,'archive differente';assert len(av)==len(ap)
        if W:
            J_=paq.R+f'plaques_krm/avant_{v}_{q}.npz';np.savez_compressed(J_,**{f'{i}_{p}':np.frombuffer(av,np.uint8) for i,(p,av,_) in enumerate(R)})
            for p,_,ap in R:f.seek(p);f.write(ap)
            print('   ECRIT')
if __name__=='__main__':
    W=sys.argv[-1]=='ecrit'
    for v in sys.argv[1:len(sys.argv)-W]:
        for q in('hi','mid'):fait(v,q,W)
