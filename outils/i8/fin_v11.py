import os,sys,subprocess,glob,shutil,hashlib
os.chdir('C:/ps5-autoloader/krims-menu/vimod'); W='game/custom/i8v11'; V=W
A=V+'/out/coquette/vehicles_cars_sport.rpf'; F=W+'/out/fini/vehicles_cars_sport.rpf'
D='game/donor/vehicles_cars_sport/raw_hash_'; R=(('hi','62367f8c81abab61',0xa4c0000),('mid','8301db4a578f18c5',0xaec0000))
os.makedirs(W+'/out/fini',exist_ok=True); shutil.copyfile(A,F)
def tranche(quoi):
    for n,h,at in R:
        src=glob.glob(V+('/raw' if n=='hi' else '/raw_mid')+'/**/*.virtual',recursive=True)[0]; d=f'{W}/fen/{n}{quoi}'; os.makedirs(d,exist_ok=True)
        v,p=os.path.getsize(src),os.path.getsize(src.replace('.virtual','.physical'))
        with open(F,'rb') as f: f.seek(at+16); a=f.read(v); b=f.read(p)
        open(d+'/x.virtual','wb').write(a); open(d+'/x.physical','wb').write(b); print(n,quoi,v,p,flush=True)
tranche('_brut')
for n,h,at in R:
    print('=== retouches',n,flush=True); subprocess.run([sys.executable,'tools/import/retouches_i8.py',F,hex(at),f'{W}/fen/{n}_brut',D+h,D+R[0][1]],check=True)
tranche('_avant')
for n,h,at in R:
    print('=== zones',n,flush=True); subprocess.run([sys.executable,'tools/import/fit_cells.py',F,hex(at),f'{W}/fen/{n}_avant',D+h],check=True)
tranche('_zones')
for n,h,at in R:
    print('=== mots os',n,flush=True); subprocess.run([sys.executable,'tools/import/mots_os.py',F,hex(at),f'{W}/fen/{n}_zones',D+h],check=True)
    v=open(f'{W}/fen/{n}_zones/x.virtual','rb').read(); k=lambda x:int(x,16).to_bytes(8,'little'); i,ou=-1,[]
    while (i:=v.find(k('E2A94FEC5FCBCEB5'),i+1))>=0:
        if v[i-0xa0:i-0x98]==k('791610A0630895EB'): ou.append(i-0xa0)
    assert len(ou)>=2 and ou[1]-ou[0]==0x260,ou
    with open(F,'r+b') as f:
        for o in ou[:2]: f.seek(at+16+o); assert f.read(8)==k('791610A0630895EB'); f.seek(at+16+o); f.write(k('95A38EB343A5BC3E'))
    print(n,'atlas interieur sur 2 materiaux',[hex(o) for o in ou[:2]],flush=True)
tranche('')
# the i8's wheel is 24 cm further forward than the Coquette's: so is the driver
for n,h,at in R: subprocess.run([sys.executable,'tools/import/move_bones.py',F,F,str(at),f'{W}/fen/{n}','seat_dside_f=0,0.24,0.03','seat_pside_f=0,0.24,0.02'],check=True)
tranche('')
print('=== fenetre 31',flush=True); subprocess.run([sys.executable,'tools/research/reuse_window.py',W+'/fen/hi',W+'/fen/mid'])
o=open('game/donor/vehicles_cars_sport/vehicles_cars_sport.rpf','rb').read(); print('taille',os.path.getsize(F),len(o)); print('sha',hashlib.sha256(open(F,'rb').read()).hexdigest())
