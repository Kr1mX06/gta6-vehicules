"""rattache_volant.py <furia|porsche> [ecrit] : couronne du volant restee sur `interior` -> os `steeringwheel`, tournee sur le plan de l'os. Porsche : branche steer_parent amenee au centre du volant (move_subtree). Sur place dans l'archive finale."""
import sys,json,os,shutil,struct,subprocess;sys.path[:0]=['../../../tools/research','.'];import numpy as np,vehfmt as V,ouvre as O
S='C:/ps5-autoloader/krims-menu/vimod/game/custom/super/';R=S+'../../../';I8=R+'game/custom/i8v13/relu/hash_'
for l in open(S+'usure_ecu.py',encoding='utf8').read().split('\n'):
    if l.startswith(('A=dict','H=dict')):exec(l)
v=sys.argv[1];W=sys.argv[2:]==['ecrit'];a,*h=H[v];st={r['hash'][2:].lower():r['start'] for r in json.load(open({'super':S+'tempesta/liste.json','sport':S+'italirsx/liste.json','europe':S+__import__('os').environ.get('EU','rs6')+'/liste.json'}[a],encoding='utf8'))}
def lit(q):
    subprocess.run([sys.executable,S+'sort.py',v],check=True);return V.load(S+f'final/{v}/{q}')
def ilots(P,T):
    _,w=np.unique(P.round(4),axis=0,return_inverse=True);w=w.ravel();r=np.arange(w.max()+1);e=w[T]
    while 1:
        m=r[e].min(1);n=r.copy();[np.minimum.at(n,e[:,j],m) for j in range(3)];n=n[n]
        if (n==r).all():return r[w]
        r=n
def tour(x):x=x/np.linalg.norm(x);return x if x[1]>0 else -x
def pieces(c):
    for M in c.models:
        if M.level:continue
        mf=c.palette_map(M)
        for g in M.geometries:
            if g.count<4 or g.joints() is None or (g.shader_hash>>16)==0xfa9c:continue
            P=g.positions().astype(float);T=np.array(g.triangles).reshape(-1,3);yield M,g,mf,P,T,ilots(P,T)
def couronne(c):
    k=c.bone_by_name['steeringwheel'].index;C=O.mats(c)[k][:3,3];best=None
    for M,g,mf,P,T,il in pieces(c):
        for i in np.unique(il):
            s=il==i;p=P[s];d=np.linalg.norm(p-C,axis=1)
            if s.sum()>150 and d.max()<.3 and np.ptp(p[:,0])>.3 and np.ptp(p[:,2])>.2 and (best is None or s.sum()>len(best)):best=p
    p=best;N=tour(np.linalg.svd(p-p.mean(0),full_matrices=False)[2][2]);c0=np.r_[(p[:,0].max()+p[:,0].min())/2,p.mean(0)[1:]]
    for _ in range(8):   # cercle exterieur dans le plan
        X=np.array([1.,0,0]);Y=np.cross(N,X);Y/=np.linalg.norm(Y);f=p-c0;x,y,z=f@X,f@Y,f@N;r=np.hypot(x,y);s=r>np.percentile(r,55);A=np.c_[2*x[s],2*y[s],np.ones(s.sum())];q=np.linalg.lstsq(A,(x**2+y**2)[s],rcond=None)[0];c0=c0+q[0]*X+q[1]*Y+np.median(z[s])*N;rr=p[s];N=tour(np.linalg.svd(rr-rr.mean(0),full_matrices=False)[2][2])
    f=p-c0;r=np.linalg.norm(f-(f@N)[:,None]*N,axis=1);return c0,N,r.max()
