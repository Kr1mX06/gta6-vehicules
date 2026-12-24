# FBX -> .glb pour model_car_groups.py : un objet par (objet, matiere), nom "<partie>#<objet>", roues sous 4 reperes
import bpy,sys,math,mathutils
src,out=sys.argv[sys.argv.index('--')+1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=src)
for o in bpy.data.objects:
    if o.type=='MESH':o.data=o.data.copy()
bpy.context.view_layer.update()
for o in [o for o in bpy.data.objects if o.type=='MESH']:
    w=o.matrix_world.copy();o.parent=None;o.matrix_world=w
    for m in [m for m in o.modifiers]:o.modifiers.remove(m)
for o in list(bpy.data.objects):
    if o.type!='MESH':bpy.data.objects.remove(o)
for o in [o for o in bpy.data.objects if len(o.data.materials)>1]:
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.separate(type='MATERIAL');bpy.ops.object.mode_set(mode='OBJECT')
P=(('Ani_Disc','roue'),('SK_Rim','roue'),('SK_Tyre','roue'),('Ani_Wheel','roue'),('SK_Brake','roue'),('Ani_Door_FL','porte'),('Ani_Door_FR','porte'),('SK_Door','porte'),('SideMirror','retro'),('SK_Hood','capot'),('SK_Spoiler','moteur'),('SK_Trunk','moteur'),('Bumper_B','parc_ar'),('Bumper_F','parc_av'),('Light_B','feu_ar'),('Light_F','feu_av'),('SK_Roof','capote'))
def bb(o):
    q=[o.matrix_world@v.co for v in o.data.vertices];return [min(p[i] for p in q) for i in range(3)],[max(p[i] for p in q) for i in range(3)]
R={}
for o in [o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)]:
    n=o.name;o.data.materials[0].name=o.data.materials[0].name.replace('S:','')
    t=next((b for a,b in P if a in n),'caisse');lo,hi=bb(o);o.name=t+'#'+n.replace('S:','')
    if t=='roue':R.setdefault(('F' if lo[1]+hi[1]<0 else 'R')+('L' if lo[0]+hi[0]>0 else 'R'),[]).append((o,lo,hi))
for k,L in R.items():
    lo=[min(x[1][i] for x in L) for i in range(3)];hi=[max(x[2][i] for x in L) for i in range(3)]
    e=bpy.data.objects.new('Roue '+k,None);bpy.context.scene.collection.objects.link(e);e.location=[(a+b)/2 for a,b in zip(lo,hi)];bpy.context.view_layer.update()
    print('ROUE',k,[round(x*100,3) for x in e.location],[round((b-a)*100,3) for a,b in zip(lo,hi)])
    for o,_,_ in L:
        w=o.matrix_world.copy();o.parent=e;o.matrix_parent_inverse=e.matrix_world.inverted();o.matrix_world=w
for o in [o for o in bpy.data.objects if o.type=='MESH' and 'MI_Logo1' in o.data.materials[0].name]:
    if not o.name.startswith('capot'):bpy.data.objects.remove(o);continue
    d=o.modifiers.new('d','DECIMATE');d.ratio=.48;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='d')
    print('BLASON',o.name,len(o.data.polygons),[tuple(round(x,3) for x in l.uv) for l in o.data.uv_layers.active.data[:3]])
bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',export_materials='EXPORT',export_image_format='NONE')
