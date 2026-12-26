"""textures_v10.py : images d'ecussons des 9 voitures dans la copie du fichier textures (depart textures_v9), puis relecture et comparaison."""
import subprocess,os,numpy as np;from PIL import Image
os.chdir('C:/ps5-autoloader/krims-menu/vimod');T='game/custom/super/tex/';S='game/custom/super/'
L=[(610,S+'vitello/atlas.png',0),(667,S+'furia/atlas.png',0),(392,S+'tempesta/atlas.png',0),(748,S+'emerus/atlas.png',1),(591,S+'thrax/atlas.png',1),(758,S+'zorrusso/atlas.png',0),(180,S+'italirsx/atlas.png',1),(601,'game/custom/i8v13/601.png',0),(759,'game/custom/i8v13/759.png',0)]
r=lambda *a:subprocess.run(['cmd','/c','bin\\openrage-wsl.cmd','ttpf',*map(str,a)],capture_output=True,text=True)
src=T+'textures_v9.ttpf'
for n,(i,f,lin) in enumerate(L):
    im=Image.open(f).convert('RGB');p=T+f'v10_{i}.png'
    if lin:   # format sans sRGB : le jeu lit la valeur telle quelle -> couleurs lineaires
        a=np.asarray(im)/255.;im=Image.fromarray(np.uint8(np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)*255+.5))
    im.save(p);dst=T+('pa' if n%2 else 'pb')+'.ttpf';q=r('replace',src,f'#{i}',p,'-o',dst,'--linear' if lin else '--srgb');print(i,im.size,(q.stdout+q.stderr).strip()[-160:],flush=True);assert q.returncode==0 and os.path.getsize(dst)==554217472
    src=dst
os.replace(src,T+'textures_v10.ttpf');[os.remove(T+x) for x in('pa.ttpf','pb.ttpf') if os.path.exists(T+x)]
os.makedirs(T+'v10',exist_ok=True)
for i,f,lin in L:
    r('export',T+'textures_v10.ttpf',T+'v10','--index',i);a=np.asarray(Image.open(T+f'v10/{i}.png').convert('RGB')).astype(int);b=np.asarray(Image.open(T+f'v10_{i}.png')).astype(int);print(i,'ecart moyen relu %.2f'%abs(a-b).mean())
