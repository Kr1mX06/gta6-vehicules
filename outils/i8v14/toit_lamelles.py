"""toit_lamelles.py : BMW, groupes i8v11 : (1) vernis manquant sur toit (faces cachees par antenne + antenne), (2) lamelles verticales 3D dans calandre (modele source = plaque lisse). Rejouable : part de *_avant_toit."""
import os,shutil,numpy as np
for g in('groups','groups_mid'):
    W=f'game/custom/i8v11/{g}/'
    for n in('trim_b','glass'):
        if not os.path.exists(W+n+'.npz.avant_toit'):shutil.copy2(W+n+'.npz',W+n+'.npz.avant_toit')
    b=dict(np.load(open(W+'trim_b.npz.avant_toit','rb')));v=dict(np.load(open(W+'glass.npz.avant_toit','rb')));I=b['idx'].astype(int);T=[str(t) for t in b['tags']];tg=b['tag'][I[:,0]];P=b['pos'][I].astype(float);q=P.mean(1);noir=np.array([t.startswith('black@') for t in T])[tg]
    n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
    ant=(abs(q[:,0])<.06)&(q[:,1]>-.93)&(q[:,1]<-.71)&(q[:,2]>.92);k=np.flatnonzero(noir&(abs(q[:,0])<.3)&(q[:,1]>-1.04)&(q[:,1]<-.4)&(q[:,2]>.85)&((n[:,2]>.9)|ant)&(n[:,2]>-.1))
    vc=v['pos'][v['idx'].astype(int)].astype(float).mean(1);N=b['nrm'][I].astype(float).mean(1);N/=np.linalg.norm(N,axis=1)[:,None]+1e-9;k=np.array([i for i in k if ((vc-q[i]-N[i]*.0015)**2).sum(1).min()>.0008**2],int)
    if g=='groups_mid':k=k[~ant[k]]
    u,r=np.unique(I[k],return_inverse=True);o=len(v['pos']);c=[str(x) for x in v['tags']].index('glass@b.bodyshell');nn=b['nrm'][u]/np.linalg.norm(b['nrm'][u],axis=1,keepdims=True)
    v['pos']=np.r_[v['pos'],(b['pos'][u]+nn*.0015).astype('f4')];v['nrm']=np.r_[v['nrm'],b['nrm'][u]];v['uv']=np.r_[v['uv'],np.zeros((len(u),2),v['uv'].dtype)];v['tag']=np.r_[v['tag'],np.full(len(u),c,v['tag'].dtype)];np_=(b['pos'][u]+nn*.0015);old=v['pos'][:o].astype(float);D=np.array([((old-x)**2).sum(1).argmin() for x in np_]);E=np.sqrt(((old[D]-np_)**2).sum(1));m=np.where((E<.0006)&(v['tag'][D]==c),D,np.arange(len(u))+o);garde=np.r_[np.arange(o),np.flatnonzero(m>=o)*0+m[m>=o]];rn=np.zeros(o+len(u),int);rn[garde]=np.arange(len(garde));r=rn[m][r]
    for x_ in('pos','nrm','uv','tag'):v[x_]=v[x_][garde]
    print('soudes',int((E<.0006).sum()),'/',len(u));o=0;v['idx']=np.r_[v['idx'],(r.reshape(-1,3)+o).astype(v['idx'].dtype)];np.savez(W+'glass.npz',**v);print(g,'vernis ajoute',len(k),'tri, verre',len(v['idx']))
    # lamelles : rayon depuis l'avant, 1re surface touchee dans l'ouverture = plaque noire
    p=dict(np.load(W+'paint.npz'));A=np.concatenate([P,p['pos'][p['idx'].astype(int)].astype(float)]);est=np.r_[noir,np.zeros(len(p['idx']),bool)];z=(A[...,1].max(1)>1.7)&(abs(A[...,0]).min(1)<.62)&(A[...,2].min(1)<.55);A=A[z];est=est[z]
    def y(x,h):
        a,e,c=A[:,0],A[:,1],A[:,2];d=(e[:,2]-c[:,2])*(a[:,0]-c[:,0])+(c[:,0]-e[:,0])*(a[:,2]-c[:,2]);d=np.where(abs(d)<1e-12,1e-12,d);l=((e[:,2]-c[:,2])*(x-c[:,0])+(c[:,0]-e[:,0])*(h-c[:,2]))/d;m=((c[:,2]-a[:,2])*(x-c[:,0])+(a[:,0]-c[:,0])*(h-c[:,2]))/d;s=(l>=0)&(m>=0)&(l+m<=1);Y=np.where(s,l*a[:,1]+m*e[:,1]+(1-l-m)*c[:,1],-9);i=Y.argmax();return Y[i],est[i] and Y[i]>0
    V=[];F=[];H=np.arange(.08,.46,.008);L=0
    if g=='groups':
        for sg in(1,-1):
            for x in np.arange(.078,.45,.022):
                S=[(h,)+y(sg*x,h) for h in(.215,.238,.262)]
                if not all(t[2] for t in S) or max(abs(S[i][1]-S[i+1][1]) for i in range(2))>.03:continue
                e_=np.polyfit([t[0] for t in S],[t[1] for t in S],1);S=[(h,np.polyval(e_,h),1) for h in(.190,.264)]
                w=.0035;L+=1;o=len(V)
                for h,yy,_ in S:
                    for dx,dy in((-w,-.002),(-w,.014),(w,.014),(w,-.002)):V.append((sg*x+dx,yy+dy,h))
                for t in range(1):
                    for s in range(3):a0,a1,b0,b1=o+4*t+s,o+4*t+s+1,o+4*t+4+s,o+4*t+5+s;F+=[(a0,b0,a1),(a1,b0,b1)]
        V=np.array(V);F=np.array(F);nf=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);ce=V.reshape(-1,8,3).mean(1);fl=((V[F].mean(1)-np.repeat(ce,6,0))*nf)[:,[0,1]].sum(1)<0;F[fl]=F[fl][:,::-1];nf[fl]*=-1;nv=np.zeros_like(V);[np.add.at(nv,F[:,i],nf/np.linalg.norm(nf,axis=1)[:,None]) for i in range(3)];nv/=np.linalg.norm(nv,axis=1)[:,None]
        k=T.index('black@b.bodyshell');o=len(b['pos']);b['pos']=np.r_[b['pos'],V.astype('f4')];b['nrm']=np.r_[b['nrm'],nv.astype('f4')];b['uv']=np.r_[b['uv'],np.zeros((len(V),2),b['uv'].dtype)];b['tag']=np.r_[b['tag'],np.full(len(V),k,b['tag'].dtype)];b['idx']=np.r_[b['idx'],(F+o).astype(b['idx'].dtype)];print('lamelles',L,'tri',len(F),'z',V[:,2].min().round(3),V[:,2].max().round(3),'y',V[:,1].min().round(3),V[:,1].max().round(3),'x max',abs(V[:,0]).max().round(3))
    np.savez(W+'trim_b.npz',**b);print('trim_b',len(b['idx']),len(b['pos']))
