"""bas.py <voiture...> : modele de chargement/lointain (<nom du jeu>, ~2200 triangles, voiture d'origine carree) -> notre silhouette allegee, tout sur os chassis.
Ecrit <v>/bas/ (groupes) et <v>/bas_from/<archive>/<nom>/ ; import par bas_pose.py. Peinture id 0, noir et vitres = noir du donneur."""
import sys,os,glob,json,re,subprocess,collections,numpy as np
R='C:/ps5-autoloader/krims-menu/vimod/';os.chdir(R);sys.path[:0]=[R+'tools',R+'tools/research',R+'tools/import'];S='game/custom/super/';BL=__import__('os').path.expanduser('~/scoop/apps/blender/current/blender.exe')
D=dict(vitello=('super','vitello'),furia=('super','furia'),tempesta=('super','tempesta'),emerus=('c06c9f37','emerus'),thrax=('c06c9f37','thrax'),zorrusso=('c06c9f37','zorrusso'),italirsx=('sport','italirsx'),bmw=('sport','coquette'),porsche=('sport','hash_f061c09618df81f2.fragment'),rs6=('sport','jugular'),m5=('sedan','hash_503d4b6178ed53ff.fragment'))
G=lambda v:{'bmw':'game/custom/i8v11/groups_mid/','porsche':'game/custom/porsche/groups_mid/'}.get(v,S+v+'/groups_mid/')
def normales(P,F,ang=40):
    T=P[F];n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);l=np.linalg.norm(n,axis=1);k=l>1e-9;F,n=F[k],n[k];u=n/l[k][:,None];vt=collections.defaultdict(list);[vt[x].append(i) for i,t in enumerate(F.tolist()) for x in t];O={};PP=[];NN=[];X=np.zeros_like(F);c=np.cos(np.radians(ang))
    for i,t in enumerate(F.tolist()):
        for s,x in enumerate(t):
            q=np.array(vt[x]);m=n[q[u[q]@u[i]>c]].sum(0);m/=np.linalg.norm(m)+1e-12;y=(x,*np.round(m*8).astype(int))
            if y not in O:O[y]=len(PP);PP.append(P[x]);NN.append(m)
            X[i,s]=O[y]
    return np.array(PP),np.array(NN),X
