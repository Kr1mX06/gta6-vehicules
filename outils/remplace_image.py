"""remplace_image.py <paquet.ttpf | ftp://...> <#numero | cle hexa> <image.png> <dossier sortie> [--linear]
A lancer dans WSL. Remplace 1 image d'un .ttpf sans copier le paquet entier : mini paquet d'une image, openrage, puis correctif de taille identique.
Sort : origine.bin, neuve.bin, origine.png, relue.png, correctif.json (position et octets a changer dans le paquet). N'ecrit ni dans le paquet ni sur la console.
OPENRAGE_CLI = chemin de openrage-cli si ce n'est pas vimod/bin/openrage-cli."""
import struct,subprocess,os,sys,hashlib,shutil,json,tempfile
src,qui,png,E=sys.argv[1:5];C=os.environ.get('OPENRAGE_CLI','/mnt/c/ps5-autoloader/krims-menu/vimod/bin/openrage-cli');os.makedirs(E,exist_ok=True);D=tempfile.mkdtemp(dir='/dev/shm')+'/'
def lit(a,n):
    if '://' in src:d=subprocess.run(['curl','-s','-m','50','-r',f'{a}-{a+n-1}',src],capture_output=True).stdout
    else:
        with open(src,'rb') as f:f.seek(a);d=f.read(n)
    if len(d)!=n:sys.exit(f'lecture incomplete a {a:#x} : {len(d)} sur {n}')
    return d
try:
    T=lit(0,16);assert T[:4] in(b'ETPF',b'FPTE'),('pas un paquet .ttpf attendu',T[:4]);n=struct.unpack_from('<I',T,8)[0];R=lit(16,24*n)          # n lignes de 16 octets, puis n cles de 8
    ligne=lambda i:R[16*i:16*i+16];page=lambda i:struct.unpack_from('<I',ligne(i),8)[0]&0x1fffff;cles=struct.unpack_from(f'<{n}Q',R,16*n)
    if qui[0]!='#' and int(qui,16) not in cles:sys.exit('cle absente de ce paquet : chercher sa cle de renvoi, ou un autre paquet')
    N=int(qui[1:]) if qui[0]=='#' else cles.index(int(qui,16))
    if N+1>=n:sys.exit('derniere image du paquet : cas non gere')
    a,b=page(N),page(N+1);z=(b-a)*4096;o=lit(a*4096,z);P=16
    E2=[bytearray(ligne(i)) for i in(N,N+1)]
    for v,p in zip(E2,(P,P+b-a)):struct.pack_into('<I',v,8,struct.unpack_from('<I',v,8)[0]&~0x1fffff|p)
    h=T[:8]+struct.pack('<I',2)+T[12:]+E2[0]+E2[1]+struct.pack('<2Q',*cles[N:N+2]);h+=bytes(P*4096-len(h));queue=bytes(4<<16)
    def ecrit(f,c):open(D+f,'wb').write(h+c+queue)
    def run(*x):
        r=subprocess.run([C,'ttpf',*x],capture_output=True,text=True);print(*x[:1],r.returncode,(r.stdout+r.stderr).strip()[-300:])
        if r.returncode:sys.exit('ECHEC openrage')
    ecrit('av.ttpf',o);run('export',D+'av.ttpf',D+'av','--index','0')
    run('replace',D+'av.ttpf','#0',png,'-o',D+'ap.ttpf','--quality','high','--linear' if '--linear' in sys.argv else '--srgb')
    f=open(D+'av.ttpf','rb').read();g=open(D+'ap.ttpf','rb').read();i,j=P*4096,P*4096+z
    if len(f)!=len(g) or f[:i]!=g[:i] or f[j:]!=g[j:]:sys.exit('REFUS : autre taille, image aux memes dimensions et format obligatoire')
    q=g[i:j];ecrit('re.ttpf',q);run('export',D+'re.ttpf',D+'re','--index','0')
    open(E+'/origine.bin','wb').write(o);open(E+'/neuve.bin','wb').write(q)
    for s,t in(('av','origine.png'),('re','relue.png')):shutil.copy(D+s+'/'+os.listdir(D+s)[0],E+'/'+t)
    s=lambda x:hashlib.sha256(x).hexdigest();k=dict(paquet=src.rsplit('/',1)[-1],index=N,cle=f'{cles[N]:016x}',position=a*4096,octets=z,sha_origine=s(o),sha_neuve=s(q));json.dump(k,open(E+'/correctif.json','w'),indent=1);print(json.dumps(k))
finally:shutil.rmtree(D,ignore_errors=True)
