"""blender : rendu cote vitre, <dossier groupes> <sortie.png> [vue]"""
import bpy,sys,numpy as np,mathutils
W,o,vue=sys.argv[sys.argv.index('--')+1:][:3]
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
C={'black':(.03,.03,.035),'paint':(.25,.25,.27),'glass':(.1,.2,.5),'garniture':(.6,.12,.05),'cadre':(.02,.02,.02),'miroir':(.7,.7,.7),'chrome':(.8,.8,.8)}
for n in('trimdoor','trim_b','paint','paintdoor','glass'):
    d=np.load(f'{W}/{n}.npz');I=d['idx'].astype(int);T=d['tag'][I[:,0]]
    for k in np.unique(T):
        t=str(d['tags'][k]);r=t.split('@')[0]
        if r=='glass':continue
        J=I[T==k];u,inv=np.unique(J,return_inverse=True);m=bpy.data.meshes.new(t);m.from_pydata(d['pos'][u].tolist(),[],inv.reshape(-1,3).tolist());m.polygons.foreach_set('use_smooth',[True]*len(m.polygons));m.normals_split_custom_set_from_vertices(d['nrm'][u].tolist());ob=bpy.data.objects.new(t,m);S.collection.objects.link(ob)
        q=bpy.data.materials.new(t);q.use_nodes=True;b=q.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*C.get(r,(.3,.3,.3)),1);b.inputs['Roughness'].default_value=.22;b.inputs['Specular IOR Level'].default_value=.9;m.materials.append(q)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;N=w.node_tree;tc=N.nodes.new('ShaderNodeTexCoord');wv=N.nodes.new('ShaderNodeTexChecker');wv.inputs['Scale'].default_value=9;wv.inputs['Color1'].default_value=(1,.95,.85,1);wv.inputs['Color2'].default_value=(.12,.16,.25,1);N.links.new(tc.outputs['Generated'],wv.inputs['Vector']);N.links.new(wv.outputs['Color'],N.nodes['Background'].inputs['Color'])
V={'cote':((-2.6,-.25,1.5),(-.6,-.05,.78),24),'avant':((-1.7,1.6,1.7),(-.45,.45,.85),34)}[vue]
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co;co.location=V[0];co.rotation_euler=(mathutils.Vector(V[1])-mathutils.Vector(V[0])).to_track_quat('-Z','Y').to_euler();c.angle=np.radians(V[2]+14)
S.render.engine='CYCLES';S.cycles.samples=12;S.cycles.use_denoising=False;S.render.resolution_x=1300;S.render.resolution_y=640;S.render.filepath=o;S.view_settings.exposure=.6;bpy.ops.render.render(write_still=True)
