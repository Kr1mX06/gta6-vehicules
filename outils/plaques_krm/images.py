# WSL : 5 images de logos -> dessins tasses 80 % + plaque ; mini paquet, remplacement, relecture ; sort <i>.bin (meme taille)
import struct,subprocess,os,sys,shutil
R='/mnt/c/ps5-autoloader/krims-menu/vimod/';T=R+'game/custom/super/tex/'+os.environ.get('TX','textures_v16.ttpf');O=R+'plaques_krm/img/';os.makedirs(O,exist_ok=True);D='/dev/shm/pq5/';os.makedirs(D,exist_ok=True)
IDS=[int(x) for x in sys.argv[2:]];f=open(T,'rb');n=struct.unpack('<4I',f.read(16))[2];d=f.read(24*n);e=lambda i:list(struct.unpack_from('<4I',d,16*i));pg=lambda i:e(i)[2]&0x1fffff
P=sorted({pg(i) for i in range(n)});C=R+'bin/openrage-cli'
def run(*x):
    r=subprocess.run([C,'ttpf',*x],capture_output=True,text=True);print(x[0],r.returncode,(r.stdout+r.stderr).strip()[-110:].replace('\n',' '));assert r.returncode==0
for i in IDS:
    a=pg(i);z=(P[P.index(a)+1]-a)*4096;f.seek(a*4096);o=f.read(z);E=[e(i),e(i)];E[0][2]=E[0][2]&~0x1fffff|128;E[1][2]=E[1][2]&~0x1fffff|128+(z+65535)//65536*16
    h=b'ETPF'+bytes.fromhex('70020000')+struct.pack('<II',2,64)+struct.pack('<4I',*E[0])+struct.pack('<4I',*E[1])+d[16*n+8*i:16*n+8*i+8]*1+struct.pack('<Q',2**64-1);h+=bytes(128*4096-len(h));m=h+o+bytes(-z%65536);F=m+o+bytes(65536*2)
    open(D+'av.ttpf','wb').write(F)
    if sys.argv[1]=='lit':
        shutil.rmtree(D+'x',ignore_errors=True);run('export',D+'av.ttpf',D+'x','--index','0');shutil.copy(D+'x/'+os.listdir(D+'x')[0],O+str(i)+os.environ.get('SU','_av.png'));continue
    run('replace',D+'av.ttpf','#0',O+f'{i}_neuf.png','-o',D+'ap.ttpf','--quality','high',*(['--srgb'] if i in(610,667,405) or 1 else []))
    g=open(D+'ap.ttpf','rb').read();print(i,'entete change' if g[:128*4096]!=F[:128*4096] else 'entete pareil',len(g)==len(F),'suite pareille',g[len(m):]==F[len(m):]);open(O+f'{i}.bin','wb').write(struct.pack('<QQ',a*4096,z)+g[128*4096:128*4096+z])
    shutil.rmtree(D+'x',ignore_errors=True);run('export',D+'ap.ttpf',D+'x','--index','0');shutil.copy(D+'x/'+os.listdir(D+'x')[0],O+f'{i}_relu.png')
shutil.rmtree(D)
