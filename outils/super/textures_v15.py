"""textures_v15.py : textures_v14 + plaques KRM 06 (plaque_krm.py)"""
import subprocess,os,numpy as np;from PIL import Image
os.chdir('C:/ps5-autoloader/krims-menu/vimod');S='game/custom/super/';T=S+'tex/'
L=[(610,'vitello'),(667,'furia'),(748,'emerus'),(591,'thrax'),(758,'zorrusso'),(180,'italirsx')]
r=lambda *a:subprocess.run(['cmd','/c','bin\\openrage-wsl.cmd','ttpf',*map(str,a)],capture_output=True,text=True,encoding='utf8',errors='replace')
src=T+'textures_v14.ttpf'
for n,(i,v) in enumerate(L):
    dst=T+('pa' if n%2 else 'pb')+'.ttpf';q=r('replace',src,f'#{i}',S+v+'/atlas_krm.png','-o',dst,'--srgb');print(i,(q.stdout+q.stderr).strip()[-90:],flush=True);assert q.returncode==0 and os.path.getsize(dst)==554217472;src=dst
os.replace(src,T+'textures_v15.ttpf');[os.remove(T+x) for x in('pa.ttpf','pb.ttpf') if os.path.exists(T+x)]
os.makedirs(T+'v15',exist_ok=True)
for i,v in L:
    r('export',T+'textures_v15.ttpf',T+'v15','--index',i);a=np.asarray(Image.open(T+f'v15/{i}.png').convert('RGB')).astype(int);b=np.asarray(Image.open(S+v+'/atlas_krm.png').convert('RGB')).astype(int);print(i,'ecart %.2f'%abs(a-b).mean())
