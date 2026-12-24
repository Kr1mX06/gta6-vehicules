import numpy as np
def charge(G):
    d=dict(np.load(G+'badge.npz',allow_pickle=True));return d
def tris(G,noms):
    o=[]
    for n in noms:
        h=np.load(G+n+'.npz',allow_pickle=True);o.append(h['pos'].astype(float)[h['idx'].reshape(-1,3)])
    return np.concatenate(o)
def repere(p):
    c=p.mean(0);n=np.linalg.svd(p-c)[2][2];n=n if n[2]*1>0 and abs(n[2])>.5 else n*np.sign(n[1])*np.sign(c[1]);e1=np.array([1.,0,0]);e1-=n*(e1@n);e1/=np.linalg.norm(e1);return c,n,e1,np.cross(n,e1)
def hauteur(T,c,n,e1,e2,x,y):
    a=np.stack([(T-c)@e1,(T-c)@e2,(T-c)@n],-1);A,B,C=a[:,0],a[:,1],a[:,2];D=(B[:,0]-A[:,0])*(C[:,1]-A[:,1])-(C[:,0]-A[:,0])*(B[:,1]-A[:,1]);D=np.where(abs(D)<1e-14,1e-14,D)
    w1=((x-A[:,0])*(C[:,1]-A[:,1])-(C[:,0]-A[:,0])*(y-A[:,1]))/D;w2=((B[:,0]-A[:,0])*(y-A[:,1])-(x-A[:,0])*(B[:,1]-A[:,1]))/D;s=(w1>=-1e-9)&(w2>=-1e-9)&(w1+w2<=1+1e-9)
    h=A[s,2]*(1-w1[s]-w2[s])+B[s,2]*w1[s]+C[s,2]*w2[s];h=h[abs(h)<.03];return h.max() if len(h) else np.nan
