# WSL : images BC7 (grises en jeu) -> BC1 sRGB meme place. sort <i>.bc1 : adresse, mot1, donnees
import struct,subprocess,os,shutil
R='/mnt/c/ps5-autoloader/krims-menu/vimod/';T=R+'game/custom/super/tex/textures_v17.ttpf';O=R+'plaques_krm/img/';D='/dev/shm/pq6/';os.makedirs(D,exist_ok=True)
f=open(T,'rb');n=struct.unpack('<4I',f.read(16))[2];d=f.read(24*n);e=lambda i:list(struct.unpack_from('<4I',d,16*i));P=sorted({e(i)[2]&0x1fffff for i in range(n)})
mod={}
for i in range(n):
    x=e(i);k=((x[0]&0x3fff)+1,(x[0]>>14&0x3fff)+1)
    if x[1]&0x3f0==0x240 and x[1]&8 or x[1]&0x3ff in(0x241,0x243):mod.setdefault((k,x[0]>>28,hex(x[1])),[]).append(i)
for k in mod:
    if k[0] in((512,512),(1024,1024)):print(k,len(mod[k]),mod[k][:4])
C=R+'bin/openrage-cli'
def run(*x):
    r=subprocess.run([C,'ttpf',*x],capture_output=True,text=True);print(x[0],r.returncode,(r.stdout+r.stderr).strip()[-100:].replace('\n',' '));assert r.returncode==0
for i in(405,101,180,591,748):
    x=e(i);a=x[2]&0x1fffff;z=(P[P.index(a)+1]-a)*4096;f.seek(a*4096);o=f.read(z);dim=(x[0]&0x3fff)+1;w1,w3={512:(0x3200243,0xb800d4),1024:(0x2200243,0xb00106)}[dim];E=[[x[0],w1,x[2]&~0x1fffff|128,w3],[x[0],w1,x[2]&~0x1fffff|128+(z+65535)//65536*16,w3]]
    h=b'ETPF'+bytes.fromhex('70020000')+struct.pack('<II',2,64)+b''.join(struct.pack('<4I',*q) for q in E)+d[16*n+8*i:16*n+8*i+8]+struct.pack('<Q',2**64-1);h+=bytes(128*4096-len(h));m=h+o+bytes(-z%65536);open(D+'a','wb').write(m+o+bytes(131072));shutil.move(D+'a',D+'av.ttpf')
    p=O+(f'{i}_neuf.png' if i in(405,101) else f'{i}_src.png')
    if not os.path.exists(p):
        q=[x[0],x[1],E[0][2],x[3]];open(D+'s.ttpf','wb').write(m[:16]+struct.pack('<4I',*q)+struct.pack('<4I',q[0],q[1],E[1][2],q[3])+m[48:]+o+bytes(131072));shutil.rmtree(D+'x',ignore_errors=True);run('export',D+'s.ttpf',D+'x','--index','0');shutil.copy(D+'x/'+os.listdir(D+'x')[0],p)
    run('replace',D+'av.ttpf','#0',p,'-o',D+'ap.ttpf','--quality','high','--srgb');g=open(D+'ap.ttpf','rb').read();assert g[:128*4096]==m[:128*4096] and len(g)==len(m)+len(o)+131072
    open(O+f'{i}.bc1b','wb').write(struct.pack('<QIII',a*4096,z,w1,w3)+g[128*4096:128*4096+z]);shutil.rmtree(D+'x',ignore_errors=True);run('export',D+'ap.ttpf',D+'x','--index','0');shutil.copy(D+'x/'+os.listdir(D+'x')[0],O+f'{i}_bc1b.png')
shutil.rmtree(D)
