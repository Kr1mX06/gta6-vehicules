import sys;sys.path[:0]=['../../../tools/research','.'];import numpy as np,ouvre as O;from PIL import Image
L=[]
for v in sys.argv[1:]:
    z=np.load(v+'/bas/out.npz');T=z['P'][z['F']];K=np.array([(215.,170,40),(60,60,64),(70,110,160)])[z['K']];L.append(np.hstack([O.raster(T,K,np.array(p,float),(0,0,.2),44,640,380) for p in((-4,4.2,1.6),(-3.8,-4.6,1.8),(-6,0,.6))]))
Image.fromarray(np.vstack(L)).save(__import__('os').path.expanduser('~/vimod_essais/bas.png'))
