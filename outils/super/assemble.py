"""assemble.py <voiture> [--sec] : groupes -> archive, charnieres, volant, siege, retouches, controles. Reprend porsche/outils/{assemble,fin}.py."""
import sys,os,json,shutil,subprocess,glob,hashlib
from pathlib import Path
import numpy as np
sys.path.insert(0,'C:/ps5-autoloader/krims-menu/vimod/tools/research')
os.chdir('C:/ps5-autoloader/krims-menu/vimod');sys.path.insert(0,'C:/ps5-autoloader/krims-menu/vimod/tools/import')
import import_car as I
nomv=sys.argv[1];work=I.ROOT/'game/custom/super'/nomv;J=json.loads((work/'reglages.json').read_text());I.PROFILE_NAME=J['profil'];prof=I.load_profile(J['profil'])
arc,frag,mid=prof['archive']['name'],prof['fragment'],prof['mid']['fragment'];base,export=I.donor_paths(prof);T=I.TOOLS/'import';frm=work/'from';py=sys.executable
D=I.ROOT/'game/donor'/Path(arc).stem
if J.get('base'):base=I.ROOT/J['base'];assert base.stat().st_size==prof['archive']['size'],base   # archive finie d'une autre voiture : plusieurs voitures dans le meme fichier
print('base',base)
C=None;CAPOT=J.get('capot','boot_mesh')   # null : pas d'os de capot, ecusson avant sur la caisse
for g,v in(('groups','hi'),('groups_mid','mid')):   # vitre phare : 2e couche dans verre pare-brise, 2 mm devant (verre de feu seul = invisible en jeu, 24/12)
    G=work/g;a=dict(np.load(work/('g_verre' if v=='hi' else 'g_verre_mid')/'glass.npz'));d=dict(np.load(G/'lens_f.npz'));f=d['idx'].astype(int);n=d['nrm']/np.linalg.norm(d['nrm'],axis=1,keepdims=True);b=[str(t) for t in a['tags']].index('glass@b.bodyshell');o=len(a['pos'])
    P,N,U=d['pos']+.002*n,n,d['uv'];place=J['verre'][v]-len(a['idx']);pas=.004;lp,ln,lu,lf=P,N,U,f
    while len(lf)>place:
        c=np.c_[np.round(P/pas),N@[0,.7,.7]>0].astype(int);_,r=np.unique(c,axis=0,return_inverse=True);r=r.ravel();q=np.bincount(r)[:,None];moy=lambda x:np.stack([np.bincount(r,x[:,i]) for i in range(x.shape[1])],1)/q
        t=r[f];t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])];_,u=np.unique(np.sort(t,1),axis=0,return_index=True);t=t[np.sort(u)]
        if len(t)<=place:lp,ln,lu=moy(P),moy(N),moy(U);ln/=np.linalg.norm(ln,axis=1,keepdims=True)+1e-9;lf=t;print('vitre phare simplifiee, pas %.4f'%pas)
        pas*=1.1;assert pas<.12
    a['pos']=np.r_[a['pos'],lp.astype('f4')];a['nrm']=np.r_[a['nrm'],ln.astype('f4')];a['uv']=np.r_[a['uv'],lu.astype('f4')];a['tag']=np.r_[a['tag'],np.full(len(lp),b,a['tag'].dtype)];a['idx']=np.r_[a['idx'],(lf+o).astype(a['idx'].dtype)];np.savez(G/'glass.npz',**a);print('vitre phares',v,len(lf),'tri, verre',len(a['idx']),len(a['pos']))
    if (G/'toit.npz.pris').exists():   # laque de toit (vernis_toit.py) : couche de verre a +1,5 mm sur panneaux noirs mats
        t=np.load(G/'toit.npz.pris');a=dict(np.load(G/'glass.npz'));o=len(a['pos'])
        for x in('pos','nrm','uv'):a[x]=np.concatenate([a[x],t[x].astype(a[x].dtype)])
        a['tag']=np.r_[a['tag'],np.full(len(t['pos']),b,a['tag'].dtype)];a['idx']=np.concatenate([a['idx'],(t['idx']+o).astype(a['idx'].dtype)]);np.savez(G/'glass.npz',**a);print('laque de toit',v,len(t['idx']),'tri, verre total',len(a['idx']))
    if v=='hi':z=dict(np.load(G/'badge.npz')) if (G/'badge.npz').exists() else None;k=0 if z is None else ([str(t) for t in z['tags']]+['badge@b.steeringwheel']).index('badge@b.steeringwheel');q=[] if z is None else z['pos'][np.unique(z['idx'][z['tag'][z['idx'][:,0]]==k])];C=np.load(G/'centre_volant.npy') if not len(q) else (q.min(0)+q.max(0))/2
