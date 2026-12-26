import sys,os,json,shutil;os.chdir('C:/ps5-autoloader/krims-menu/vimod');sys.path.insert(0,'tools/import');import import_car as I
v=sys.argv[1];w=I.ROOT/'game/custom/super'/v;P=I.load_profile(json.load(open(w/'reglages.json'))['profil']);I.PROFILE_NAME=v;f=P['fragment'];a=P['archive']['name'];base,_=I.donor_paths(P);shutil.rmtree(w/'out',ignore_errors=True)
I.openrage('rpf9','import',I.rel(base),'--from',I.rel(w/'from'),'--out',I.rel(w/'out/a'),'--exe',I.rel(I.EXE),quiet=True);res=w/'out/a'/a;I.raw_export(res,f,w/'raw');print('depart ok',flush=True);s=I.row_start(res,f)
h=json.loads((w/'groups/hinges.json').read_text())['hinges']
for p,b in P['hinge_bones'].items():
    at=int(s);src=next((w/'raw').rglob('*.virtual'));n=src.stat().st_size;fh=open(res,'r+b');fh.seek(at+16);sv=fh.read(n)
    I.run([sys.executable,I.TOOLS/'import/move_hinges.py',res,s,w/'raw',b+'='+','.join('-' if x is None else f'{x:.4f}' for x in h[p])])
    try:I.raw_export(res,f,w/'raw');print('OK',b,flush=True)
    except Exception as e:
        print('CASSE',b,e,flush=True);fh.seek(at+16);fh.write(sv);fh.flush();I.raw_export(res,f,w/'raw')
    fh.close()
