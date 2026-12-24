import json,struct
from collections import Counter
b=open('game/custom/porsche/src/porsche_911_cab.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+n])
R=json.load(open('tools/import/models/porsche_911_cab.json'))['materials']
C={}
for o in g['nodes']:
    if 'mesh' not in o:continue
    for p in g['meshes'][o['mesh']]['primitives']:
        m=g['materials'][p['material']]['name'];k=f"{o['name']}|{m}"
        r=next(r for a,r in R if a in k);t=g['accessors'][p['indices']]['count']//3
        C.setdefault((r,m),Counter())[o['name'].split('#')[0]]+=t
for k in sorted(C):print(k,dict(C[k]))
