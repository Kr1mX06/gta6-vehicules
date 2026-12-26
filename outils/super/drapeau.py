import sys,glob,numpy as np;sys.path.insert(0,'tools/research');import vehfmt as V
from collections import Counter
def scan(fs):
    R=Counter()
    for f in fs:
        try:c=V.load(f)
        except Exception as e:continue
        for M in c.models:
            for g in M.geometries:
                w=int(np.frombuffer(g.index_data[:4],'<u4')[0]);j=g.channels.get(20);J=g.joints()
                multi='?' if J is None else ('multi-os' if len(set((J[:,0]&0xfff).tolist()))>1 else 'un os');mx=0 if J is None else int((J&0xfff).max())
                R[(f'{w>>16:04x}',hex(j.code) if j else None,'poids' if 16 in g.channels else 'sans', 'triv' if g.count<4 else '')]+=1
    return R
D=glob.glob('game/donor/*/raw_hash_*');print('ORIGINE',len(D));[print('  ',k,n) for k,n in sorted(scan(D).items(),key=str)]
D=glob.glob('game/custom/super/*/fen/*/')
D=[d for d in D if d.rstrip('\\/').endswith(('hi','mid'))];print('NOUS',len(D));[print('  ',k,n) for k,n in sorted(scan(D).items(),key=str)]
