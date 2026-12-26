import os,sys,subprocess,glob,shutil,hashlib,json
os.chdir('C:/ps5-autoloader/krims-menu/vimod');W='game/custom/porsche'
A=W+'/out/comet7/vehicles_cars_sport.rpf';F=W+'/out/fini/vehicles_cars_sport.rpf';D='game/donor/vehicles_cars_sport/raw_hash_'
L=json.load(open(W+'/liste.json'));st={r['hash'][2:].upper():r['start'] for r in L}
R=[(n,h,st[h.upper()]) for n,h in(('hi','92058099bf07c8f0'),('mid','cef88580b8f15c31'))];print(R)
os.makedirs(W+'/out/fini',exist_ok=True);shutil.copyfile(A,F)
def tranche(q):
    for n,h,at in R:
        src=glob.glob(W+('/raw' if n=='hi' else '/raw_mid')+'/**/*.virtual',recursive=True)[0];d=f'{W}/fen/{n}{q}';os.makedirs(d,exist_ok=True)
        v,p=os.path.getsize(src),os.path.getsize(src.replace('.virtual','.physical'))
        with open(F,'rb') as f:f.seek(at+16);a=f.read(v);b=f.read(p)
        open(d+'/x.virtual','wb').write(a);open(d+'/x.physical','wb').write(b)
        if q=='_brut':assert a==open(src,'rb').read(),n
def run(t,q):
    for n,h,at in R:print('===',t,n,flush=True);subprocess.run([sys.executable,'tools/import/'+t,F,hex(at),f'{W}/fen/{n}{q}',D+h],check=True)
tranche('_brut');run('retouches_os.py','_brut');tranche('_avant');run('fit_cells_bones.py','_avant');tranche('')
subprocess.run([sys.executable,'tools/import/retouches_pieces.py',F,W+'/liste.json',W+'/from/vehicles_cars_sport.rpf','game/donor/vehicles_cars_sport/export/vehicles_cars_sport.rpf'],check=True)
for n,h,at in R: subprocess.run([sys.executable,'tools/import/move_bones.py',F,F,str(at),f'{W}/fen/{n}','seat_dside_f=0,0,0.025','seat_pside_f=0,0,0.025'],check=True)
tranche('')
print('=== fenetre 31',flush=True);subprocess.run([sys.executable,'tools/research/reuse_window.py',W+'/fen/hi',W+'/fen/mid'])
print('taille',os.path.getsize(F),'sha',hashlib.sha256(open(F,'rb').read()).hexdigest())
