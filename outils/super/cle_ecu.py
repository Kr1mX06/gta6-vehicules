"""cle_ecu.py <raw hi> <emplacement> : cles d'images du materiau (pour retrouver image d'ecusson dans ttdb)"""
import sys,glob,os;S=sys.argv[:];sys.argv=['x','x','0',os.path.dirname(glob.glob(S[1]+'/**/*.virtual',recursive=True)[0]),S[2],'x']
exec(open('matiere_ecu.py',encoding='utf8').read().split("if __name__")[0])
c=V.load(sys.argv[3]);a,b=map(int,S[2].split('.'));g=[m for m in c.models if (m.level,m.index)==(0,a)][0].geometries[b];k=cles(g.shader)
for n in k:print(n,k[n])