# --- compense la taille : soude doublons + ecrase aretes minuscules (meme etiquette, normales proches)
def leger(f,seuil):
    d=dict(np.load(f));I=d['idx'].astype(int);p=d['pos'].astype(float);n=d['nrm']/np.linalg.norm(d['nrm'],axis=1,keepdims=True);t=d['tag'];n0=len(p),len(I)
    k=np.c_[np.round(p/.0002),np.round(n/.15),t,np.round(d['uv']*500)];_,a,r=np.unique(k,axis=0,return_index=True,return_inverse=True);I=a[r.ravel()][I]
    par=np.arange(len(p))
    def rac(x):
        while par[x]!=x:x=par[x]
        return x
    e=np.unique(np.sort(np.r_[I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]],1),axis=0);l=np.linalg.norm(p[e[:,0]]-p[e[:,1]],axis=1);o=np.argsort(l);pris=np.zeros(len(p),bool)
    for i in o[l[o]<seuil]:
        x,y=e[i]
        if t[x]==t[y] and n[x]@n[y]>.5 and not pris[x] and not pris[y]:par[y]=x;pris[x]=pris[y]=True
    I=np.array([rac(x) for x in range(len(p))])[I];I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])];u,r=np.unique(I,return_inverse=True)
    for x in('pos','nrm','uv','tag'):d[x]=d[x][u]
    d['idx']=r.reshape(-1,3).astype(d['idx'].dtype);np.savez(f,**d);print(f[-24:],n0,'->',(len(u),len(I)))
W='game/custom/i8v11/';leger(W+'groups/trim_b.npz',.0022);leger(W+'groups/glass.npz',.003);leger(W+'groups_mid/trim_b.npz',.004);leger(W+'groups_mid/glass.npz',.006)
# --- verre proche : allege jusqu'a rentrer (seuil argument), triangles ranges par etiquette puis voisinage
import sys
f=W+'groups/glass.npz';leger(f,float(sys.argv[1]) if len(sys.argv)>1 else .01);d=dict(np.load(f));I=d['idx'].astype(int);q=((d['pos'][I].mean(1)-d['pos'].min(0))/.12).astype(int);d['idx']=d['idx'][np.lexsort((q[:,2],q[:,0],q[:,1],d['tag'][I[:,0]]))];np.savez(f,**d)