def paquets(I,Q):
    """ordre des triangles par paquets de voisins (128 sommets, 128 triangles), comme le jeu : listes plus courtes"""
    vt={};[vt.setdefault(v,[]).append(t) for t,f in enumerate(I.tolist()) for v in f];F=I.tolist();libre=np.ones(len(I),bool);o=[];reste=len(I);V=set();n=0;bord=set();c=Q[0]
    while reste:
        best=None
        for t in bord:
            k=sum(v not in V for v in F[t]);x=(k,sum(sum(libre[u] for u in vt[v]) for v in F[t]),t)
            if best is None or x<best:best=x
        if best is None:
            t=int(np.where(libre,((Q-c)**2).sum(1),9e9).argmin())
        else:t=best[2]
        if n==128 or len(V|set(F[t]))>128:V=set();n=0;bord=set();c=Q[t]
        o.append(t);libre[t]=False;reste-=1;n+=1;V|=set(F[t]);bord.discard(t)
        for v in F[t]:bord|={u for u in vt[v] if libre[u]}
    return np.array(o)
def liste(I):
    V=set();n=t=0
    for f in I.tolist():
        if t==128 or len(V|set(f))>128:n+=len(V);V=set();t=0
        V|=set(f);t+=1
    return n+len(V)
REP='--reprise' in sys.argv   # reprend apres le transplant (from/ garde)
for g in() if REP else('groups','groups_mid'):
    for p in sorted((work/g).glob('*.npz')):
        with np.load(p) as z_:d=dict(z_)
        f=d['idx'].astype(int)
        if not len(f):p.unlink();print('groupe vide',g,p.stem);continue   # tous les logos en relief
        f=f[np.argsort(d['tag'][f[:,0]],kind='stable')];tg=d['tag'][f[:,0]];Q=d['pos'].astype(float)[f].mean(1);n0=liste(f);o=np.concatenate([np.nonzero(tg==k)[0][paquets(f[tg==k],Q[tg==k])] for k in np.unique(tg)])
        if p.stem=='badge':   # emplacement sans os par sommet : 1 os par paquet, donc 1 paquet plein (128) avant chaque changement d'os
            TG=[str(t).split('@b.')[1] for t in d['tags']];z=np.array([{'steeringwheel':0,'boot_mesh':1}.get(TG[k],2) for k in d['tag']]);f=d['idx'].astype(int);zf=z[f[:,0]]
            if g=='groups_mid':f=f[zf>0];zf=zf[zf>0]   # volant : modele proche seul (place)
            S=[]
            for k in(0,1,2):
                x=f[zf==k]
                if not len(x):continue
                x=x[paquets(x,d['pos'].astype(float)[x].mean(1))]
                if k<2:
                    e=set();n=0
                    for t in x.tolist():
                        if n==128 or len(e|set(t))>128:e=set();n=0
                        e|=set(t);n+=1
                    x=np.r_[x,np.repeat(x[-1:],128-n,0)]
                S.append(x)
            f=np.concatenate(S);o=np.arange(len(f));d['tag']=z.astype(d['tag'].dtype);d['tags']=np.array(['badge@b.steeringwheel','badge@b.'+(CAPOT or 'bodyshell'),'badge@b.bodyshell'])
        d['idx']=f[o].astype(d['idx'].dtype);np.savez(p,**d);print('paquets',g,p.stem,'liste',n0,'->',liste(f[o]),'sommets',len(d['pos']),flush=True)
if not REP:shutil.rmtree(frm,ignore_errors=True)
for f,g,r in() if REP else((frag,'groups',prof['model_transplant']),(mid,'groups_mid',prof['mid']['model_transplant'])):
    print('## transplant',g,flush=True);I.run([py,T/'transplant_groups.py',export/arc/f'{f}.fragment',f,work/g,frm/arc/f'{f}.fragment',prof['bone'],*r])
REP or I.run([py,T/'blank_parts.py',export/arc,frm/arc,prof['blank_parts']['regex'],'--except',','.join(prof['blank_parts']['except'])]);print('TRANSPLANT OK',flush=True)
if '--sec' in sys.argv:sys.exit()
out=work/'out';shutil.rmtree(out,ignore_errors=True);I.openrage('rpf9','import',I.rel(base),'--from',I.rel(frm),'--out',I.rel(out/'a'),'--exe',I.rel(I.EXE));res=out/'a'/arc
assert res.stat().st_size==prof['archive']['size'],'taille';I.finish(prof,work,res,base)
h=json.loads((work/'groups/hinges.json').read_text())['hinges'];mv=[b+'='+','.join('-' if x is None else f'{x:.4f}' for x in h[p]) for p,b in prof['hinge_bones'].items() if p in h];print('charnieres',mv)
for f,r in((frag,'raw'),(mid,'raw_mid')):
    I.raw_export(res,f,work/r);m=mv if r=='raw' else [x for x in mv if x.startswith('plate_')]
    if m:I.run([py,T/'move_hinges.py',res,I.row_start(res,f),work/r,*m]);I.raw_export(res,f,work/r)
    I.run([py,T/'move_subtree.py',res,I.row_start(res,f),work/r,'steer_parent','steeringwheel=%.4f,%.4f,%.4f'%tuple(C)]);I.raw_export(res,f,work/r)
