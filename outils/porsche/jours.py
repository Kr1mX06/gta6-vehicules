# rayons depuis yeux conducteur vers bas/cotes : trous (rien touche) ; faces arriere ignorees comme dans jeu ; image des trous
import bpy,sys,numpy as np,glob,os
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
a=sys.argv[sys.argv.index('--')+1:]
for spec in a:
    g,out=spec.split('@');P=[];T=[];N=[];o=0
    for f in glob.glob(g+'/*.npz'):
        d=np.load(f);n=os.path.basename(f)[:-4]
        if n in('glass','lens_r'):continue
        P.append(d['pos']);T.append(d['idx'].astype(int)+o);N+=[n]*len(d['idx']);o+=len(d['pos'])
    P=np.concatenate(P);T=np.concatenate(T);b=BVHTree.FromPolygons([V(p) for p in P.tolist()],T.tolist())
    W,H=360,200;res={}
    for eye in((-.37,-.18,.62),(-.37,-.05,.60)):
        im=np.zeros((H,W,3),np.uint8);tr=[]
        for j in range(H):
            pi=np.radians(5-80*j/H)
            for i in range(W):
                ya=np.radians(-80+200*i/W);d=V((np.cos(pi)*np.sin(ya),np.cos(pi)*np.cos(ya),np.sin(pi)));e=V(eye);ok=2;s=0
                for _ in range(24):
                    h,n,k,t=b.ray_cast(e,d)
                    if h is None:ok=0;break
                    if n.dot(d)<0:ok=1;break
                    e=h+d*1e-4;s+=1
                if ok==0:
                    im[j,i]=(255,40,40) if s==0 else (255,220,0)
                    if pi<np.radians(-12):tr.append((s,np.degrees(ya),np.degrees(pi),*(V(eye)+d*((-.2-eye[2])/d.z))))
                else:im[j,i]=(int(60+min(t,2)*60),)*3
        tr=np.array(tr) if tr else np.zeros((0,6));print(out,eye,'trous vers bas %.2f %%'%(100*len(tr)/(W*H*.78)),'dont vrais vides',int((tr[:,0]==0).sum()),'dos de face',int((tr[:,0]>0).sum()))
        x=bpy.data.images.new('x',W,H);r=np.ones((H,W,4),np.float32);r[:,:,:3]=im[::-1]/255;x.pixels.foreach_set(r.ravel());x.filepath_raw=f'{out}_{eye[1]}.png';x.file_format='PNG';x.save()
