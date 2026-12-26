import sys,glob,numpy as np;sys.path.insert(0,'../../../tools/research');import vehfmt as V
for v in sys.argv[1:]:
    for q in ('hi','mid'):
        c=V.load(f'{v}/fen/{q}');W=[]
        for b in c.bones:
            x,y,z,w=b.rotation;M=np.eye(4);M[:3,:3]=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]];M[:3,3]=b.translation;W.append(M if b.parent<0 else W[b.parent]@M)
        print(v,q,{b.name:W[i][:3,3].round(2).tolist() for i,b in enumerate(c.bones) if any(k in b.name for k in('fan','prop','rotor','turbo','pulley','brake_mover'))})
