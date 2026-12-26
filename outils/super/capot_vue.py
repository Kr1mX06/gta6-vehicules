import sys,numpy as np;from capot_ctrl import *;import ouvert9 as W;from PIL import Image
v,g,o,out=sys.argv[1:5];P,N,Q=charge(v,g);c=np.array([x.endswith('@b.'+o) for x in N]);P,N=P[c],N[c];C=np.zeros((len(P),3));noir=np.array([not x.startswith(('paint','glass')) for x in N]);C[~noir]=(225,185,30);C[np.array([x.startswith('glass') for x in N])]=(70,160,230)
L,_=iles(P[noir]);u,n=np.unique(L,return_counts=True);k=np.full(len(L),2)
for j,x in enumerate(u[np.argsort(-n)][:2]):k[L==x]=j
C[noir]=np.array([(60,190,90),(180,90,220),(240,60,40)],float)[k];m=(P.min((0,1))+P.max((0,1)))/2
def f(e,fov=34,a=m):return W.vue(P,C,m+np.array(e),a,fov,900,560)
Image.fromarray(np.vstack([np.hstack([f((0,-1.2,2.4)),f((.9,-2.,-1.4))]),np.hstack([f((0,-.6,-2.6)),f((2.2,-1.2,.5))])])).save(out)
