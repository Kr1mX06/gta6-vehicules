"""matiere_ecu.py <archive finie> <decalage hex> <dossier fenetre> <emplacement m.g> <cle image> : matiere de l'emplacement ecusson = matiere d'ecusson du jeu (images de reference), image de la voiture, relief neutre."""
import sys,json;sys.path.insert(0,'C:/ps5-autoloader/krims-menu/vimod/tools/research');import vehfmt as V
F,at,d,sl,cle=sys.argv[1:6];at=int(at,16);c=V.load(d);v=c.v;mi,gi=map(int,sl.split('.'));REF=json.load(open('C:/ps5-autoloader/krims-menu/vimod/game/custom/super/cles.json'))['ref']
def cles(i):
    """numero d'image -> (adresse de la cle, cle) pour la matiere i"""
    sp=V.ptr(v,V.ptr(v,c.drawable+0x10)+0x10);t=V.ptr(v,V.ptr(v,sp+8*i)+0x10);o={}
    for n in range(23):
        w=int.from_bytes(v[t+8*n:t+8*n+8],'little')
        if w>>28==5:
            k=V.ptr(v,V.ptr(v,t+8*n)+0x30)
            o[n]=(k+8,'%016X'%int.from_bytes(v[k+8:k+16],'little'))
    return o
if __name__=='__main__':
    g=[m for m in c.models if (m.level,m.index)==(0,mi)][0].geometries[gi];i=g.shader;assert g.shader_hash==0x4AA38282 and 20 in g.channels
    aut=[f"{m.level}:{m.index}.{k} v{q.count}" for m in c.models for k,q in enumerate(m.geometries) if q.shader==i and (m.level,m.index,k)!=(0,mi,gi)]
    K=cles(i);assert set(K)==set(map(int,REF)),sorted(K);E=[]
    for n,(o,x) in K.items():
        y=cle if n in(0,8) else REF[str(n)]
        if x!=y:E.append((o,x,y));print('  image',n,x[:8],'->',y[:8])
    assert len({o for o,_,_ in E})==len(E);print('matiere',i,'emplacement',sl,'meme matiere aussi :',aut,'modifs',len(E))
    with open(F,'r+b') as f:
        for o,x,y in E:f.seek(at+16+o);assert f.read(8)==int(x,16).to_bytes(8,'little');f.seek(at+16+o);f.write(int(y,16).to_bytes(8,'little'))
