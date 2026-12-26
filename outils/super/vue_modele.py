# vue_modele.py -- <glb> <sortie prefixe> : modele source avec ses images, 4 vues (Workbench)
import bpy,sys;from mathutils import Matrix,Vector
g,o=sys.argv[-2:];bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=g);S=bpy.context.scene
for x in bpy.data.objects:
    if x.name.startswith('Icosphere'):x.hide_render=True
r=bpy.data.objects.new('r',None);S.collection.objects.link(r)
for x in bpy.data.objects:
    if x.parent is None and x is not r:x.parent=r
r.matrix_world=Matrix.Rotation(3.14159265,4,'Z')@Matrix.Scale(100,4)
S.render.engine='BLENDER_WORKBENCH';S.display.shading.color_type='TEXTURE';S.display.shading.light='STUDIO';S.render.resolution_x=960;S.render.resolution_y=560
c=bpy.data.cameras.new('c');c.lens=42;k=bpy.data.objects.new('c',c);S.collection.objects.link(k);S.camera=k
for n,p,t in(('avant',(-4.2,5,1.9),(0,0,.6)),('arriere',(4.2,-5,1.9),(0,0,.6)),('cote',(-7,-.1,1.1),(0,-.1,.7)),('dessus',(0,-.2,8),(0,-.21,.6))):
    k.location=p;k.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();S.render.filepath=o+n+'.png';bpy.ops.render.render(write_still=True)
