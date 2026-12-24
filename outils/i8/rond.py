# logos BMW avant/arriere : vrai rond bombe, socle avant enleve. Lit i8v10, ecrit i8v11.
import numpy as np,sys
sys.path.insert(0,'game/custom/i8v11/outils')
from mesure_badge import repere,hauteur
N=32
for g in('groups','groups_mid'):
    S,O='game/custom/i8v10/'+g+'/','game/custom/i8v11/'+g+'/'
    d=dict(np.load(S+'badge.npz',allow_pickle=True));p=d['pos'].astype(float);I=d['idx'].reshape(-1,3);b=dict(np.load(S+'trim_b.npz',allow_pickle=True));bp=b['pos'].astype(float);bi=b['idx'].reshape(-1,3)
    drop=np.zeros(len(p),bool);add={k:[] for k in('pos','nrm','uv','idx','tag')};base=len(p)
    for nom,m,anneaux,jupe in(('avant',(abs(p[:,0])<.05)&(p[:,1]>2.1)&(p[:,2]>.3),((.0,.0036),(.046,.0006)),.0055),('arriere',(abs(p[:,0])<.05)&(p[:,1]<-1.5),((.0,.0042),(.044,.0014)),0)):
        q=p[m];assert len(q)==25,len(q);c,n,e1,e2=repere(q);l=np.c_[(q-c)@e1,(q-c)@e2];L=(l.min(0)+l.max(0))/2;c=c+L[0]*e1+L[1]*e2;l=l-L;R=np.hypot(*l.T).max()
        A=np.linalg.lstsq(np.c_[l,np.ones(len(l))],d['uv'][m].astype(float),rcond=None)[0];print(g,nom,'ecart uv',abs(np.c_[l,np.ones(len(l))]@A-d['uv'][m]).max().round(4))
        f=I[m[I].all(1)][0];sens=np.sign(np.cross(p[f[1]]-p[f[0]],p[f[2]]-p[f[0]])@d['nrm'][f].mean(0)) or 1
        V=[(0,0,anneaux[0][1])];an=np.arange(N)*2*np.pi/N
        for r,h in anneaux[1:]:V+=[(r*np.cos(a),r*np.sin(a),h) for a in an]
        t=[(0,1+i,1+(i+1)%N) for i in range(N)]
        V=np.array(V);rmax=anneaux[-1][0];nr=np.c_[V[:,0]*2.5,V[:,1]*2.5,np.ones(len(V))]
        U=np.c_[V[:,:2]*R/rmax*.985,np.ones(len(V))]@A
        P=c+V[:,:1]*e1+V[:,1:2]*e2+V[:,2:]*n;nr=nr/np.linalg.norm(nr,axis=1,keepdims=True);W=nr[:,:1]*e1+nr[:,1:2]*e2+nr[:,2:]*n;t=np.array(t)
        s=np.sign((np.cross(P[t[:,1]]-P[t[:,0]],P[t[:,2]]-P[t[:,0]])*W[t].mean(1)).sum(1));t[s!=sens]=t[s!=sens][:,[0,2,1]]
        drop|=m;add['pos'].append(P);add['nrm'].append(W);add['uv'].append(U);add['idx'].append(t+base);add['tag'].append(np.full(len(P),d['tag'][m][0]));base+=len(P)
        if nom=='avant':   # socle : ilot trim_b entierement sous le rond
            x=bp-c;near=(np.hypot(x@e1,x@e2)<.0435)&(abs(x@n)<.0135);k=near[bi].all(1);print('  socle retire',k.sum(),'tri');bi=bi[~k]
        if jupe:   # tranche noire du logo, dans trim_b
            bord=P[1:1+N];w=np.c_[np.cos(an),np.sin(an)];ex=w[:,:1]*e1+w[:,1:]*e2;k=len(bp);i=np.arange(N);j2=(i+1)%N;tj=np.r_[np.c_[k+i,k+N+i,k+N+j2],np.c_[k+i,k+N+j2,k+j2]]
            PJ=np.r_[bp,bord,bord-n*jupe];sj=np.sign((np.cross(PJ[tj[:,1]]-PJ[tj[:,0]],PJ[tj[:,2]]-PJ[tj[:,0]])*np.r_[ex,ex][:]).sum(1));tj[sj<0]=tj[sj<0][:,[0,2,1]]
            jp=dict(pos=np.r_[bord,bord-n*jupe],nrm=np.r_[ex,ex],uv=np.repeat(b['uv'][near][:1],2*N,0),tag=np.full(2*N,list(b['tags']).index('black@b.bonnet_mesh')));tr_j=tj
        T=np.concatenate([(bp[bi] if n2=='trim_b' else (lambda h:h['pos'].astype(float)[h['idx'].reshape(-1,3)])(np.load(S+n2+'.npz',allow_pickle=True))) for n2 in('paint','trim_a','trim_b')]);T=T[np.linalg.norm(T-c,axis=2).min(1)<.12]
        rr=[a[0] for a in anneaux];hh=[a[1] for a in anneaux];z=[(np.interp(r,rr,hh)-hauteur(T,c,n,e1,e2,r*np.cos(a),r*np.sin(a)))*1000 for r in np.arange(0,rmax+.0001,.002) for a in an+.05];print('  marge mm au dessus carrosserie min',round(np.nanmin(z),2))
    I2=I[~drop[I].any(1)]
    nn=d['nrm']/np.maximum(np.linalg.norm(d['nrm'],axis=1,keepdims=True),1e-9);cle={};mp0=np.arange(len(p))   # soude doublons exacts
    for q,kk in enumerate(zip(map(tuple,p.round(5)),map(tuple,np.round(nn/1e-4).astype(int)),map(tuple,d['uv'].round(5).tolist()),d['tag'].tolist())):mp0[q]=cle.setdefault(kk,q)
    I2=mp0[I2]
    def ecrit(o,z):
        P=np.concatenate(o['pos']);T=np.concatenate(o['idx']);u=np.unique(T);mp=np.full(len(P),-1);mp[u]=np.arange(len(u));r=dict(z)
        for k in('pos','nrm','uv','tag'):r[k]=np.concatenate(o[k])[u].astype(z[k].dtype)
        for k in z:
            if k not in('pos','nrm','uv','tag','idx','tags'):print('AUTRE CLE',k,z[k].shape)
        r['idx']=mp[T].astype(z['idx'].dtype).reshape((-1,)+z['idx'].shape[1:]);return r
    r=ecrit({k:[d[k] if k!='idx' else I2]+add[k] for k in add},d);np.savez(O+'badge.npz',**r)
    r2=ecrit({k:([b[k]] if k!='idx' else [bi])+[tr_j if k=='idx' else jp[k]] for k in add},b);np.savez(O+'trim_b.npz',**r2);print(g,'badge tri',len(I),'->',len(r['idx'].reshape(-1,3)),'som',len(r['pos']),'trim_b',len(b['idx'].reshape(-1,3)),'->',len(r2['idx'].reshape(-1,3)))
