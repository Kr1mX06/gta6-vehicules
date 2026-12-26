# blender -b --factory-startup -P visible_interieur.py -- <car.glb> <sortie.npz> : faces vues depuis l'habitacle (tetes) et du dehors a travers les vitres
import bpy,sys,time,numpy as np,random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
src,out=sys.argv[sys.argv.index('--')+1:][:2];t0=time.time()
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete();bpy.ops.import_scene.gltf(filepath=src);dg=bpy.context.evaluated_depsgraph_get()
import os,json;RET=set(json.load(open(os.environ['VIMOD_CARTE'],encoding='utf8'))['import'].get('drop_objects',[])) if os.path.exists(os.environ.get('VIMOD_CARTE','')) else set()   # pieces en double de la carte
V=[];F=[];M=[];n=0
for o in bpy.data.objects:
    if o.type!='MESH' or 'Icosphere' in o.name or o.name in RET:continue
    me=o.data;me.calc_loop_triangles();co=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',co);W=np.array(o.matrix_world);p=(co.reshape(-1,3)@W[:3,:3].T+W[:3,3])*100;p[:,:2]*=-1
    f=np.empty(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get('vertices',f);mi=np.empty(len(me.loop_triangles),int);me.loop_triangles.foreach_get('material_index',mi)
    V.append(p);F.append(f.reshape(-1,3)+n);M+=[(o.name+'|'+(me.materials[i].name if me.materials else '')) for i in mi];n+=len(p)
V=np.concatenate(V);F=np.concatenate(F);M=np.array(M);print('boite',V.min(0).round(2),V.max(0).round(2),len(F))
gl=np.array(['glass' in m.lower() or 'window' in m.lower() for m in M]);op=np.where(~gl)[0]
B=BVHTree.FromPolygons(V.tolist(),F[op].tolist(),epsilon=0)
c=V[F].mean(1);nr=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);nr/=np.linalg.norm(nr,axis=1,keepdims=True)+1e-12
# 3 jeux d'yeux : 0 tetes dans l'habitacle, 1 dehors (toute hauteur), 2 dehors porte ouverte (portes retirees des obstacles)
part,nb=(int(x) for x in sys.argv[sys.argv.index('--')+3:][:2])
roue=np.array(['roue' in m.lower() or '3dwheel' in m.lower() or 'calliper' in m.lower() for m in M]);porte=np.array([m.startswith(('porte','retro')) for m in M])
if not porte.any():porte=(abs(c[:,0])>.6)&(c[:,1]>-.45)&(c[:,1]<1.02)&(c[:,2]>.19)
op=np.where(~gl&~roue)[0];B=BVHTree.FromPolygons(V.tolist(),F[op].tolist(),epsilon=0);op2=np.where(~gl&~roue&~porte)[0];B2=BVHTree.FromPolygons(V.tolist(),F[op2].tolist(),epsilon=0)
DED=[(sx*.37+dx,-.2+dy,z) for sx in(-1,1) for dx in(-.12,0,.12) for dy in(-.15,.05,.2) for z in(.86,.97)]
DEH=[(4*np.cos(a)*np.cos(e),4*np.sin(a)*np.cos(e),max(.15,.5+4*np.sin(e))) for a in np.arange(0,6.28,.3927) for e in(-.1,.15,.45,.9)]+[(0,0,5.)]
OUV=[(sx*x,y,z) for sx in(-1,1) for x in(1.3,2.) for y in(-.6,.1,.8) for z in(.8,1.5)]
vu=np.zeros((3,len(F)),np.int8);hab=(abs(c[:,0])<1.)&(c[:,1]>-1.3)&(c[:,1]<1.3)
for k in np.where(~roue)[0][part::nb]:
    a,b,d=V[F[k]];R=random.Random(int(k))
    for g,(E,T,mx) in enumerate(((DED,B,10),(DEH,B,30),(OUV,B2,8))):
        if g!=1 and not hab[k]:continue
        for e in R.sample(E,mx):
            w=sorted((R.random(),R.random()));q=a*w[0]+b*(w[1]-w[0])+d*(1-w[1]);v=np.array(e)-q;L=np.linalg.norm(v);v/=L;x=1 if v@nr[k]>0 else -1
            if T.ray_cast(Vector(q+v*.0008+nr[k]*x*.0004),Vector(v),L-.02)[0] is None:
                vu[g,k]+=1
                if vu[g,k]>=2:break
np.savez(out.replace('.npz','_geo.npz'),V=V,F=F) if part==0 else 0
np.savez(out.replace('.npz',f'_{part}.npz'),vu=vu,c=c,M=M,roue=roue)
print('FAIT',part,round(time.time()-t0));sys.exit()
from collections import Counter
A=Counter(m.split('|')[1] for m in M[dans]);D=Counter(m.split('|')[1] for m in M[dans&(vu[0]>0)]);X=Counter(m.split('|')[1] for m in M[dans&(vu.sum(0)>0)])
for m,k in A.most_common(16):print(f'{m[:38]:40}{k:7} vus dedans {D[m]:6}  vus en tout {X[m]:6}')
print('TOTAL',dans.sum(),(dans&(vu[0]>0)).sum(),(dans&(vu.sum(0)>0)).sum(),'s',round(time.time()-t0))
