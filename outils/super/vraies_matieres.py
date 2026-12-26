"""vraies_matieres.py <super|hyper|sport> [ecrit] : le faux noir (matiere 23 = metal nu du chassis) devient matiere d'origine selon ce qu'on voit :
visible dehors -> 105 (vu noir en jeu), visible seulement par-dessous/bas ou piece ouvrante cachee -> 7 (plastique), mecanique cachee -> 23 garde.
Grain pose partout (canal 29, 0,165/m, projection par ilot) + tangente (canal 9) ; usure remise au neutre d'origine. Sur place, a refaire apres assemblage."""
import sys,json,os,shutil,numpy as np;R='C:/ps5-autoloader/krims-menu/vimod/';sys.path.insert(0,R+'tools/research');import vehfmt as V
S=R+'game/custom/super/';I8=R+'game/custom/i8v13/relu/hash_'
for l in open(S+'usure_ecu.py',encoding='utf8').read().split('\n'):
    if l.startswith(('A=dict','H=dict')):exec(l)
FIX={28:'1d00d11f',30:'0000ff1f',31:'0100ff1f'};hx=lambda s:np.frombuffer(bytes.fromhex(s),np.uint8);K=.165;GR=(6,7,9,46,47,48,49,55,172,184,191,192,193,208)   # grain seul, matiere gardee
def lu(g):
    J=np.asarray(g.joints())[:,0].copy();j=g.channels[20]
    if j.code==0x39 and 16 not in g.channels and not np.frombuffer(g.index_data[:4],'<u4')[0]>>17&1:J[:]=np.frombuffer(np.ascontiguousarray(g.elements(20)).tobytes(),'u1')[:g.count]
    return J
def code(g,k,uv):
    '''uv flottant -> octets du canal (0x26 = 2 entiers /8192, 0x10 = 2 flottants)'''
    j=g.channels[k];assert j.code in(0x26,0x10) and j.size==(4 if j.code==0x26 else 8);return (np.clip(np.round(uv*8192),-32768,32767).astype('<i2') if j.size==4 else uv.astype('<f4')).view('u1').reshape(-1,j.size)
def ilots(n,T):
    r=np.arange(n)
    while 1:
        m=r[T].min(1);q=r.copy();[np.minimum.at(q,T[:,k],m) for k in range(3)];q=q[q]
        if (q==r).all():return r
        r=q
def points(P,T,pas=.012):
    a,b,c=P[T[:,0]],P[T[:,1]],P[T[:,2]];ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2;n=np.clip((ar/pas**2).astype(int)+1,1,4000);i=np.repeat(np.arange(len(T)),n);g=np.random.default_rng(0);u,v=g.random((2,len(i)));k=u+v>1;u[k],v[k]=1-u[k],1-v[k]
    return a[i]+u[:,None]*(b-a)[i]+v[:,None]*(c-a)[i],i,(ar/n)[i]
def vus(X,d,pas=.016):
    d=np.array(d,float);d/=np.linalg.norm(d);u=np.cross(d,[0,0,1.] if abs(d[2])<.9 else [0,1.,0]);u/=np.linalg.norm(u);v=np.cross(d,u);x=((X@u+4)/pas).astype(int);y=((X@v+4)/pas).astype(int);z=X@d;c=x*600+y;Z=np.full(600*600,1e9);np.minimum.at(Z,c,z);return z<Z[c]+.02
