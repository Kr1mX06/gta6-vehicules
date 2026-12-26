"""jante.py <voiture> <rim_du_jeu> [av|ar] : vraie jante -> 3 niveaux (proche, _mid, loin) au format du jeu, dans imp/ ; budgets sommets/triangles d'origine respectes."""
import sys,os,json,subprocess,shutil,numpy as np
from collections import Counter
os.chdir('C:/ps5-autoloader/krims-menu/vimod');sys.path[:0]=['tools','game/custom/jantes'];from gta6hash import hash64;from lis import *
v,stem=sys.argv[1:3];b=sys.argv[3] if len(sys.argv)>3 else 'av';J='game/custom/jantes/';A='game/donor/vehicles_wheels/';DT={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4',5120:'i1',5122:'<i2'}
def sommets(p,f,ang=38):   # normales : coupe aux aretes vives
    T=p[f];n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);l=np.linalg.norm(n,axis=1);k=l>1e-10;f=f[k];n=n[k];N=n/np.linalg.norm(n,axis=1)[:,None];vt=[[] for _ in p];[vt[x].append(i) for i,t in enumerate(f) for x in t];c=np.cos(np.radians(ang));O={};PP=[];NN=[];F=np.empty_like(f)
    for i,t in enumerate(f):
        for s,x in enumerate(t):
            q=np.array(vt[x]);m=n[q[N[q]@N[i]>c]].sum(0);m/=np.linalg.norm(m)+1e-12;key=(x,)+tuple((m*24).round().astype(int))
            if key not in O:O[key]=len(PP);PP.append(p[x]);NN.append(m)
            F[i,s]=O[key]
    return np.array(PP),np.array(NN),F
RL=dict(porsche=.05,bmw=.056,sf90=.05,huracan=.062,senna=.036,pagani=.031,aventador=.055,f8=.058,divo=.05,rs6=.055,m5=.052)[v]   # rayon disque logo (matiere 252, image plane dans TEXCOORD_2 comme jantes du jeu)
def premier(f,*a):
    x=f.reshape(-1);_,i=np.unique(x,return_index=True);o=np.unique(x)[np.argsort(i)];r=np.empty(x.max()+1,int);r[o]=np.arange(len(o));return r[f],*[z[o] for z in a]
def paquets(I,Q):
    vt={};[vt.setdefault(x,[]).append(t) for t,f in enumerate(I.tolist()) for x in f];F=I.tolist();L=np.ones(len(I),bool);o=[];V=set();n=0;bord=set();c=Q[0]
    while len(o)<len(I):
        best=min(((sum(x not in V for x in F[t]),sum(sum(L[u] for u in vt[x]) for x in F[t]),t) for t in bord),default=None);t=best[2] if best else int(np.where(L,((Q-c)**2).sum(1),9e9).argmin())
        if n==128 or len(V|set(F[t]))>128:V=set();n=0;bord=set();c=Q[t]
        o.append(t);L[t]=False;n+=1;V|=set(F[t]);bord.discard(t)
        for x in F[t]:bord|={u for u in vt[x] if L[u]}
    return np.array(o)
def poids(P,Pd,Jd,Wd,nm):
    r=np.hypot(P[:,1],P[:,2]);n=len(P);D=np.zeros((n,len(nm)));Dd=np.zeros((len(Pd),len(nm)));[np.add.at(Dd,(np.arange(len(Pd)),Jd[:,k].astype(int)),Wd[:,k]) for k in range(4)];i=nm.index
    off,non,ins=i('rim_offset_mover_lf'),i('rim_non_dmg_lf'),i('rim_inside_edge_lf');s=((r-.2)/.2).clip(0,1);D[:,off]=1-s;D[:,non]=s   # branches -> jante
    e=(r>.4)&(P[:,0]>-.17);z=((P[:,0]+.17)/.36).clip(0,1)*((r-.4)/.04).clip(0,1);D[e]=0;D[e,non]=1-z[e];D[e,ins]=z[e]   # tambour : suit largeur
    lv=np.nonzero((r>.443)&(P[:,0]<-.176))[0];g=np.nonzero((np.hypot(Pd[:,1],Pd[:,2])>.443)&(Pd[:,0]<-.17))[0]
    for a in lv:D[a]=Dd[g[((Pd[g]-P[a])**2).sum(1).argmin()]]   # bord exterieur : deformation comme l'origine
    o=np.argsort(-D,1)[:,:4];w=np.take_along_axis(D,o,1);w/=w.sum(1)[:,None];o[w==0]=0;return o,w
