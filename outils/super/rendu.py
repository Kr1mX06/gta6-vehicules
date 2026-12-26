import bpy,sys,numpy as np,mathutils
g,out=sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
F={'paint':((.9,.28,.01),.35,.22),'black':((.03,.03,.03),0,.4),'chrome':((.8,.8,.8),1,.2),'accent':((.012,.012,.012),0,.95),'glass':((.05,.06,.07),0,.08),'lens':((.6,.02,.02),0,.15),'lamp':((1,.9,.7),0,.3),'int':((.035,.033,.033),0,.6),'housing':((.5,.5,.5),1,.25),'badge':((.8,.6,.1),0,.4),'noir':((.02,.02,.02),0,.2),'metal':((.5,.5,.52),1,.3),'cuir':((.035,.033,.033),0,.6),'tapis':((.05,.045,.045),0,.95),'colour':((.5,.02,.02),0,.4),'rouge':((.6,.02,.02),0,.4),'carbone':((.02,.02,.022),.3,.25),'tissu':((.09,.08,.08),0,.95),'ceinture':((.1,.1,.1),0,.8),'planche':((.03,.029,.029),0,.55),'garniture':((.045,.043,.043),0,.65),'plafond':((.07,.068,.065),0,.95),'sol':((.02,.02,.02),0,1),'siege':((.05,.02,.015),0,.55),'siege2':((.12,.05,.03),0,.9),'volant':((.015,.015,.015),0,.7),'coussin':((.03,.03,.03),0,.6),'ecran':((.01,.01,.01),0,.12),'retro':((.8,.8,.8),1,.03),'miroir':((.8,.8,.8),1,.03),'pneu':((.02,.02,.02),0,.6)}
M={}
for n,(c,me_,r) in F.items():
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=me_;b.inputs['Roughness'].default_value=r;M[n]=m
import glob,os
TEX={'badge':os.environ.get('ECUSSON'),'cadran':os.environ.get('CADRAN')}
for k,i in TEX.items():
    if i:
        m=bpy.data.materials.new(k+'_t');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];x=m.node_tree.nodes.new('ShaderNodeTexImage');x.image=bpy.data.images.load(i);m.node_tree.links.new(x.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.4;M[k]=m
        if k=='cadran':m.node_tree.links.new(x.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1
for f in glob.glob(g+'/*.npz'):
    n=os.path.basename(f)[:-4];d=np.load(f);me=bpy.data.meshes.new(n);me.from_pydata(d['pos'].tolist(),[],d['idx'].tolist())
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.normals_split_custom_set_from_vertices(d['nrm'].tolist())
    tags=[str(t) for t in d['tags']] if 'tags' in d else [n];k=[]
    for t in tags:
        q=t.split('@')[0]
        if n=='badge':q='badge'
        if t.startswith('lens') and ('drlight' in t):q='glass'
        if q=='lens' and 'headlight' in t:q='glass'
        k.append(q if q in M else 'black')
    for q in k:me.materials.append(M[q])
    if 'tag' in d:me.polygons.foreach_set('material_index',d['tag'][d['idx'][:,0]].astype(np.int32))
    if 'uv' in d and n.split('_')[0] in TEX:
        u=me.uv_layers.new();v=d['uv'][d['idx'].ravel()];v=np.c_[v[:,0],1-v[:,1]];u.data.foreach_set('uv',v.astype('f4').ravel())
    if os.environ.get('PORTES') and 'tag' in d:   # portes et retros ecartes : controle du classement
        co=d['pos'].copy();t=np.array([(-1 if 'dside' in x or 'mirror_l' in x else 1 if 'pside' in x or 'mirror_r' in x else 0) for x in tags])[d['tag']];co[:,0]+=t*float(os.environ['PORTES']);me.vertices.foreach_set('co',co.astype('f4').ravel());me.update()
    o=bpy.data.objects.new(n,me);sc.collection.objects.link(o)
ids=[e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items];sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in ids else 'BLENDER_EEVEE_NEXT'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.45,.5,.6,1)
s=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));s.data.energy=4;s.rotation_euler=(-.8,.35,0);sc.collection.objects.link(s)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;sc.render.resolution_x=1000;sc.render.resolution_y=640;cam.data.lens=42
V=mathutils.Vector
r=os.path.join(os.path.dirname(g),'roues.npz')
if os.path.exists(r):
    d=np.load(r);me=bpy.data.meshes.new('roues');me.from_pydata(d['v'].tolist(),[],d['f'].tolist());me.materials.append(M['pneu']);o=bpy.data.objects.new('roues',me);sc.collection.objects.link(o)
VUES={'avant':((2.9,4.6,1.5),(0,.5,.2),42),'arriere':((-2.6,-4.6,1.6),(0,-.6,.2),42),'cote':((5.6,.0,.7),(0,0,.15),42),'volant':((-.375,.02,.56),(-.375,.6,.38),30),'av_pres':((.25,3.3,.55),(.12,2.2,.15),50),'ar_pres':((.3,-3.3,.7),(.1,-2.1,.35),45),'dedans':((-.05,-.25,.56),(-.1,1,.38),17)}
if os.environ.get('YEUX'):   # vues habitacle calees sur centre volant
    e_=[float(x) for x in os.environ['YEUX'].split(',')]
    for n in('volant','dedans'):p,t,l=VUES[n];VUES[n]=(tuple(a+b for a,b in zip(p,e_)),tuple(a+b for a,b in zip(t,e_)),l)
for n,(p,t,l) in VUES.items():
    if os.environ.get('VUES') and n not in os.environ['VUES'].split(','):continue
    for o in sc.objects:
        if o.name=='glass' or o.name.startswith('verre'):o.hide_render=n in('dedans','volant')
    cam.data.lens=l;cam.data.clip_start=.02;cam.location=p;cam.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{out}_{n}.png';bpy.ops.render.render(write_still=True)