_i=np.arange(200)+.5;_h=1-_i/200;_a=np.pi*(1+5**.5)*_i;DIR=np.stack([np.sqrt(1-_h**2)*np.cos(_a),np.sqrt(1-_h**2)*np.sin(_a),_h],1)   # demi-sphere
def grain(P,N,T,r):
    """projection continue par ilot (aucune couture) : direction qui aplatit le moins de surface"""
    k=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);ar=np.linalg.norm(k,axis=1);n=k/(ar[:,None]+1e-12);_,ri=np.unique(r,return_inverse=True);ri=ri.ravel();L=ri[T[:,0]];m=ri.max()+1;C=np.abs(n@DIR.T);cout=np.zeros((m,len(DIR)))
    for j in range(len(DIR)):cout[:,j]=np.bincount(L,ar*(np.clip(.45-C[:,j],0,1)*4+(1-C[:,j])*.3),m)
    d=DIR[cout.argmin(1)][ri];up=np.where(np.abs(d[:,2:])<.8,[[0,0,1.]],[[0,1.,0]]);u=np.cross(up,d);u/=np.linalg.norm(u,axis=1,keepdims=True);w=np.cross(d,u);uv=np.stack([(P*u).sum(1),(P*w).sum(1)],1)*K
    e=np.cross(w,N);e*=np.sign((e*u).sum(1,keepdims=True))+1e-9;t=e/(np.linalg.norm(e,axis=1,keepdims=True)+1e-9);s=(np.cross(N,t)*w).sum(1)>0   # dP/du = direction du plan tangent ou v reste constant
    q=np.clip(np.round((t+1)/2*1023),0,1023).astype('u4');z=q[:,0]|q[:,1]<<10|q[:,2]<<20|np.where(s,0,3).astype('u4')<<30;return uv,z.astype('<u4'),(np.abs((n*d[T[:,0]]).sum(1))<.3)
