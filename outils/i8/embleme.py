# badge "i8" arriere refait : cadre chrome biseaute aux coins lisses + bleu dans le i. (glyphe/coins repris de porsche/outils/lettres.py)
import numpy as np
s=open('game/custom/porsche/outils/lettres.py',encoding='utf8').read();s=s[s.index('def coins('):s.index('H=14.6')];exec(s)
F=np.load('tools/import/models/bmw_i8_embleme.npz')['tris'];q=F.reshape(-1,3);lo,hi=q.min(0),q.max(0)
FORMES=[([(648,398),(880,392),(902,398),(915,412),(990,605),(764,603),(742,596),(728,580)],[(648,398),(908,391),(990,605),(738,604)],[0,32,0,36],
  [[(747,437),(868,437),(886,476),(770,476)],[(778,512),(900,512),(918,550),(795,550)]],0),
 ([(588,638),(815,625),(845,632),(862,652),(990,990),(785,990),(752,980),(733,958)],[(588,638),(850,623),(990,990),(745,990)],[0,40,0,44],
  [[(742,648),(828,648),(915,862),(840,862)],[(842,884),(922,884),(947,943),(868,943)]],1)]
for v in('groups','groups_mid'):
    W=f'game/custom/i8v11/{v}/';d=dict(np.load(W+'trim_b_avant_i8.npz',allow_pickle=True));b=dict(np.load(W+'badge_avant_i8.npz',allow_pickle=True))
    p=d['pos'].astype(float);t=d['idx'].reshape(-1,3);ch=[str(x) for x in d['tags']].index('chrome@b.bodyshell');c=p[t].mean(1);k=(d['tag'][t[:,0]]==ch)&(c[:,1]<-2)&(c[:,0]>.28)&(c[:,0]<.36)&(c[:,2]>.455)&(c[:,2]<.505);u=p[t[k]].reshape(-1,3);ul,uh=u.min(0),u.max(0);e=(uh-ul)/(hi-lo);G=(F-lo)*e+ul
    P=[];N=[];T=[];n0=0;BP=[];BN=[];BT=[]
    for i,(anc,ext,r,trous,bleu) in enumerate(FORMES):
        f=G[50*i:50*i+50];a=f[:18];nr=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]).sum(0);nr/=np.linalg.norm(nr);assert nr[1]<0
        top=np.array([max(f[18+2*j],key=lambda x:x@nr) for j in range(8)]);A=np.c_[np.array(anc)/1000,np.ones(8)];X=np.linalg.lstsq(A,top,rcond=None)[0];er=abs(A@X-top).max()*1000;assert er<.2,er
        o=X[2]+.5*X[0]+.5*X[1];e1=X[0]-nr*(X[0]@nr);e1/=np.linalg.norm(e1);e2=np.cross(nr,e1);pl=lambda L:np.array([[((np.r_[np.array(z)/1000,1]@X)-o)@e1*1000,((np.r_[np.array(z)/1000,1]@X)-o)@e2*1000] for z in L]);mm=np.linalg.norm(X[0])
        C=pl(ext);C=C if aire(C)>0 else C[::-1];rr=[x*mm for x in (r if aire(pl(ext))>0 else r[::-1])];cs=[coins([tuple(z) for z in C],rr)]
        for h in trous:
            H=pl(h);H=H if aire(H)<0 else H[::-1];cs.append(coins([tuple(z) for z in H],[.35]*4))
        g,n,tr=glyphe(cs,0,.45,-6);M=lambda g:o+g[:,:1]/1000*e1+g[:,1:2]/1000*e2+g[:,2:]/1000*nr;R=lambda n:n[:,:1]*e1+n[:,1:2]*e2+n[:,2:]*nr
        P.append(M(g));N.append(R(n));T.append(tr+n0);n0+=len(g);print(v,'ecart calage mm',er.round(3),'tri',len(tr))
        if bleu:
            for h in trous:
                H=pl(h);H=H if aire(H)>0 else H[::-1];m=len(BP)*4;m0=H.mean(0);H=m0+(H-m0)*1.12;BP.append(M(np.c_[H,np.full(4,-1.3)]));BN.append(np.tile(nr,(4,1)));BT+=[(m,m+1,m+2),(m,m+2,m+3)]
    P,N,T=map(np.concatenate,(P,N,T));fn=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);assert ((fn*N[T].sum(1)).sum(1)>0).mean()>.99
    ga=t[~k];us=np.unique(ga);mp=np.zeros(len(p),int);mp[us]=np.arange(len(us));z=len(us)
    o2=dict(d);o2.update(pos=np.r_[p[us],P].astype('f4'),nrm=np.r_[d['nrm'][us],N].astype('f4'),uv=np.r_[d['uv'][us],np.zeros((len(P),2))].astype('f4'),tag=np.r_[d['tag'][us],np.full(len(P),ch)].astype(d['tag'].dtype),idx=np.r_[mp[ga],T+z].astype(d['idx'].dtype));np.savez(W+'trim_b.npz',**o2)
    print(v,'trim_b tri',len(t),'->',len(o2['idx']),'som',len(p),'->',len(o2['pos']))   # bleu retire a la demande de Krimo 24/12
