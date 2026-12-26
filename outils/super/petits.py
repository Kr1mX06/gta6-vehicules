import sys,numpy as np;sys.path.insert(0,'../../../tools/research');import vehfmt as V
for v in sys.argv[1:]:
  for q in('hi','mid'):
    c=V.load(f'{v}/fen/{q}')
    for M in c.models:
        if M.level:continue
        f=c.palette_map(M);print(v,q,'M',M.index,{k:x for k,x in vars(M).items() if k not in('geometries',) and not isinstance(x,(bytes,))and len(str(x))<200})
        for g in M.geometries:
            if g.count>=10 and g.bones_of_vertex(f) is not None:continue
            print('  g',g.index,'n',g.count,hex(g.shader_hash),'canaux',sorted(g.channels),'pos',np.round(g.positions()[:3],3).tolist())
            j,w=g.joints(),g.weights();print('    j',None if j is None else np.array(j)[:3].tolist(),'w',None if w is None else np.array(w)[:3].tolist())
            for m in g.meshlets[:3]:
                bw=m.bone_word;print('    paquet mot',bw,None if bw in(None,65535) else c.bone_name(f(bw)))
