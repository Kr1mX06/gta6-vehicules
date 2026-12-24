import bpy,sys,os,glob
from mathutils import Vector as V
A=sys.argv[sys.argv.index('--')+1:];f,out=A[0],A[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
e=f.lower().rsplit('.',1)[1]
if e=='fbx':bpy.ops.import_scene.fbx(filepath=f)
elif e in('glb','gltf'):bpy.ops.import_scene.gltf(filepath=f)
elif e=='obj':bpy.ops.wm.obj_import(filepath=f)
elif e=='blend':bpy.ops.wm.open_mainfile(filepath=f,use_scripts=False)
bpy.context.view_layer.update()
M=[o for o in bpy.data.objects if o.type=='MESH'];lo=V((9e9,)*3);hi=-lo
for o in sorted(bpy.data.objects,key=lambda o:o.name):
    if o.type!='MESH':print('NOEUD',o.type,o.name,[round(x,3) for x in o.matrix_world.translation]);continue
    p=[o.matrix_world@v.co for v in o.data.vertices]
    if not p:continue
    a=[min(q[i] for q in p) for i in range(3)];b=[max(q[i] for q in p) for i in range(3)]
    lo=V(map(min,lo,a));hi=V(map(max,hi,b))
    print('MESH',o.name,'|tri',sum(len(q.vertices)-2 for q in o.data.polygons),'|',[round(x,3) for x in a],[round(x,3) for x in b],'|',[s.material.name if s.material else None for s in o.material_slots],'uv',len(o.data.uv_layers))
print('BOITE',lo[:],hi[:])
c=(lo+hi)/2;L=max(hi-lo)
s=bpy.context.scene;s.render.engine='BLENDER_WORKBENCH';s.display.shading.light='STUDIO';s.display.shading.color_type='RANDOM';s.render.resolution_x=900;s.render.resolution_y=560
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(cam);s.camera=cam;cam.data.clip_end=L*50;cam.data.clip_start=L/1000
for n,d in(('a',(1,-1.1,.5)),('b',(-1,1.1,.5)),('c',(0,.01,1.6)),('d',(1.5,0,.2))):
    cam.location=c+V(d)*L*.95;cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=out+'_'+n+'.png';bpy.ops.render.render(write_still=True)
