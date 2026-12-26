"""textures_v14.py : images de logos lues grises en jeu (format BC7 lineaire 0x313) -> BC7 sRGB 0x31b, comme i8/Porsche (couleur prouvee). Depart textures_v13."""
import subprocess,os,struct,shutil,numpy as np;from PIL import Image
os.chdir('C:/ps5-autoloader/krims-menu/vimod');S='game/custom/super/';T=S+'tex/'
L=[(405,S+'rs6/atlas.png'),(101,S+'tex/v14_101.png'),(748,S+'emerus/atlas.png'),(591,S+'thrax/atlas.png'),(180,S+'italirsx/atlas.png')]
r=lambda *a:subprocess.run(['cmd','/c','bin\\openrage-wsl.cmd','ttpf',*map(str,a)],capture_output=True,text=True,encoding='utf8',errors='replace')
if not os.path.exists(T+'pa.ttpf'):shutil.copyfile(T+'textures_v13.ttpf',T+'pa.ttpf')
with open(T+'pa.ttpf','r+b') as f:
    for i,_ in L:
        f.seek(16+16*i+4);w,=struct.unpack('<I',f.read(4));assert w&0x3ff in(0x313,0x311,0x31b,0x319),(i,hex(w&0x3ff));f.seek(16+16*i+4);f.write(struct.pack('<I',w|8))
Image.open(S+'m5/atlas.png').convert('RGB').resize((1024,1024),Image.LANCZOS).save(T+'v14_101.png')
src,dst=T+'pa.ttpf',T+'pb.ttpf'
for i,p in L:
    q=r('replace',src,f'#{i}',p,'-o',dst,'--srgb');print(i,Image.open(p).size,(q.stdout+q.stderr).strip()[-200:],flush=True);assert q.returncode==0 and os.path.getsize(dst)==554217472
    src,dst=dst,src
os.replace(src,T+'textures_v14.ttpf');os.remove(dst)
