"""palette_os.py <dossier raw>... : os utilises par sommets mais absents du masque d'os du modele, niveau 0"""
import sys;sys.path.insert(0,'tools/research');import vehfmt as V
for p in sys.argv[1:]:
    try:c=V.load(p)
    except Exception as e:print(p,e);continue
    for M in c.models:
        if M.level or M.palette_form!='mask':
            if not M.level:print(p[-45:],M.index,M.palette_form)
            continue
        P={b for b in range(M.palette_count) if M.palette_words[b>>5]>>(b&31)&1};m={};u=set()
        for g in M.geometries:
            J=g.joints();W=g.weights()
            if J is None:continue
            if W is None:S=set(J[:,0].tolist())
            else:S=set(J[W>0].tolist()) if J.shape==W.shape else set(J[:,0].tolist())
            u|=S
            for k in S-P:m.setdefault(f'{M.index}.{g.index}',[]).append(c.bone_name(k) if k<len(c.bones) else k)
        print(p[-45:],'modele',M.index,'masque',len(P),'utilises',len(u),'mot',[hex(w) for w in M.palette_words[:3]],'ABSENTS',m)