_o=open(S+'ordre_vernis.py',encoding='utf8').read();exec(_o[_o.index('def liste'):_o.index('for g in(')])   # liste(), range_()
def fait(v):
    a,nom=D[v];arc=f'vehicles_cars_{a}.rpf';src=f'game/donor/vehicles_cars_{a}/export/{arc}/{nom}';stem=nom.split('.')[0];g=json.load(open(f'{src}/{stem}.gltf'));pr=[p for m in g['meshes'] for p in m['primitives']];cap=[(g['accessors'][p['attributes']['POSITION']]['count'],g['accessors'][p['indices']]['count']//3) for p in pr]
    W=S+v+'/bas/';os.makedirs(W,exist_ok=True);C=dict(peint=[],noir=[],vitre=[]);SU=dict(paint='peint',paintdoor='peint',trim_b='noir',trim_c='noir',trimdoor='noir',housing='noir',lens_r='noir',lens_f='noir',glass='vitre')
    for n,k in SU.items():
        f=G(v)+n+'.npz'
        if not os.path.exists(f):continue
        with open(f,'rb') as h:d=dict(np.load(h))
        I=d['idx'].astype(int);t=[str(x) for x in d['tags']][:] if 'tags' in d else [];P=d['pos'].astype(float)
        kl=np.array([('peint' if x.startswith('paint') else 'noir' if k!='vitre' else 'vitre') for x in t],object)[d['tag'][I[:,0]]] if t else np.full(len(I),k,object)
        for c in C:
            if (kl==c).any():C[c].append((P,I[kl==c]))
    buf=bytearray(open(f"{src}/{g['buffers'][0]['uri']}",'rb').read());DT={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'};NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)
    def lit(i):
        q=g['accessors'][i];w=g['bufferViews'][q['bufferView']];t=np.dtype(DT[q['componentType']]);k=NC[q['type']];s_=w.get('byteStride') or t.itemsize*k;at=w.get('byteOffset',0)+q.get('byteOffset',0);return np.lib.stride_tricks.as_strided(np.frombuffer(bytes(buf),'u1',offset=at)[:s_*(q['count']-1)+t.itemsize*k],(q['count'],t.itemsize*k),(s_,1)).copy().view(t).reshape(-1,k)
    p0=pr[0];A={k:lit(i) for k,i in p0['attributes'].items()};I0=lit(p0['indices']).reshape(-1,3).astype(int);nom_os=[g['nodes'][x]['name'] for x in g['skins'][0]['joints']];X=A['POSITION'].astype(float);env=dict(l.split('=',1) for l in open(S+v+'/env').read().split('\n') if '=' in l) if os.path.exists(S+v+'/env') else {}
    ids=(A['COLOR_0'][:,3]*255).round().astype(int);PR=json.load(open(f"tools/import/profiles/{dict(bmw='coquette',porsche='comet7').get(v,v)}.json"))['axles'];roue=lambda P:np.any([(np.hypot(P[...,1]-y,P[...,2]-PR[2])<.40)&(abs(P[...,0])>.5) for y in PR[:2]],0)
    os0=np.array(nom_os)[A['JOINTS_0'][:,0]];wr=np.char.startswith(os0.astype(str),'wheel')|np.char.startswith(os0.astype(str),'hub')|np.char.startswith(os0.astype(str),'tyre')|np.char.startswith(os0.astype(str),'rim')
    r3=wr[I0].all(1) if wr.any() else roue(X[I0]).all(1)&(ids[I0]>=6).all(1);Ir=I0[r3];ur,ir=np.unique(Ir,return_inverse=True);ir=ir.reshape(-1,3);nr=len(ur)
    P=[];F=[];K=[];o=0
    with open(G(v)+'trim_a.npz','rb') as h:d=dict(np.load(h))
    I=d['idx'].astype(int);t=np.array([str(x).startswith('black') for x in d['tags']])[d['tag'][I[:,0]]];P.append(d['pos'].astype(float));F.append(I[t]);K.append(np.full(int(t.sum()),3));o=len(d['pos'])
    for q,c in enumerate(C):
        for a_,b_ in C[c]:P.append(a_);F.append(b_+o);K.append(np.full(len(b_),q));o+=len(a_)
    V,T=cap[0];n=int((T-len(Ir))*.98);se=.2
    for _ in range(9):
        np.savez(W+'in.npz',P=np.concatenate(P),F=np.concatenate(F),K=np.concatenate(K),n=n,se=se);r=subprocess.run([BL,'-b','--factory-startup','--disable-autoexec','-P',S+'bas_allege.py','--',W+'in.npz',W+'out.npz'],capture_output=True,text=True);assert 'ALLEGE' in r.stdout,(r.stdout+r.stderr)[-500:];L=np.load(W+'out.npz');p,nn,f,k=[],[],[],[];o=0
        for q in range(3):
            if not (L['K']==q).any():continue
            a_,b_,c_=normales(L['P'],L['F'][L['K']==q],55);p.append(a_);nn.append(b_);f.append(c_+o);k.append(np.full(len(a_),q));o+=len(a_)
        f=np.concatenate(f)
        if o+nr<=V and len(f)+len(Ir)<=T:break
        n=int(n*max(.7,min(V/(o+nr),T/(len(f)+len(Ir)))*.96));se*=1.35;print('   essai',o+nr,len(f)+len(Ir),'->',n,round(se,2),flush=True)
    else:raise SystemExit('trop gros '+v)
    p,nn,k=np.concatenate(p),np.concatenate(nn),np.concatenate(k);ci=collections.Counter(ids.tolist());pe=next(i for i in(0,4,2,3,1,5) if i in ci);no=next(i for i in(7,9,10,6) if i in ci);gl=next((i for i in(44,9,10,7) if i in ci),no)
    mod=lambda i:int(np.flatnonzero(ids==i)[0]);m_=np.array([mod(pe),mod(no),mod(gl)])[k];t=np.cross(nn,[0,0,1.]);t[np.linalg.norm(t,axis=1)<.05]=[1,0,0];t/=np.linalg.norm(t,axis=1)[:,None];ch=nom_os.index('chassis')
    N_=dict(POSITION=lambda:p,NORMAL=lambda:nn,TANGENT=lambda:np.c_[t,np.ones(len(p))],JOINTS_0=lambda:np.tile([ch,0,0,0],(len(p),1)),WEIGHTS_0=lambda:np.tile([1.,0,0,0],(len(p),1)),COLOR_0=lambda:np.c_[np.zeros((len(p),3)),ids[m_]/255.],COLOR_1=lambda:np.tile([64/255,128/255,128/255,63/255],(len(p),1)),COLOR_2=lambda:np.tile([1.,0,0,0],(len(p),1)),TEXCOORD_0=lambda:A['TEXCOORD_0'][m_],TEXCOORD_1=lambda:p[:,:2]*.165,TEXCOORD_2=lambda:np.tile([.001,.998],(len(p),1)),TEXCOORD_3=lambda:np.tile([0.,1.],(len(p),1)))
    def ecrit(i,x):
        q=dict(g['accessors'][i]);x=np.ascontiguousarray(np.asarray(x).astype(DT[q['componentType']]))
        while len(buf)%4:buf.append(0)
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=x.nbytes));buf.extend(x.tobytes());[q.pop(y,None) for y in('byteOffset','sparse','min','max')];q.update(bufferView=len(g['bufferViews'])-1,count=len(x))
        if q['type']=='VEC3':q['min']=x.min(0).tolist();q['max']=x.max(0).tolist()
        g['accessors'].append(q);return len(g['accessors'])-1
    FF=np.r_[f,ir+len(p)];n0=liste(FF);FF=FF[range_(FF)];print('   liste sommets',n0,'->',liste(FF),'place',liste(I0))
    p0['attributes']={y:ecrit(i,np.r_[np.asarray(N_[y](),float),A[y][ur].astype(float)]) for y,i in p0['attributes'].items()};p0['indices']=ecrit(p0['indices'],FF.reshape(-1,1));g['buffers'][0]['byteLength']=len(buf)
    tm=f'{S}{v}/bas_src/{nom}';os.makedirs(tm,exist_ok=True);json.dump(g,open(f'{tm}/{stem}.gltf','w'));open(f"{tm}/{g['buffers'][0]['uri']}",'wb').write(bytes(buf));np.savez(W+'corps.npz',pos=np.r_[p,X[ur]].astype('f4'),idx=np.r_[f,ir+len(p)],tag=np.r_[k,np.ones(nr,int)])
    aut=[0]+[np.char.startswith(np.array(nom_os)[lit(q['attributes']['JOINTS_0'])[:,0].astype(int)].astype(str),('wheel','hub','tyre','rim')).mean()>.5 if 0 else np.mean([str(x).startswith(('wheel','hub','tyre','rim')) for x in np.array(nom_os)[lit(q['attributes']['JOINTS_0'])[:,0].astype(int)]])>.5 for q in pr[1:]]   # piece a part = roues : gardee
    out=f'{S}{v}/bas_from/{arc}/{nom}';r=subprocess.run([sys.executable,'tools/import/transplant_groups.py',tm,stem,W,out,'chassis','empty='+','.join(f'0.{i}' for i in range(1,len(pr)) if not aut[i])],capture_output=True,text=True,encoding='utf8');print(v,nom,'place',cap[0],'pose',(o+nr,len(f)+len(Ir)),'roues',len(Ir),'os roues' if wr.any() else 'zone roues','ids',(pe,no,gl),[l for l in r.stdout.split('\n') if l.startswith('empty')][:1] if r.returncode==0 else 'ECHEC '+(r.stdout+r.stderr)[-600:],flush=True)
for v in sys.argv[1:]:fait(v)