for niv in os.environ.get('NIV','_hi,_mid,').split(','):
    n=stem+niv;src=A+'niv/'+n;h=f'{hash64(n):016x}'
    if not glob.glob(src+'/**/*.gltf',recursive=True):subprocess.run(['cmd','/c',r'bin\openrage-wsl.cmd','rpf9','export',A+'vehicles_wheels.rpf','--out',src,'--kind','drawable','--under',f'vehicles_wheels.rpf/hash_{h}.drawable','--exe','game/eboot.self.bin'],capture_output=True)
    f,g,buf=charge(src);pr=g['meshes'][0]['primitives'][0];at=pr['attributes'];d={k:acc(g,buf,i)[0].astype(float) for k,i in at.items()};Nd=len(d['POSITION']);Td=g['accessors'][pr['indices']]['count']//3
    ns=24 if niv else 8;Nd-=ns+1;Td-=ns;cible=int(Td*float(os.environ.get('MARGE','1')));os.makedirs(J+'niv',exist_ok=True)
    while True:
        o=J+f'niv/{v}{niv}.npz';r=subprocess.run([__import__('os').path.expanduser('~/scoop/apps/blender/current/blender.exe'),'-b','--factory-startup','--disable-autoexec','-P',J+'allege.py','--',J+f'net/{v}_{b}.npz',o,str(cible)],capture_output=True,text=True).stdout;q=np.load(o);P,N,F=sommets(q['pos'],q['idx'])
        if len(P)<=Nd and len(F)<=Td:break
        cible=int(min(cible,len(F))*min(.97,Nd/len(P)))
        essai=globals().get('essai',0)+1
        if essai>8 and not niv:   # niveau lointain : plancher de reduction atteint -> normales douces puis petits morceaux enleves (26/12, jante 007)
            f_=q['idx'];p_=q['pos'];_,jj=np.unique(p_.round(4),axis=0,return_inverse=True);jj=jj.ravel();r_=np.arange(jj.max()+1)
            while True:
                m_=r_[jj[f_]].min(1);z_=r_.copy();[np.minimum.at(z_,jj[f_][:,k],m_) for k in range(3)];z_=z_[z_]
                if (z_==r_).all():break
                r_=z_
            il=r_[jj[f_[:,0]]];ai=np.linalg.norm(np.cross(p_[f_[:,1]]-p_[f_[:,0]],p_[f_[:,2]]-p_[f_[:,0]]),axis=1);A_=np.bincount(il,ai);ordre=np.argsort(-A_);garde=[]
            for w in ordre[A_[ordre]>0]:
                P2,N2,F2=sommets(p_,f_[np.isin(il,garde+[w])],80)
                if len(P2)<=Nd and len(F2)<=Td:garde.append(w)
            P,N,F=sommets(p_,f_[np.isin(il,garde)],80);print('niveau lointain : morceaux gardes',len(garde),'aire %.0f%%'%(100*A_[garde].sum()/A_.sum()),end=' ');break
    P=P*[-1,1,1];N=N*[-1,1,1];F=F[:,::-1];F=F[paquets(F,P[F].mean(1))]
    na=np.linspace(0,2*np.pi,ns,endpoint=False);S0=np.load(J+f'net/{v}_{b}.npz')['pos'].reshape(-1,3);xl=-float(S0[np.hypot(S0[:,1],S0[:,2])<RL*1.02,0].max())-.003;o0=len(P);D=np.r_[[[xl,0,0]],np.c_[np.full(ns,xl),RL*np.cos(na),RL*np.sin(na)]];Fl=np.array([[o0,o0+1+(i+1)%ns,o0+1+i] for i in range(ns)])
    P=np.r_[P,D];N=np.r_[N,np.tile([-1.,0,0],(ns+1,1))];lg=np.arange(len(P))>=o0;Fl=Fl if np.cross(P[Fl[0,1]]-P[Fl[0,0]],P[Fl[0,2]]-P[Fl[0,0]])[0]<0 else Fl[:,::-1];F=np.r_[F,Fl]
    F,P,N,lg=premier(F,P,N,lg);m=len(P);nm=[g['nodes'][j]['name'] for j in g['skins'][0]['joints']];jo,we=poids(P,d['POSITION'],d['JOINTS_0'],d['WEIGHTS_0'],nm)
    ref=np.nonzero((np.hypot(d['POSITION'][:,1],d['POSITION'][:,2])>.18)&(d['POSITION'][:,0]<-.1))[0];com=lambda k:np.array(Counter(map(tuple,d[k][ref].round(5).tolist())).most_common(1)[0][0]);t=np.cross(N,[1,0,0.]);t[np.linalg.norm(t,axis=1)<.05]=[0,1,0];t-=N*(t*N).sum(1)[:,None];t/=np.linalg.norm(t,axis=1)[:,None]
    t[lg]=[0,-1,0]
    pres=np.array([((d['POSITION']-x)**2).sum(1).argmin() for x in P]);new={}
    def ecrit(i,x):
        a=dict(g['accessors'][i]);x=np.ascontiguousarray(np.asarray(x).astype(DT[a['componentType']]))
        while len(buf)%4:buf.append(0)
        g['bufferViews'].append({'buffer':0,'byteOffset':len(buf),'byteLength':x.nbytes});buf.extend(x.tobytes());a.pop('byteOffset',None);a.pop('sparse',None);a.update(bufferView=len(g['bufferViews'])-1,count=len(x));a.pop('min',None);a.pop('max',None)
        if a['type']=='VEC3':a['min']=x.min(0).tolist();a['max']=x.max(0).tolist()
        g['accessors'].append(a);return len(g['accessors'])-1
    for k,i in at.items():
        x={'POSITION':lambda:P,'NORMAL':lambda:N,'TANGENT':lambda:np.c_[t,np.ones(m)],'JOINTS_0':lambda:jo,'WEIGHTS_0':lambda:we,'TEXCOORD_1':lambda:d[k][pres]}.get(k,lambda:np.tile(com(k),(m,1)))()
        if k=='TANGENT':x[lg,3]=-1
        if k=='COLOR_1':x[lg,3]=x[lg,3]*0+(252/255 if x.max()<=1.01 else 252)
        if k=='TEXCOORD_2':x[lg]=np.c_[.5-P[lg,1]/(2*RL),.5-P[lg,2]/(2*RL)]
        new[k]=ecrit(i,x)
    pr['attributes']=new;pr['indices']=ecrit(pr['indices'],F.reshape(-1,1));g['buffers'][0]['byteLength']=len(buf);z=J+f'imp/vehicles_wheels.rpf/hash_{h}.drawable';shutil.rmtree(z,ignore_errors=True);os.makedirs(z);s=os.path.basename(f)[:-5];g['buffers'][0]['uri']=s+'.bin';open(z+f'/{s}.bin','wb').write(bytes(buf));json.dump(g,open(z+f'/{s}.gltf','w'))
    print('disque logo',lg.sum(),'x',round(xl,3),end=' ');print(v,n,'sommets',m,'/',Nd,'tri',len(F),'/',Td,'rayon %.3f'%np.hypot(P[:,1],P[:,2]).max(),'dos branches x %.3f origine %.3f'%(P[np.hypot(P[:,1],P[:,2])<.38,0].max(),d['POSITION'][np.hypot(d['POSITION'][:,1],d['POSITION'][:,2])<.38,0].max()),flush=True)
