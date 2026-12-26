import sys;sys.path[:0]=['../../../tools/research','.'];import numpy as np,ouvre as O;from PIL import Image
d=np.load('emerus/apercu_lettres_0.npz');P=d['pos'].astype(float);T=P[d['idx'].astype(int)];C=np.full((len(T),3),225.);I=[]
for e,a,f in(((.68,-2.75,.33),(.534,-2.25,.286),22),((.0,-2.85,.40),(0,-2.384,.35),25),((1.3,.025,.05),(.766,.025,-.01),34),((-1.3,.025,.05),(-.766,.025,-.01),34),((0,2.5,.6),(0,2.147,.175),14)):
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);k=((T.mean(1)-np.array(e))*n).sum(1)<0;I.append(O.raster(T[k],C[k],np.array(e),np.array(a),f,1000,300))
Image.fromarray(np.vstack(I)).save('emerus/apercu_lettres.png')
