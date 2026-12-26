"""inv.py <archive .rpf> [mots...] : voitures connues presentes (noms du menu, de liste_vraies_voitures, ou mots donnes)"""
import sys,json,re,os;os.chdir('C:/ps5-autoloader/krims-menu/vimod');sys.path[:0]=['tools','tools/import'];from gta6hash import hash64;import import_car as I
A=sys.argv[1];t='\n'.join(I.openrage('rpf9','list',I.rel(I.ROOT/A),'--json','--exe',I.rel(I.EXE),quiet=True));R={r['hash'][2:].lower():r for r in json.loads(t[t.index('['):t.rindex(']')+1])};print(len(R),'entrees')
M=set(sys.argv[2:])|set(re.findall(r'[a-z0-9_-]{3,}',open('game/custom/liste_vraies_voitures.md',encoding='utf8').read().lower()));M|={m+str(k) for m in list(M) for k in range(2,8)}
print({m:('%016x'%hash64(m+'_hi'),'%016x'%hash64(m+'_mid') in R) for m in sorted(M) if '%016x'%hash64(m+'_hi') in R})
