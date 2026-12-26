"""pieces_fan.py : toutes pieces (fragments) de l'archive hyper : celles qui nomment / utilisent un os ventilateur, origine et archive finie."""
import sys,json,os,shutil,glob,numpy as np;R='C:/ps5-autoloader/krims-menu/vimod/';sys.path.insert(0,R+'tools/research');import vehfmt as V
A=R+'game/custom/super/zorrusso/out/vehicles_cars_c06c9f37.rpf';st={r['hash'][2:].lower():(r['start'],r['name']) for r in json.load(open(R+'game/custom/super/zorrusso/liste.json',encoding='utf8'))};D=np.memmap(A,np.uint8,'r');t=R+'game/custom/super/tmp_pf'
for f in sorted(glob.glob(R+'game/donor/vehicles_cars_c06c9f37/export_brut/**/*.virtual',recursive=True)):
    b=open(f,'rb').read()
    if b'engine_fan' not in b:continue
    h=[x for x in st if x in f.lower()] or [x for x,(s,n) in st.items() if n and f'{os.sep}{n}.' in f];d=os.path.dirname(f)
    print('##',os.path.basename(f)[:60],h)
    for q in('origine','fini'):
        try:
            shutil.rmtree(t,ignore_errors=True);os.makedirs(t);lv=len(b);p=open(f[:-8]+'.physical','rb').read() if os.path.exists(f[:-8]+'.physical') else open(f[:-7]+'physical','rb').read()
            if q=='origine':v=b
            else:
                a=st[h[0]][0]+16;v=D[a:a+lv].tobytes();p=D[a+lv:a+lv+len(p)].tobytes()
            open(t+'/x.virtual','wb').write(v);open(t+'/x.physical','wb').write(p);c=V.load(t)
        except Exception as e:print('  ',q,'ECHEC',type(e).__name__,str(e)[:90]);continue
        print('  ',q,'os',{x.name:x.index for x in c.bones if 'fan' in x.name},len(c.bones))
        for M in c.models:
            for g in M.geometries:
                if not g.count:continue
                P=g.positions();J=g.joints();s=set() if J is None else {c.bone_name(int(x)) for x in np.unique(J[:,0])};w={c.bone_name(m.bone_word) for m in g.meshlets if m.bone_word not in(None,65535)}
                if len(c.bones)<200 or any('fan' in x for x in s|w):print('     niv',M.level,M.index,g.index,g.count,'s',P.min(0).round(2).tolist(),P.max(0).round(2).tolist(),sorted(s)[:5],sorted(w)[:5])
shutil.rmtree(t,ignore_errors=True)
