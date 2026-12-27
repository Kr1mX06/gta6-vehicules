"""carter.py <voiture> : fond + parois noires de baie moteur, 1 seule face vers dedans (invisible dehors et dessous). reglages.json "carter" : [y0,y1, xhaut,zhaut, xbas,zbas]. Avant etape groupes, dans <g_hi|g_mid>/<groupe>.npz (depart garde .avant_carter)."""
import sys,json,os,shutil,numpy as np
v=sys.argv[1];J=json.load(open(v+'/reglages.json',encoding='utf8'));y0,y1,xh,zh,xb,zb=J['carter'];grp,tag=J.get('carter_groupe',['cache','black@b.bodyshell'])
for g,ny in((('groups',9),('groups_mid',5)) if sys.argv[2:]==['groupes'] else (('g_hi',9),('g_mid',5))):   # 'groupes' : directement apres finitions
    f=f'{v}/{g}/{grp}.npz'
    if not os.path.exists(f+'.avant_carter'):shutil.copyfile(f,f+'.avant_carter')
    d=dict(np.load(open(f+'.avant_carter','rb')));Y=np.linspace(y0,y1,ny);prof=[(-xh,zh),(-xb,zb),(-xb/3,zb),(xb/3,zb),(xb,zb),(xh,zh)];P,N,F=[],[],[]
    for k in range(5):
        (xa,za),(xc,zc)=prof[k],prof[k+1];n=np.array([-(zc-za),0,xc-xa],float);n/=np.linalg.norm(n);o=len(P)
        for y in Y:P+=[(xa,y,za),(xc,y,zc)];N+=[n,n]
        for i in range(ny-1):a=o+2*i;F+=[(a,a+1,a+3),(a,a+3,a+2)]
    for y,s in((y0,1.),(y1,-1.)):   # bouts
        o=len(P);P+=[(x,y,z) for x,z in prof];N+=[(0,s,0)]*6;F+=[(o,o+1,o+4),(o,o+4,o+5),(o+1,o+2,o+3),(o+1,o+3,o+4)]
    P,N,F=np.array(P,float),np.array(N,float),np.array(F);w=np.einsum('ij,ij->i',np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]),N[F[:,0]]);F[w<0]=F[w<0][:,::-1]
    T=[str(t) for t in d['tags']]
    if tag not in T:T.append(tag);d['tags']=np.array(T)
    o=len(d['pos']);z=np.load(open(f+'.avant_carter','rb'));d['idx']=np.r_[d['idx'],F+o].astype(z['idx'].dtype);d['pos']=np.r_[d['pos'],P].astype(z['pos'].dtype);d['nrm']=np.r_[d['nrm'],N].astype(z['nrm'].dtype);d['tag']=np.r_[d['tag'],np.full(len(P),T.index(tag),z['tag'].dtype)]
    for k in z.files:
        if k not in('pos','nrm','idx','tag','tags') and len(z[k])==len(z['pos']):d[k]=np.r_[d[k],np.zeros((len(P),)+z[k].shape[1:],z[k].dtype)]
    np.savez(f,**d);print(v,g,'carter',len(F),'triangles')