DEHORS={'bmw':7}   # 105 absent de la Coquette d'origine : prenait la teinte de la carrosserie
def main():
    n=sys.argv[1];W=sys.argv[2:]==['ecrit'];D=np.memmap(A[n],np.uint8,'r+' if W else 'r')
    st={r['hash'][2:].lower():r['start'] for r in json.load(open({'super':S+'tempesta/liste.json','hyper':S+'zorrusso/liste.json','sport':S+'italirsx/liste.json','europe':S+__import__('os').environ.get('EU','rs6')+'/liste.json'}[n],encoding='utf8'))};t=S+'tmp_mat_'+n
    for v,(a,*h) in H.items():
        if a!=n:continue
        for q,x in zip(('hi','mid'),h):
            d=S+f'{v}/fen/{q}' if v not in('bmw','porsche') else I8+x;c0=V.load(d);lv,lp=len(c0.v),len(c0.p);at=st[x]+16;shutil.rmtree(t,ignore_errors=True);os.makedirs(t)
            open(t+'/x.virtual','wb').write(D[at:at+lv].tobytes());open(t+'/x.physical','wb').write(D[at+lv:at+lv+lp].tobytes());c=V.load(t);G=[]
            for M in c.models:
                if M.level:continue
                for g in M.geometries:
                    if g.count<4 or g.joints() is None:continue
                    G.append((M,g,g.positions().astype(float),np.array(g.triangles).reshape(-1,3)))
            Q=[points(P,T) for _,_,P,T in G];X=np.concatenate([q_[0] for q_ in Q]);haut=np.zeros(len(X),bool);bas=haut.copy();vitre=haut.copy();baie=haut.copy()
            sv=np.concatenate([np.full(len(q_[1]),(g.shader_hash>>16) in(0xfa9c,0x3892)) for (_,g,_,_),q_ in zip(G,Q)]);capot=[]   # vitre = on voit au travers ; capot = piece ouvrante retiree pour voir la baie
            for (M,g,P,T),q_ in zip(G,Q):
                f_=c.palette_map(M);j_=lu(g)[T[q_[1],0]];no={int(k):c.bone_name(f_(int(k))).startswith(('bonnet','boot')) for k in np.unique(j_)};capot.append(np.array([no[int(k)] for k in j_]))
            i1=np.nonzero(~sv)[0];i2=np.nonzero(~sv&~np.concatenate(capot))[0]
            for az in range(0,360,45):
                r=np.radians(az);cx,cy=np.cos(r),np.sin(r);haut|=vus(X,(cx,cy,-.45));bas|=vus(X,(cx,cy,-.05));bas|=vus(X,(cx,cy,.8));vitre[i1]|=vus(X[i1],(cx,cy,-.45));vitre[i1]|=vus(X[i1],(cx,cy,-.1));baie[i2]|=vus(X[i2],(cx,cy,-1.2))
            haut|=vus(X,(0,.01,-1));vitre[i1]|=vus(X[i1],(0,.01,-1));baie[i2]|=vus(X[i2],(0,.01,-1));bas|=vus(X,(0,.01,1));o=0;tot={}
            for (M,g,P,T),(x_,i_,w_) in zip(G,Q):
                h_,b_,v_,e_=[z_[o:o+len(i_)] for z_ in(haut,bas,vitre,baie)];o+=len(i_)
                if 25 not in g.channels or (g.shader_hash>>16)!=0x4aa3 or not all(k in g.channels for k in(9,24,25,28,29)):continue
                E=np.asarray(g.elements(24));id_=E[:,3];fx=np.array([len(np.unique(np.asarray(g.elements(29))[id_==k],axis=0))<200 for k in range(256)]);f=(id_==23)|((id_==105)|(id_==10)|np.isin(id_,GR))&fx[id_];ch=np.isin(id_,(23,10,105))&f
                if f.sum()<3:continue
                r=ilots(g.count,T);tr=r[T[i_,0]];Ar=np.bincount(tr,w_,g.count);Ah=np.bincount(tr,w_*h_,g.count)/(Ar+1e-12);Ab=np.bincount(tr,w_*b_,g.count)/(Ar+1e-12)
                mf=c.palette_map(M);J=np.array([c.bone_name(mf(int(k))) for k in range(0)]);b=lu(g);nm={int(k):c.bone_name(mf(int(k))) for k in np.unique(b)};ouv=np.array([nm[int(k)].startswith(('bonnet','boot','door')) for k in b]);habit=np.array([nm[int(k)].startswith(('interior','seat','steer')) for k in b])
                m=E[:,3].copy();nd=DEHORS.get(v,105);s=ch&(m!=nd);Av,Ae=[np.bincount(tr,w_*z_,g.count)/(Ar+1e-12) for z_ in(v_,e_)];vis=Ah[r]>.05;lo=(Ab[r]>.12)|ouv|habit|(Av[r]>.05)|((Ae[r]>.1)&(Ar[r]>.03));m[s&vis]=nd;m[s&~vis&lo]=7
                N=np.zeros((g.count,3));k_=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);[np.add.at(N,T[:,j],k_) for j in range(3)];N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
                uv,tan,et=grain(P,N,T,r);ff=f[T].all(1);ar=np.linalg.norm(k_,axis=1);cou=ar[ff&et].sum()/ar[ff].sum()
                for k in np.unique(m[f]).tolist():tot[k]=tot.get(k,0)+round(ar[(m[T[:,0]]==k)&ff].sum()/2,1)
                print('  ',v,q,f'{M.index}.{g.index}','sommets',int(f.sum()),'dehors',int((s&vis).sum()),'plastique',int((s&~vis&lo).sum()),'metal',int((s&~vis&~lo).sum()),'etire %.1f%%'%(100*cou))
                if not W:continue
                p=c.p.find(g.data);assert p>=0 and c.p.find(g.data,p+1)<0 and len(g.data)>256;B={}
                e=E.copy();e[ch,:3]=0;e[ch,3]=m[ch];B[24]=e;e=np.array(g.elements(25));e[ch]=hx('0080803f');B[25]=e
                L_=lambda k:np.ascontiguousarray(g.elements(k)).view('u1').reshape(g.count,-1).copy()
                for k,z in FIX.items():
                    if k not in g.channels:continue
                    e=L_(k);e[ch]=code(g,k,np.frombuffer(bytes.fromhex(z),'<i2')[None]/8192.);B[k]=e
                e=L_(29);e[f]=code(g,29,uv)[f];B[29]=e;e=L_(9);e[f]=tan.view('u1').reshape(-1,4)[f];B[9]=e
                for k,e in B.items():
                    C=g.channels[k];y=D[at+lv+p+C.offset:at+lv+p+C.offset+C.size*g.count].reshape(-1,C.size);assert (np.asarray(y)==np.ascontiguousarray(g.elements(k)).view('u1').reshape(-1,C.size)).all();y[f]=e[f]
            print(v,q,'m2 par matiere',tot,'ECRIT' if W else 'lecture',flush=True)
    shutil.rmtree(t,ignore_errors=True)
    if W:D.flush()
if __name__=='__main__':main()
