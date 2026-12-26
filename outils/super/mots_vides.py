"""mots_vides.py <archive finie> <liste.json> <export_brut origine> : paquets SANS os (mot 0xFFFF, geometrie sans canal 20) = lames noires qui tournent (prouve BMW v5, 24/12). Corps + pieces, tous niveaux."""
import sys,os,json,glob,shutil,numpy as np;R='C:/ps5-autoloader/krims-menu/vimod/';sys.path.insert(0,R+'tools/research');import vehfmt as V
from collections import Counter
A,L,O=sys.argv[1:4];D=np.memmap(A,np.uint8,'r');st={r['hash'][2:].lower():r['start'] for r in json.load(open(L,encoding='utf8'))};t=R+f'game/custom/super/tmp_mv{os.getpid()}';bad=Counter();tot=0;ex=[]
for f in sorted(glob.glob(O+'/**/*.virtual',recursive=True)):
    b=os.path.basename(f);x=b[5:21] if b.startswith('hash_') else None
    if x not in st:continue
    lv=os.path.getsize(f);lp=os.path.getsize(f[:-7]+'physical');at=st[x]+16;shutil.rmtree(t,ignore_errors=True);os.makedirs(t)
    v=D[at:at+lv].tobytes();p=D[at+lv:at+lv+lp].tobytes()
    o=open(f,'rb').read()
    open(t+'/x.virtual','wb').write(v);open(t+'/x.physical','wb').write(p)
    try:c=V.load(t)
    except Exception as e:bad['illisible']+=1;continue
    tot+=1;d=None
    for i,M in enumerate(c.models):
        for j,g in enumerate(M.geometries):
            if 20 in g.channels or not g.has_bone_words:continue
            n=sum(m.bone_word==65535 for m in g.meshlets)
            if not n:continue
            if d is None:d=V.load(os.path.dirname(f))
            h=d.models[i].geometries[j];no=sum(m.bone_word==65535 for m in h.meshlets);w=Counter(m.bone_word for m in h.meshlets).most_common(1)[0][0]
            n0=c.drawable_name.split('_')[0].split('.')[0];bad[(n0,'niveau %d'%M.level,'origine pareil' if no else 'ANORMAL')]+=1
            if not no:ex.append((c.drawable_name,M.level,f'{M.index}.{g.index}',g.count,len(g.triangles),'os origine',c.bone_name(w)))
print('fragments',tot)
for k,n in sorted(bad.items(),key=str):print(k,n)
print(*ex[:12],sep='\n');shutil.rmtree(t,ignore_errors=True)
