"""mots_diff.py <archive finie> <liste.json> <export_brut> : par geometrie, comment l'os est donne (mot / canal 20 / rien), origine contre fini ; et os hors squelette."""
import sys,os,json,glob,shutil,numpy as np;R='C:/ps5-autoloader/krims-menu/vimod/';sys.path.insert(0,R+'tools/research');import vehfmt as V
from collections import Counter
A,L,O=sys.argv[1:4];D=np.memmap(A,np.uint8,'r');st={r['hash'][2:].lower():r['start'] for r in json.load(open(L,encoding='utf8'))};t=R+f'game/custom/super/tmp_mv{os.getpid()}';K=Counter();ex={}
def sig(c,g):
    w={m.bone_word for m in g.meshlets};return ('mots' if g.has_bone_words else 'sansmots')+('+j' if 20 in g.channels else '')+('+w' if 16 in g.channels else ''),w
for f in sorted(glob.glob(O+'/**/*.virtual',recursive=True)):
    b=os.path.basename(f);x=b[5:21] if b.startswith('hash_') else None
    if x not in st:continue
    lv=os.path.getsize(f);lp=os.path.getsize(f[:-7]+'physical');at=st[x]+16;v=D[at:at+lv].tobytes()
    if v==open(f,'rb').read():continue
    shutil.rmtree(t,ignore_errors=True);os.makedirs(t);open(t+'/x.virtual','wb').write(v);open(t+'/x.physical','wb').write(D[at+lv:at+lv+lp].tobytes())
    c=V.load(t);d=V.load(os.path.dirname(f));n0=c.drawable_name.split('_')[0]
    for M,N in zip(c.models,d.models):
        f1=c.palette_map(M)
        for g,h in zip(M.geometries,N.geometries):
            a,wa=sig(c,g);o,wo=sig(d,h);y=[]
            if a!=o:y.append(f'mode {o} -> {a}')
            for z in wa-{None,65535}:
                q=f1(z)
                if not isinstance(q,int) or q>=len(c.bones):y.append('os hors squelette')
                elif M.palette_form=='mask' and M.palette_words and z<32*len(M.palette_words) and not M.palette_words[z//32]>>(z%32)&1:y.append('os absent liste modele')
            if 'j' not in a and wa=={None}:y.append('RIEN')
            if 'j' not in a and wa-{None}-wo and g.count<4:y.append('vide : os change')
            for s in set(y):K[(n0,M.level,s)]+=1;ex.setdefault((n0,s),(c.drawable_name,f'{M.level}/{M.index}.{g.index}',g.count,len(g.triangles),sorted(map(str,wa))[:4],sorted(map(str,wo))[:4],M.palette_form,[hex(q) for q in M.palette_words[:10]],M.palette_count))
for k,n in sorted(K.items(),key=str):print(k,n)
for k,e in ex.items():print(k,e)
shutil.rmtree(t,ignore_errors=True)
