# portes_paquets.py <archive finie> <voiture>... : mots_os.py (1 os par paquet, mot nomme) sur archives deja finies, en place
import sys,os,glob,subprocess;from pathlib import Path
sys.path[:0]=['tools/import','tools/research'];import import_car as I
S=I.ROOT/'game/custom/super';F=Path(sys.argv[1]).resolve()
for v in sys.argv[2:]:
    e=dict(l.split('=',1) for l in (S/v/'env').read_text().split('\n') if '=' in l);D=I.ROOT/'game/donor'/e['ARC']
    for n,f in(('hi',e['FRAG']),('mid',e['MID'])):
        at=int(I.row_start(F,'hash_'+f));src=glob.glob(str(D/('raw_hash_'+f))+'/**/*.virtual',recursive=True)[0];ph=src.replace('.virtual','.physical');d=S/v/'fen'/(n+'_zones');d.mkdir(parents=True,exist_ok=True)
        with open(F,'rb') as x:x.seek(at+16);a=x.read(os.path.getsize(src));b=x.read(os.path.getsize(ph))
        (d/'x.virtual').write_bytes(a);(d/'x.physical').write_bytes(b);print('==',v,n,hex(at),flush=True)
        subprocess.run([sys.executable,'tools/import/mots_os.py',str(F),hex(at),str(d),os.path.dirname(src)],check=True)
