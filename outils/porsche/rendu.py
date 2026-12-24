import bpy,sys,numpy as np,mathutils
g,out=sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
F={'paint':((.02,.09,.3),.5,.22),'black':((.03,.03,.03),0,.4),'chrome':((.8,.8,.8),1,.2),'accent':((.012,.012,.012),0,.95),'glass':((.05,.06,.07),0,.08),'lens':((.6,.02,.02),0,.15),'lamp':((1,.9,.7),0,.3),'int':((.12,.08,.06),0,.7),'housing':((.5,.5,.5),1,.25),'badge':((.8,.6,.1),0,.4)}
M={}
for n,(c,me_,r) in F.items():
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=me_;b.inputs['Roughness'].default_value=r;M[n]=m
import glob,os
for f in glob.glob(g+'/*.npz'):
    n=os.path.basename(f)[:-4];d=np.load(f);me=bpy.data.meshes.new(n);me.from_pydata(d['pos'].tolist(),[],d['idx'].tolist())
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.normals_split_custom_set_from_vertices(d['nrm'].tolist())
    tags=[str(t) for t in d['tags']] if 'tags' in d else [n];k=[]
    for t in tags:
        q=t.split('@')[0]
        if n=='badge':q='badge'
        if q=='lens' and 'headlight' in t:q='glass'
        k.append(q if q in M else 'black')
    for q in k:me.materials.append(M[q])
    if 'tag' in d:me.polygons.foreach_set('material_index',d['tag'][d['idx'][:,0]].astype(np.int32))
    o=bpy.data.objects.new(n,me);sc.collection.objects.link(o)
ids=[e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items];sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in ids else 'BLENDER_EEVEE_NEXT'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.45,.5,.6,1)
s=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));s.data.energy=4;s.rotation_euler=(-.8,.35,0);sc.collection.objects.link(s)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;sc.render.resolution_x=1000;sc.render.resolution_y=640;cam.data.lens=42
V=mathutils.Vector
for n,p,t in (('avant',(2.9,4.6,1.5),(0,.5,.3)),('arriere',(-2.6,-4.6,1.6),(0,-.6,.3)),('feux',(0,-4.2,1.0),(0,-2,.3)),('cote',(5.2,0,.8),(0,0,.3))):
    cam.location=p;cam.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{out}_{n}.png';bpy.ops.render.render(write_still=True)
