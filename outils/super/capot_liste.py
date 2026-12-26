import sys;from capot_ctrl import *
v,o=sys.argv[1:3];P,N,Q=charge(v,'groups');c=np.array([x.endswith('@b.'+o) for x in N]);F=np.array([q[0] for q in Q]);P,N,F=P[c],N[c],F[c]
for f in('paint','trim_a','trim_b','glass'):
    s=F==f
    if not s.any():continue
    p=P[s];L,_=iles(p);R=[]
    for k in np.unique(L):q=p[L==k];n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);a=np.linalg.norm(n,axis=1);R.append((a.sum()/2,len(q),(n.sum(0)/a.sum()).round(1).tolist(),q.min((0,1)).round(2).tolist(),q.max((0,1)).round(2).tolist(),N[s][L==k][0]))
    R.sort(key=lambda r:-r[0]);print(v,f,len(R),'iles');[print('  %.3f m2 %d tri'%r[:2],*r[2:]) for r in R[:16] if r[0]>.004]
