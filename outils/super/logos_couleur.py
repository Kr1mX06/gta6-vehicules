"""logos_couleur.py <voiture> [--planche] : tous les ecussons du modele source (faces exactes, vraies images) -> groupe "ecu", emplacement ecusson d'origine a os par sommet.
Image : tex/<voiture>.png (1024 x 1024, coin blanc pour les pieces sans dessin). Os de chaque ecusson = celui de la piece dessous. Remplace logos_relief.
reglages.json "couleur" : {"hi":emplacement,"mid":...,"avec":groupe partage (housing),"sauf":[[x,y,z,r]...]}"""
import sys,json,re,subprocess,numpy as np
from pathlib import Path
from collections import defaultdict
from PIL import Image,ImageFilter
S=Path(__file__).resolve().parent;sys.path.insert(0,str(S));import emblemes
v=sys.argv[1];W=S/v;J=json.loads((W/'reglages.json').read_text());K=J['couleur'];C0=np.array(J['volant_centre'],float)
src=(S/'logos_relief.py').read_text(encoding='utf8');exec(src[src.index('nz=lambda'):src.index("R=J['relief']")]+src[src.index('def surface'):src.index("for g in('groups'")])
BL=__import__('os').path.expanduser('~/scoop/apps/blender/current/blender.exe')
A,image=emblemes.charge(v);
for a in A:   # dos de plaque sans dessin (uv reduites a un point) : ote, sinon il se melange avec devant
    if a['im'] is not None and np.ptp(a['U'].reshape(-1,2),0).min()>.5 and len(a['P'])>20:
        q=np.ptp(a['U'],1).max(1);P=a['P'];d3=np.ptp(P,1).max(1);g=~((q<.03)&(d3>.05))
        if not g.all():a['P'],a['U']=P[g],a['U'][g];print('dos ote',a['im'],(~g).sum())
UNI=[a for a in A if a['im'] in K.get('accent',[])];AX=[float(x) for x in emblemes.env(v)['ESSIEUX'].split(',')]
def garde(a):
    c=a['c'];r=min(np.hypot(c[1]-y,c[2]-AX[2]) for y in AX[:2])
    return a['im'] is not None and a['im'] not in K.get('sans',[]) and a['aire']>1.5e-5 and a['t']<=K.get('tmax',9) and not(abs(c[0])>.7 and r<.33) and not any(np.linalg.norm(c-s[:3])<s[3] for s in K.get('sauf',[])) and not (len(a['P'])<=4 and a['t']<.026 and not any(np.linalg.norm(c-s[:3])<s[3] for s in K.get('petits',[])))   # etriers et moyeux : roues du jeu
A=[a for a in A if garde(a)];ims=sorted({a['im'] for a in A})
# --- images : lettres sombres seules -> argent, relief grave eclaire dans le dessin
RGB={};alpha={}
def lit(k):
    a=np.asarray(image(k)).astype(float);f=K.get('image',{}).get(str(k))
    if f:x=Image.open(W/f).convert('RGB').resize(a.shape[1::-1],Image.LANCZOS);a=np.dstack([np.asarray(x).astype(float),a[...,3]])
    return a
