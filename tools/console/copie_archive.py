"""copie_archive.py <start> <size> <out> : morceaux de 8 Mo, reprise possible, jeu EN PAUSE."""
import sys,os,subprocess,time
a,n,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];L='ftp://'+__import__('os').environ['PS5_HOST']+':2121/mnt/sandbox/PPSA38500_000/app0/levels_concat.rpf';M=8<<20
os.makedirs(os.path.dirname(out),exist_ok=True);p=out+'.part';d=os.path.getsize(p)//M*M if os.path.exists(p) else 0;t=time.time();T_=[]
with open(p,'r+b' if d else 'wb') as f:
    f.seek(d);f.truncate()
    while d<n:
        k=min(M,n-d)
        t1=time.time()
        for e in range(3):
            b=subprocess.run(['curl.exe','-s','-m','25','-r',f'{a+d}-{a+d+k-1}',L],capture_output=True).stdout
            if len(b)==k:break
            time.sleep(1)
        else:sys.exit(f'arret a {d}')
        f.write(b);d+=k
        dt=time.time()-t1;T_.append(dt);time.sleep(.15)
        if len(T_)>4 and dt>max(3,5*sorted(T_)[len(T_)//2]):sys.exit(f'RALENTI ({dt:.1f} s le morceau) : arret a {d}, reprise possible')
os.replace(p,out);print('OK',n,round(time.time()-t),'s')