for q,x in zip(('hi','mid'),h):
    c=lit(q);k=c.bone_by_name['steeringwheel'].index
    if q=='hi':MES=couronne(c)
    c0,N,Rm=MES;B=O.mats(c)[k];ax=tour(B[:3,1]);print(v,q,'couronne centre',c0.round(3),'normale',N.round(3),'rayon',round(Rm,3),'| os',B[:3,3].round(3),ax.round(3))
    if v=='porsche':
        # pivot sur l'axe de la couronne ; meme recul que la couronne d'origine : os dans le plan
        if np.linalg.norm(B[:3,3]-c0)>.004:
            if not W:print('  os a amener de',(c0-B[:3,3]).round(3));C=c0
            else:
                F=A[a];subprocess.run([sys.executable,R+'tools/import/move_subtree.py',F,str(st[x]),S+f'final/{v}/{q}','steer_parent','steeringwheel=%.4f,%.4f,%.4f'%tuple(c0)],check=True);c=lit(q);C=O.mats(c)[k][:3,3];assert np.linalg.norm(C-c0)<.001
        else:C=c0
    else:C=B[:3,3]
    w=np.cross(N,ax);sn=np.linalg.norm(w);w/=sn+1e-12;K_=np.array([[0,-w[2],w[1]],[w[2],0,-w[0]],[-w[1],w[0],0]]);R_=np.eye(3)+sn*K_+(1-N@ax)*K_@K_;print('  tourne de %.1f degres'%np.degrees(np.arcsin(sn)))
    D=np.memmap(A[a],np.uint8,'r+' if W else 'r');lv=len(c.v);at=st[x]+16;tot=0
    for M,g,mf,P,T,il in pieces(c):
        f=P-C;hh=f@N;r=np.linalg.norm(f-hh[:,None]*N,axis=1);bo=np.array([mf(int(z)) for z in g.joints()[:,0]]);S_=np.zeros(g.count,bool)
        for i in np.unique(il[(r<.21)&(bo!=k)]):
            s=il==i
            if c.bone_name(int(bo[s][0]))!='interior' or r[s].max()>Rm+.012 or hh[s].min()<-.09 or np.median(hh[s])>.055:
                if r[s].max()<.24 and s.sum()>60:print('   laisse',f'{M.index}.{g.index}',i,int(s.sum()),'r',r[s].max().round(3),'h',hh[s].min().round(3),hh[s].max().round(3))
                continue
            S_|=s
            if s.sum()>60:print('   prend',f'{M.index}.{g.index}',i,int(s.sum()),'r',r[s].max().round(3),'h',hh[s].min().round(3),hh[s].max().round(3))
        G_=S_|(bo==k);mots={i:z.bone_word for i,z in enumerate(g.meshlets) if G_[np.array(z.vertices)].any()};faux=any(w_!=(k if G_[np.array(g.meshlets[i].vertices)].all() else 0xFFFF) for i,w_ in mots.items())
        if not S_.any() and not faux:continue
        tot+=int(S_.sum());p=c.p.find(g.data);assert p>=0 and c.p.find(g.data,p+1)<0
        if not W:continue
        if S_.any():
            n_=(P[S_]-C)@R_.T+C;hd=g.data[:0x80];og=struct.unpack_from('<3f',hd,0x60);sp=struct.unpack_from('<3f',hd,0x70);axes={0:[2,1,0],1:[2,0,1],2:[0,1,2]}[struct.unpack_from('<I',hd,0x6C)[0]]
            Q=[np.round((n_[:,e]-og[l])/sp[l]).astype(np.int64) for l,e in enumerate(axes)];assert all(((z>=0)&(z<lim)).all() for z,lim in zip(Q,(1<<24,1<<24,1<<16))),'hors grille'
            lo=(Q[0]<<8|Q[1]&0xFF).astype('<u4');hi=((Q[1]>>8)&0xFFFF|Q[2]<<16).astype('<u4');ch=g.channels[0];y=D[at+lv+p+ch.offset:at+lv+p+ch.offset+8*g.count].reshape(-1,8);y[S_]=np.stack([lo,hi],1).astype('<u4').view('u1').reshape(-1,8)
            lane=[z for z in range(max(256,len(c.bones))) if mf(z)==k][0];j=g.channels[20];y=D[at+lv+p+j.offset:at+lv+p+j.offset+j.size*g.count].reshape(-1,j.size);J=g.joints()
            if j.code==0x3e:assert lane<256;y[S_,0]=lane
            elif j.code==0x0c:z=np.array(y[S_]).copy().view('<u2');z[:,0]=lane;y[S_]=z.view('u1').reshape(-1,8);assert 16 not in g.channels or (np.ascontiguousarray(g.elements(16)).view('u1').reshape(g.count,-1)[S_].max(1)==255).all()
            else:raise SystemExit('code os '+hex(j.code))
        b=c.p.find(g.index_data);assert b>=0;I=bytearray(g.index_data);m=len(g.meshlets);w0=np.frombuffer(g.index_data,'<u4');nt,nv=int(w0[1]),int(w0[2]);ow=12+16*m+4*nt+2*(nv+(nv&1))
        assert [struct.unpack_from('<H',I,ow+2*e)[0] for e in range(min(m,20))]==[z.bone_word for z in g.meshlets[:20]],'place mots'
        for e,z in enumerate(g.meshlets):
            u=G_[np.array(z.vertices)]
            if not u.any():continue
            struct.pack_into('<H',I,ow+2*e,k if u.all() else 0xFFFF);ww=struct.unpack_from('<I',I,12+16*e)[0]
            if not S_[np.array(z.vertices)].any() and not (faux and not S_.any()):continue
            rad=np.frombuffer(struct.pack('<H',ww>>16),'<f2')[0];struct.pack_into('<I',I,12+16*e,ww&0xFFFF|struct.unpack('<H',np.float16(rad+.04).tobytes())[0]<<16)
        D[at+lv+b:at+lv+b+len(I)]=np.frombuffer(bytes(I),np.uint8)
    print('  sommets rattaches',tot,'ECRIT' if W else 'lecture')
    if W:D.flush()
    del D
if W:subprocess.run([sys.executable,S+'sort.py',v],check=True)
