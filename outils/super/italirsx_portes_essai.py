import pickle,numpy as np
from collections import deque,defaultdict
S=__import__('os').path.expanduser('~/vimod_essais/sup/')
O=pickle.load(open(S+'sf90.pkl','rb'));k=[x for x in O if x.startswith('Paint')][0];P,No,I,U=O[k]
_,q=np.unique(P.round(4),axis=0,return_inverse=True);q=q.ravel()
L=np.array([(-.482,.923),(-.53,.84),(-.559,.77),(-.588,.712),(-.585,.65),(-.559,.571),(-.482,.406),(-.361,.232),(0,.215),(.35,.205),(.718,.19),(.729,.406),(.765,.571),(.765,.676),(.729,.747),(.694,.779),(0,.80),(-.2,.83)])
def dedans(y,z):
    r=np.zeros(len(y),bool);n=len(L)
    for i in range(n):
        a,b=L[i],L[(i+1)%n];c=((a[1]>z)!=(b[1]>z))&(y<(b[0]-a[0])*(z-a[1])/(b[1]-a[1]+1e-15)+a[0]);r^=c
    return r
def dist(y,z):
    m=np.full(len(y),9.);p=np.c_[y,z]
    for i in range(len(L)):
        a,b=L[i],L[(i+1)%len(L)];t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1);m=np.minimum(m,np.linalg.norm(p-a-t[:,None]*(b-a),axis=1))
    return m
for s in(1,-1):
    F=P[I];c=F.mean(1);w=np.where((c[:,0]*s>.5))[0];n=np.cross(F[:,1]-F[:,0],F[:,2]-F[:,0]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12
    mv=No[I].mean(1);y,z=c[:,1],c[:,2];ins=dedans(y,z);di=dist(y,z)
    porte=ins&(di>.03)&(mv[:,0]*s>.35)&(c[:,0]*s>.8);cai=(~ins&(di>.03))
    ed=defaultdict(list)
    for f in w:
        t=q[I[f]]
        for a,b in((0,1),(1,2),(2,0)):ed[(min(t[a],t[b]),max(t[a],t[b]))].append(f)
    G=defaultdict(dict)
    for e,f in ed.items():
        for i in range(len(f)):
            for j in range(i):G[f[i]][f[j]]=1;G[f[j]][f[i]]=1
    A=[f for f in w if porte[f]];B={f for f in w if cai[f]};fl=0;print('cote',s,'graines',len(A),len(B))
    while 1:
        par={f:None for f in A};Q=deque(A);t=None
        while Q and t is None:
            f=Q.popleft()
            for g,cap in G[f].items():
                if cap>0 and g not in par:
                    par[g]=f
                    if g in B:t=g;break
                    Q.append(g)
        if t is None:break
        fl+=1
        while par[t] is not None:p=par[t];G[p][t]-=1;G[t][p]+=1;t=p
        if fl>400:print('coupe >400');break
    D=np.array(sorted(par));x=P[I[D]].reshape(-1,3);print('coupe',fl,'aretes ; porte',len(D),x.min(0).round(3),x.max(0).round(3))
    np.save(S+f'porte_{s}.npy',D)
