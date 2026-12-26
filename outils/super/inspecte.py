"""inspecte.py (blender) -- <voiture> <glb> <carte.json> : chaque embleme du modele source (matieres Badge/Plate/TexturedA) + vues larges, gros plan source texture (haut) | notre version (bas).
Sortie <voiture>/inspecte/{logo_NN,vue_x}_{s,n}.png + liste.txt. AXLES en env. NOUS = dossier groups."""
import bpy,sys,os,json,math,glob,numpy as np,mathutils
v,glb,carte=sys.argv[sys.argv.index('--')+1:][:3];O=f'{v}/inspecte';os.makedirs(O,exist_ok=True);G=os.environ.get('NOUS',v+'/groups');CM=json.load(open(carte));AX=[float(x) for x in os.environ['AXLES'].split(',')];V=mathutils.Vector
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=glb);imp=CM.get('import',{})
M0=mathutils.Matrix.Rotation(math.radians(imp.get('turn_z_deg',0)),4,'Z')@mathutils.Matrix.Scale(imp.get('scale',1),4)
hubs=[V(h) for h in CM['wheels'].get('hubs',[])]+[M0@bpy.data.objects[n].matrix_world.translation for n in CM['wheels'].get('empties',[])]
f=[h for h in hubs if h.y>0];r=[h for h in hubs if h.y<0];fy=sum(h.y for h in f)/len(f);ry=sum(h.y for h in r)/len(r);hz=sum(h.z for h in hubs)/len(hubs);S=(AX[0]-AX[1])/(fy-ry)
FIT=mathutils.Matrix.Translation((0,(AX[0]+AX[1])/2,AX[2]))@mathutils.Matrix.Scale(S,4)@mathutils.Matrix.Translation((0,-(fy+ry)/2,-hz))@M0
sc=bpy.context.scene;src=[];E=[]
for o in list(bpy.data.objects):
    if o.type!='MESH':continue
    if 'Icosphere' in o.name:o.hide_render=True;continue
    w=FIT@o.matrix_world;src.append((o,w));me=o.data
    n=len(me.vertices);co=np.empty(n*3,'f4');me.vertices.foreach_get('co',co);co=np.c_[co.reshape(-1,3),np.ones(n)]@np.array(w).T[:,:3];mt=np.empty(len(me.polygons),'i4');me.polygons.foreach_get('material_index',mt)
    for i,s in enumerate(o.material_slots):
        nm=s.material.name if s.material else ''
        if any(k in nm for k in('Badge','Plate','TexturedB','SF90XXStradale_2024TexturedA')) and 'License' not in nm:
            for p in me.polygons:
                if mt[p.index]==i:
                    q=co[list(p.vertices)][:3];a=np.cross(q[1]-q[0],q[2]-q[0])/2;E.append((*q.mean(0),*a,nm[-28:],np.ptp(co[list(p.vertices)],0).max()))
for o,w in src:o.parent=None;o.matrix_world=w
# amas d'emblemes
C=np.array([e[:3] for e in E]);A=np.array([e[3:6] for e in E]);lab=-np.ones(len(C),int);k=0
for i in range(len(C)):
    if lab[i]>=0:continue
    p=[i];lab[i]=k
    while p:
        j=p.pop();m=(lab<0)&(np.linalg.norm(C-C[j],axis=1)<.035);lab[m]=k;p+=list(np.where(m)[0])
    k+=1
cs=bpy.data.collections.new('s');cn=bpy.data.collections.new('n');sc.collection.children.link(cs);sc.collection.children.link(cn)
for o,_ in src:
    for c in list(o.users_collection):c.objects.unlink(o)
    cs.objects.link(o)
F={'paint':((.9,.28,.01),.35,.22),'black':((.03,.03,.03),0,.4),'chrome':((.8,.8,.8),1,.2),'accent':((.012,.012,.012),0,.95),'glass':((.05,.06,.07),0,.08),'lens':((.6,.02,.02),0,.15),'lamp':((1,.9,.7),0,.3),'housing':((.5,.5,.5),1,.25),'red':((.6,.01,.01),0,.3),'jaune':((.9,.6,.02),0,.3),'badge':((1,0,1),0,.4)};M={}
for n,(c,me_,ro) in F.items():
    m=bpy.data.materials.new('N'+n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=me_;b.inputs['Roughness'].default_value=ro;M[n]=m
for f in glob.glob(G+'/*.npz'):
    n=os.path.basename(f)[:-4];d=np.load(f)
    if 'pos' not in d:continue
    me=bpy.data.meshes.new(n);me.from_pydata(d['pos'].tolist(),[],d['idx'].tolist());me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.normals_split_custom_set_from_vertices(d['nrm'].tolist())
    for t in ([str(t) for t in d['tags']] if 'tags' in d else [n]):
        q='badge' if n=='badge' else t.split('@')[0];me.materials.append(M.get(q,M['black']))
    if 'tag' in d:me.polygons.foreach_set('material_index',d['tag'][d['idx'][:,0]].astype(np.int32))
    cn.objects.link(bpy.data.objects.new('n_'+n,me))
ids=[e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items];sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in ids else 'BLENDER_EEVEE_NEXT'
try:sc.eevee.taa_render_samples=8
except Exception:pass
sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.78,.82,1)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.clip_start=.005
s=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));s.data.energy=2.5;sc.collection.objects.link(s)
def prend(nom,p,t,l=None,o=None):
    cam.data.type='ORTHO' if o else 'PERSP'
    if o:cam.data.ortho_scale=o
    else:cam.data.lens=l
    cam.location=p;q=(V(t)-V(p)).to_track_quat('-Z','Y');cam.rotation_euler=q.to_euler();s.rotation_euler=(q@mathutils.Quaternion((1,.25,.2,0)).normalized()).to_euler()
    for a,c in(('s',cs),('n',cn)):
        cs.hide_render=a!='s';cn.hide_render=a!='n';sc.render.filepath=os.path.abspath(f'{O}/{nom}_{a}.png');bpy.ops.render.render(write_still=True)
L=[]
sc.render.resolution_x=480;sc.render.resolution_y=320
for i in range(k):
    m=lab==i;ar=np.linalg.norm(A[m],axis=1);a=A[m].sum(0)
    if ar.sum()<2e-5:continue
    big=ar>ar.max()*.3;n=a/np.linalg.norm(a) if np.linalg.norm(a)>.3*ar.sum() else A[m][ar.argmax()]/ar.max()
    lo,hi=C[m].min(0),C[m].max(0);c=(lo+hi)/2
    if c[0]>.05 and any(abs(c[0]+q[0])<.02 and np.linalg.norm(c[1:]-q[1:])<.02 for q,_ in L):pass
    L.append((c,n))
L=[(c,n) for c,n in L if not(c[0]>.05 and any(np.linalg.norm(c*[-1,1,1]-q)<.02 for q,_ in L))]   # un cote suffit
f=open(O+'/liste.txt','w')
for i,(c,n) in enumerate(L[:40]):
    m=np.linalg.norm(C-c,axis=1);j=lab[m.argmin()];e=np.ptp(C[lab==j],0).max()+max(E[x][7] for x in np.where(lab==j)[0]);z=max(e*1.35,.05);prend(f'logo_{i:02d}',c+n*.25,c,o=z)
    f.write(f'{i} centre {np.round(c,3).tolist()} normale {np.round(n,2).tolist()} taille {e:.3f} {E[np.where(lab==j)[0][0]][6]}\n')
f.close()