print('ASSEMBLE OK',flush=True)
# --- finition en place
F=out/arc;shutil.copyfile(res,F);Rl=lambda p:I.rel(p)
R=[('hi',frag,int(I.row_start(F,frag))),('mid',mid,int(I.row_start(F,mid)))];print(R)
def tranche(q):
    for n,f,at in R:
        src=glob.glob(str(work/('raw' if n=='hi' else 'raw_mid'))+'/**/*.virtual',recursive=True)[0];d=work/'fen'/(n+q);d.mkdir(parents=True,exist_ok=True);v,p=os.path.getsize(src),os.path.getsize(src.replace('.virtual','.physical'))
        with open(F,'rb') as x:x.seek(at+16);a=x.read(v);b=x.read(p)
        (d/'x.virtual').write_bytes(a);(d/'x.physical').write_bytes(b)
        if q=='_brut':assert a==open(src,'rb').read(),n
def run(t,q):
    for n,f,at in R:print('===',t,n,flush=True);subprocess.run([py,str(T/t),str(F),hex(at),str(work/'fen'/(n+q)),str(D/('raw_'+f))],check=True)
tranche('_brut');run('retouches_os.py','_brut');
import vehfmt
for n,f,at in R if J.get('ecusson',1) else():   # os des paquets d'ecussons (emplacement ecusson = shader du modele, sans canal 20)
    c=vehfmt.load(str(work/'fen'/(n+'_brut')));mi,gi=J.get('ecusson',[1,5]);m=[m for m in c.models if (m.level,m.index)==(0,mi)][0];ge=m.geometries[gi];ix={b.name:b.index for b in c.bones};N=len(ge.meshlets);w=np.frombuffer(ge.index_data,'<u4',3);p=ge.positions();mots=[]
    for k in ge.meshlets:
        q=p[k.vertices];lo,hi=q.min(0),q.max(0);v=np.linalg.norm(q-C,axis=1).max()<.08;b=CAPOT and not v and abs(q[:,0]).max()<.1 and lo[1]>1.8
        nr=(np.linalg.norm(q-C,axis=1)<.08).any() or CAPOT and ((abs(q[:,0])<.1)&(q[:,1]>1.8)).any();assert v or b or not nr,'paquet ecusson melange'
        mots.append(ix['steeringwheel' if v else 'boot_mesh' if b else 'bodyshell'])
    with open(F,'r+b') as x:
        x.seek(at+16+len(c.v)+ge.index_at+4*(3+4*N+int(w[1])+(int(w[2])+1)//2));old=x.read(2*N);print(n,'mots ecusson avant',np.frombuffer(old,'<u2'),'apres',mots);assert set(np.frombuffer(old,'<u2').tolist())<={ix['bodyshell'],ix['chassis']};x.seek(-2*N,1);x.write(np.array(mots,'<u2').tobytes())
        if m.palette_form=='mask':   # os utilises par le modele
            for b in set(mots):
                o_=at+16+m.palette_ptr+4*(b>>5);x.seek(o_);k=int.from_bytes(x.read(4),'little');assert k==m.palette_words[b>>5]
                m.palette_words[b>>5]=k|1<<(b&31);x.seek(o_);x.write((k|1<<(b&31)).to_bytes(4,'little'))
tranche('_avant');run('fit_cells_bones.py','_avant');tranche('_zones');run('mots_os.py','_zones');tranche('')   # mots_os : 1 os par paquet, sinon morceaux de porte etires porte ouverte (25/12)
L=subprocess.run(['cmd','/c','bin\\openrage-wsl.cmd','rpf9','list',Rl(F),'--json','--exe','game/eboot.self.bin'],capture_output=True).stdout;(work/'liste.json').write_bytes(L)
BR=(D/'export_brut' if (D/'export_brut').exists() else D/'export')/arc
for x in sorted(p.name for p in (frm/arc).iterdir()):   # piece d'origine absente de l'extraction generale (rangee en fichier simple) : extraite seule
    if not (BR/x).is_dir() or not list((BR/x).glob('*.virtual')):
        if (BR/x).is_file():(BR/x).unlink()
        I.raw_export(D/arc,x.split('.')[0],BR/x);[q.replace(BR/x/q.name) for q in list((BR/x).glob('*/*/*'))];print('piece d origine extraite',x,[q.name for q in (BR/x).iterdir()],flush=True)
subprocess.run([py,str(T/'retouches_pieces.py'),str(F),str(work/'liste.json'),str(frm/arc),str(BR)],check=True)
x,y,z=J['conducteur']
for n,f,at in R:subprocess.run([py,str(T/'move_bones.py'),str(F),str(F),str(at),str(work/'fen'/n),f'seat_dside_f={x},{y},{z}',f'seat_pside_f={-x},{y},{z}'],check=True)
tranche('');print('=== fenetre 31',flush=True);subprocess.run([py,'tools/research/reuse_window.py',str(work/'fen/hi'),str(work/'fen/mid')])
print('taille',F.stat().st_size,'sha',hashlib.sha256(F.read_bytes()).hexdigest())