for k in ims:
    a=lit(k);al=a[...,3].copy();a=a[...,:3].copy();r=emblemes.RELIEF.get((v,k))
    H_,L_=al.shape
    if r is not None:
        n=np.asarray(image(r).convert('RGB').resize(al.shape[::-1],Image.LANCZOS)).astype(float)/127.5-1;n0=n;n=n-np.dstack([np.asarray(Image.fromarray(np.float32(n[...,c])).resize((L_//16,H_//16),Image.BOX).resize((L_,H_),Image.BICUBIC)) for c in(0,1,2)]) if K.get('relief_local') else n;e=np.clip((n[...,0]-np.median(n[...,0]))*.5+(n[...,1]-np.median(n[...,1]))*.85,-1,1);n=n0;a=np.clip(a*(1+.75*e[...,None])+np.clip(e,0,1)[...,None]*95,0,255)
    MG=None
    for kk,u,*opt in K.get('grave',[]):   # lettres seulement gravees : hauteur refaite depuis le relief (pentes lentes otees), lettres argent sur fond sombre ; 'copie' = memes lettres que zone d'avant
        if kk==k and r is not None:
            H,L=al.shape;y0,y1,x0,x1=int(u[1]*H),int(u[3]*H),int(u[0]*L),int(u[2]*L);z=a[y0:y1,x0:x1]
            if 'copie' in opt:m=np.asarray(Image.fromarray(np.uint8(MG[...,0]*255)).resize((x1-x0,y1-y0),Image.LANCZOS)).astype(float)[...,None]/255
            else:
                g=[np.pad(n[y0:y1,x0:x1,c]-np.median(n[y0:y1,x0:x1,c]),24) for c in(0,1)];fy,fx=np.meshgrid(np.fft.fftfreq(g[0].shape[0]),np.fft.fftfreq(g[0].shape[1]),indexing='ij')
                h=np.fft.ifft2((-1j*fx*np.fft.fft2(-g[0])-1j*fy*np.fft.fft2(g[1]))/(fx**2+fy**2+(1/(y1-y0))**2)).real[24:-24,24:-24];h=h-np.median(h);m=np.clip(h/np.percentile(h,98.5)*1.35-.18,0,1)[...,None];MG=m
            a[y0:y1,x0:x1]=np.minimum(z,26)*(1-m)+m*222
    RGB[k]=a
    if al.min()<250:Image.fromarray(np.uint8(al)).save(W/f'alpha{k}.png');alpha[k]=al
# --- pieces : opaques telles quelles, transparentes decoupees
C={};Z={}
def boite(a):u=np.clip(a['U'].reshape(-1,2),0,1);return np.r_[u.min(0),u.max(0)]
for i,a in enumerate(A):
    a['U']=a['U']-np.floor(a['U'].reshape(-1,2).min(0)+.07);a['dec']=False
    if a['im'] in alpha:
        al=alpha[a['im']];w=np.random.default_rng(0).dirichlet((1,1,1),40);p=np.clip(np.einsum('kj,tjc->tkc',w,a['U']).reshape(-1,2),0,.999);h,l=al.shape;op=(al[(p[:,1]*h).astype(int),(p[:,0]*l).astype(int)]>127).mean()
        if op<.03:a['vide']=True;continue
        if op<.97:
            u=np.clip(a['U'].reshape(-1,2),0,1);bx=(u[:,0].min(),1-u[:,1].max(),u[:,0].max(),1-u[:,1].min());l=contours(bx,K.get('eps',.0025),f"alpha{a['im']}.png",127.)
            if l:a['dec']=True;[C.__setitem__(f'l{i}_{k}',p) for k,p in enumerate(l)]
if C:
    np.savez(W/'contours.npz',**C);(W/'plein.npz').unlink(missing_ok=True);x=subprocess.run([BL,'-b','--factory-startup','-P',str(S/'remplit.py'),'--',str(W/'contours.npz'),str(W/'plein.npz')],capture_output=True,text=True,timeout=90);assert (W/'plein.npz').exists(),x.stdout[-500:];Z=dict(np.load(W/'plein.npz'))
REC=[]   # zones utiles par image, fusionnees si elles se touchent
for a in A:
    if a.get('vide'):continue
    b=boite(a);k=a['im'];w=RGB[k];som=False
    if a['dec']:
        h,l=alpha[k].shape;y0,y1,x0,x1=int(b[1]*h),int(np.ceil(b[3]*h)),int(b[0]*l),int(np.ceil(b[2]*l));m=alpha[k][y0:y1,x0:x1]>150;px=w[y0:y1,x0:x1][m];som=str(k) not in K.get('image',{}) and len(px) and np.median(px.max(1))<85 and np.percentile(px.max(1)-px.min(1),92)<30
    q=w[int(b[1]*w.shape[0]):max(int(b[1]*w.shape[0])+1,int(b[3]*w.shape[0])),int(b[0]*w.shape[1]):max(int(b[0]*w.shape[1])+1,int(b[2]*w.shape[1]))].reshape(-1,3)
    if not a['dec'] and q.std(0).max()<7:c=(b[:2]+b[2:])/2;a['U'][:]=c;b=np.r_[c,c]   # zone unie : un point suffit
    if som:w[y0:y1,x0:x1]=np.where(m[...,None],np.clip(w[y0:y1,x0:x1]*.5+178,0,232),w[y0:y1,x0:x1])
    b=b+np.array([-1,-1,1,1])*1.5/w.shape[1]
    while 1:
        t=[r for r in REC if r[0]==k and (r[1][:2]<b[2:]).all() and (b[:2]<r[1][2:]).all()]
        if not t:break
        for r in t:b=np.r_[np.minimum(b[:2],r[1][:2]),np.maximum(b[2:],r[1][2:])];REC=[x for x in REC if x is not r]
    REC.append((k,b.clip(0,1)))
for k,al in alpha.items():   # couleur etalee sous fond transparent
    m=al>=170;a=RGB[k]
    for _ in range(12):
        for ax,d in((0,1),(0,-1),(1,1),(1,-1)):k_=~m&np.roll(m,d,ax);a[k_]=np.roll(a,d,ax)[k_];m=m|k_
TW,TH=K['taille'];BD=3
def range_(s):   # etageres, plus hautes d'abord
    R=[]
    for k,b in REC:h,l=RGB[k].shape[:2];p=(1.7 if l<512 else 1)*(.55 if h<l else 1)*s;R.append((max(6,int((b[2]-b[0])*l*p)),max(6,int((b[3]-b[1])*h*p)),k,b))
    R.sort(key=lambda r:-r[1]);x=y=H=0;o=[]
    x=26;H=26   # carre blanc en haut a gauche
    for w,h,k,b in R:
        if x+w+2*BD>TW:x=0;y+=H;H=0
        if w+2*BD>TW or y+h+2*BD>TH:return None
        o.append((k,b,x+BD,y+BD,w,h));x+=w+2*BD;H=max(H,h+2*BD)
    return o
sc=next(s for s in np.arange(2,.1,-.02) if range_(s));RG=range_(sc);at=np.full((TH,TW,3),16,'u1');at[:24,:24]=255;BLANC=(12/TW,1-12/TH)
for k,b,x,y,w,h in RG:
    H,L=RGB[k].shape[:2];im=Image.fromarray(np.uint8(RGB[k].clip(0,255))).resize((w,h),Image.LANCZOS,box=(b[0]*L,b[1]*H,b[2]*L,b[3]*H))
    if w>1.3*(b[2]-b[0])*L:im=im.filter(ImageFilter.UnsharpMask(1.6,120,2))
    at[y-BD:y+h+BD,x-BD:x+w+BD]=np.pad(np.asarray(im),((BD,BD),(BD,BD),(0,0)),mode='edge')
Image.fromarray(at).save(W/'atlas.png');print('image',(TW,TH),'echelle %.2f'%sc,len(RG),'zones')
def uva(k,u):   # uv du modele (v vers bas) -> uv image commune, v vers haut
    u=np.clip(u,0,1);c=u.mean(0);_,b,x,y,w,h=min((r for r in RG if r[0]==k),key=lambda r:np.maximum(r[1][:2]-c,c-r[1][2:]).max());q=((u-b[:2])/(b[2:]-b[:2])).clip(0,1);return np.c_[(x+q[:,0]*w)/TW,1-(y+q[:,1]*h)/TH]
def unit(P,U):   # soudure des sommets
    k=np.round(np.c_[P/1e-5,U/1e-4]).astype(int);_,f,i=np.unique(k,axis=0,return_index=True,return_inverse=True);return P[f],U[f],i.ravel().reshape(-1,3)
Q={}
for i,a in enumerate(A):   # pieces opaques trop fines : allegees (bord et dessin gardes)
    m=int(50+a['t']*250)
    if not a.get('vide') and not a['dec'] and len(a['P'])>m*1.3:P,U,F=unit(a['P'].reshape(-1,3),a['U'].reshape(-1,2));Q.update({f'P{i}':P,f'U{i}':U,f'F{i}':F,f'n{i}':m})
if Q:
    np.savez(W/'lourd.npz',**Q);x=subprocess.run([BL,'-b','--factory-startup','-P',str(S/'allege.py'),'--',str(W/'lourd.npz'),str(W/'leger.npz')],capture_output=True,text=True,timeout=90);L=dict(np.load(W/'leger.npz'))
    for i,a in enumerate(A):
        if f'P{i}' in L and len(L[f'P{i}']):a['P'],a['U']=L[f'P{i}'],L[f'U{i}']
P_=[]
for i,a in enumerate(A):
    if a.get('vide'):continue
    P,U,F=unit(a['P'].reshape(-1,3),a['U'].reshape(-1,2))
    if a['dec']:
        Uh=np.c_[U[:,0],1-U[:,1]];p2,f=Z[f'l{i}_v'],Z[f'l{i}_t'].copy();p,n,m=surface(P,Uh,F,p2);ok=m>-.05;f=f[ok[f].all(1)]
        if not len(f):continue
        uu,ii=np.unique(f,return_inverse=True);P,n,U=p[uu],n[uu],np.c_[p2[uu][:,0],1-p2[uu][:,1]];F=ii.reshape(-1,3);c=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);s=(c*n[F[:,0]]).sum(1)<0;F[s]=F[s][:,::-1]
    else:
        c=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);n=np.zeros_like(P);[np.add.at(n,F[:,k],c) for k in range(3)]
        b=(n*n).sum(1)<1e-16;n[b]=a['n'];n=nz(n)
    if not len(F):continue
    P_.append(dict(P=P,N=n,U=uva(a['im'],U),F=F,a=a['aire'],c=a['c'],n=a['n'],t=a['t'],im=a['im']))
print('ecussons',len(P_),'images',len(ims),'decoupes',sum(a['dec'] for a in A))
E={}
k=-1
for l in (W/'slots.txt').read_text().split('\n'):
    m=re.match(r'(\d+\.\d+) L0 sh \w+ v(\d+) t(\d+)',l)
    if m:
        k+=m[1]=='0.0';E[('groups','groups_mid')[k],m[1]]=(int(m[2]),int(m[3]))
jt=(W/'journal/matiere_groups.txt').read_text(encoding='utf8',errors='replace');th=np.radians(float(re.search(r'axe jante ([\d.-]+)',jt)[1]));os_=np.radians(J['volant_angle_os'])
Rx=lambda q:np.array([[1,0,0],[0,np.cos(q),-np.sin(q)],[0,np.sin(q),np.cos(q)]]);x0,x1=np.array([0,-np.cos(th),np.sin(th)]),np.array([0,-np.cos(os_),np.sin(os_)]);R=min((Rx(th-os_),Rx(os_-th)),key=lambda R:np.linalg.norm(R@x0-x1));CV=np.array([float(x) for x in re.search(r'volant centre \[(.*?)\]',jt)[1].split()])
def rayons(e,T0,T1,TR,TB):
    """150 rayons le long de la normale : (plus haute piece au-dessus, 9 mm maxi ; os de la piece la plus proche, dessus ou dessous, 25 mm maxi)"""
    lo,hi=e['P'].min(0)-.025,e['P'].max(0)+.025;ks=((T0<=hi)&(T1>=lo)).all(1);t=TR[ks];tb=TB[ks]
    if not len(t):return 0,None
    r=np.random.default_rng(1);f=e['F'];ar=np.linalg.norm(np.cross(e['P'][f[:,1]]-e['P'][f[:,0]],e['P'][f[:,2]]-e['P'][f[:,0]]),axis=1);j=np.r_[r.choice(len(f),110,p=ar/ar.sum()),r.integers(0,len(f),40)];w=r.dirichlet((1,1,1),150);p=np.einsum('kj,kjc->kc',w,e['P'][f[j]]);d=nz(np.einsum('kj,kjc->kc',w,e['N'][f[j]]))
    A_=t[:,0];u,v_=t[:,1]-A_,t[:,2]-A_;nt=np.cross(u,v_);qq=(nt*nt).sum(1)+1e-30;o=0;bz=np.full(150,.025);bb=np.full(150,'',object)
    for x in range(0,len(t),800):
        A1,u1,v1,n1,q1=A_[x:x+800],u[x:x+800],v_[x:x+800],nt[x:x+800],qq[x:x+800];de=d@n1.T;s=p[:,None]-A1;z=-(s*n1).sum(2)/np.where(abs(de)<1e-14,1e-14,de);h=s+z[...,None]*d[:,None];b1=(np.cross(h,v1)*n1).sum(2)/q1;b2=(np.cross(u1,h)*n1).sum(2)/q1;y=(de>0)&(b1>=0)&(b2>=0)&(b1+b2<=1)
        g=y&(z>0)&(z<.009)
        if g.any():o=max(o,z[g].max())
        c=np.where(y,abs(z),9.);k=c.argmin(1);m=c[np.arange(150),k];ok=m<bz;bz[ok]=m[ok];bb[ok]=tb[x:x+800][k[ok]]
    c={x:(bb==x).sum() for x in set(bb.tolist())-{''}};return o,max(c,key=c.get) if c else None
for g,q in(('groups','hi'),('groups_mid','mid')):
    G=W/g;pts=[];os=[];TR=[];TB=[]   # pieces dessous : milieu des triangles visibles + os
    for f in G.glob('*.npz'):
        if f.stem in('badge','ecu','glass','lens_f','lens_r'):continue
        d=np.load(f)
        if 'tags' not in d:continue
        I=d['idx'].astype(int);p=d['pos'].astype(float)[I];TR.append(p);b=np.array([str(t).split('@b.')[-1] for t in d['tags']])[d['tag'][I[:,0]]];TB.append(b)
        for w in((1/3,1/3,1/3),(.8,.1,.1),(.1,.8,.1),(.1,.1,.8),(.45,.45,.1),(.1,.45,.45),(.45,.1,.45)):pts.append(np.einsum('j,tjc->tc',w,p));os.append(b)
    pts=np.concatenate(pts);os=np.concatenate(os);TR=np.concatenate(TR);TB=np.concatenate(TB).astype(object);T0,T1=TR.min(1),TR.max(1);V,I_=E[g,K[q]];out={k:[] for k in('pos','nrm','uv','tag')};F=[];tags=[];n=0;t=0
    if K.get('avec'):
        h=G/(K['avec']+'.npz');h.exists() and h.replace(str(h)+'.avant')   # relance possible
        d=dict(np.load(G/(K['avec']+'.npz.avant')));tags=[str(x) for x in d['tags']];n=len(d['pos']);t=len(d['idx']);out['pos'].append(d['pos']);out['nrm'].append(d['nrm']);out['uv'].append(np.tile(BLANC,(n,1)));out['tag'].append(d['tag']);F.append(d['idx'].astype(int))
    fait=laisse=0;cv=None;bilan={}
    if K.get('volant') and q=='hi':   # modele source sans ecusson de volant : ecusson avant reduit, pose sur coussin (repere os)
        e=min(P_,key=lambda e:np.linalg.norm(e['c']-np.array(K['volant']['de'])));bas=lambda n_:(lambda u:np.stack([np.cross(u,n_),u,n_]))(nz((np.array([0,0,1.])-n_[2]*n_)[None])[0])
        n0=nz(np.asarray(e['N']).mean(0)[None])[0];a_=R@x0;m0=(e['P'].min(0)+e['P'].max(0))/2;l=(e['P']-m0)@bas(n0).T;ec=K['volant']['larg']/np.ptp(l[:,0]);l*=ec;r_=np.random.default_rng(2);t_v=TR[TB=='steeringwheel'];w=r_.dirichlet((1,1,1),60);ps=(np.einsum('kj,tjc->tkc',w,t_v).reshape(-1,3)-CV)@bas(a_).T
        c_=np.array(K['volant'].get('decal',[0,0]));z_=(np.abs(ps[:,:2]-c_)<np.abs(l[:,:2]).max(0)*.9).all(1);print('coussin sous ecusson : profondeur mm',(np.percentile(ps[z_,2],[0,50,100])*1000).round(1),'points',z_.sum());l[:,2]-=l[:,2].min();l[:,:2]+=c_;l[:,2]+=ps[z_,2].max()+.0006
        P=l@bas(a_)+CV;N=e['N']@bas(n0).T@bas(a_);tags.append('ecu@b.steeringwheel');out['pos'].append(P);out['nrm'].append(N);out['uv'].append(e['U']);out['tag'].append(np.full(len(P),len(tags)-1));F.append(e['F']+n);n+=len(P);t+=len(e['F']);fait+=1;bilan['steeringwheel']=1;print('ecusson volant',len(P),len(e['F']))
    for e in sorted(P_,key=lambda e:(not(np.linalg.norm(e['c']-C0)<.075 or abs(e['c'][0])<.12 and abs(e['c'][1])>1.9 or e['c'][2]>.3 and abs(e['c'][0])>.85),-e['a'])):
        if q=='mid' and e['t']<.035 or n+len(e['P'])>V-2 or t+len(e['F'])>I_-2:laisse+=1;continue
        vol=np.linalg.norm(e['c']-C0)<.075;h=.0008 if vol else .0016
        if not vol:o_,b=rayons(e,T0,T1,TR,TB)
        if vol:b='steeringwheel'
        elif not b:
            j=np.stack([np.argpartition(((pts-p)**2).sum(1),5)[:5] for p in e['P'][::max(1,len(e['P'])//16)]]);u,c=np.unique(os[j],return_counts=True);b=str(u[c.argmax()])
        if not vol:h=max(h,o_+.0009)
        if b=='steeringwheel' and not vol:b='interior'
        P=e['P']+e['N']*h;N=e['N']
        if vol:P=(P-CV)@R.T+CV;N=N@R.T;cv=P if cv is None or len(P)>len(cv) else cv
        s='ecu@b.'+b
        if s not in tags:tags.append(s)
        out['pos'].append(P);out['nrm'].append(N);out['uv'].append(e['U']);out['tag'].append(np.full(len(P),tags.index(s)));F.append(e['F']+n);n+=len(P);t+=len(e['F']);fait+=1;bilan[b]=bilan.get(b,0)+1
    d={k:np.concatenate(x).astype('u1' if k=='tag' else 'f4') for k,x in out.items()};d.update(idx=np.concatenate(F).astype('u4'),tags=np.array(tags));np.savez(G/'ecu.npz',**d)
    if cv is not None:np.save(G/'centre_volant.npy',np.load(G/'axe_volant.npy') if 'volant_axe' in J else (cv.min(0)+cv.max(0))/2)
    if UNI:   # pieces unies sans dessin : couleur secondaire, dans trim_b (os par sommet)
        h=G/'trim_b.npz';av=G/'trim_b.npz.avant';av.exists() or h.rename(av);t_=dict(np.load(av));tg=[str(x) for x in t_['tags']]
        for a in UNI:
            P,_,F_=unit(a['P'].reshape(-1,3),a['P'].reshape(-1,3)[:,:2]*0);c=np.cross(P[F_[:,1]]-P[F_[:,0]],P[F_[:,2]]-P[F_[:,0]]);N=np.zeros_like(P);[np.add.at(N,F_[:,k],c) for k in range(3)];N=nz(N);_,b=rayons(dict(P=P,N=N,F=F_),T0,T1,TR,TB);b='accent@b.'+(b or 'bodyshell');b in tg or tg.append(b);o_=len(t_['pos'])
            ad=dict(pos=P,nrm=N,tag=np.full(len(P),tg.index(b)),tan=np.tile([1.,0,0,1],(len(P),1)))
            for x in t_:
                if x not in('idx','tags'):t_[x]=np.concatenate([t_[x],np.asarray(ad.get(x,np.zeros((len(P),2)))).astype(t_[x].dtype)])
            t_['idx']=np.concatenate([t_['idx'],(F_+o_).astype(t_['idx'].dtype)]);t_['tags']=np.array(tg)
        with open(h,'wb') as x:np.savez(x,**t_)
        print(g,'pieces unies',len(UNI),'trim_b',len(t_['pos']),len(t_['idx']))
    (G/'badge.npz').unlink(missing_ok=True)
    print(g,K[q],f'sommets {n}/{V} triangles {t}/{I_} poses {fait} laisses {laisse}',bilan)
