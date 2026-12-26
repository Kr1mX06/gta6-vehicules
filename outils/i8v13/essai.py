import sys,shutil,subprocess;sys.path.insert(0,'tools/import');import import_car as I
I.PROFILE_NAME='coquette';p=I.load_profile('coquette');n,f=p['archive']['name'],p['fragment'];w=I.ROOT/'game/custom/i8v11';a,e=I.donor_paths(p);t=I.ROOT/'game/custom/i8v13/essai';shutil.rmtree(t,ignore_errors=True)
S=.9832;y=lambda v:v*S+.0067;z=lambda v:(v-.348)*S+.0521;T=[x.replace('2.9,2.10,2.11','2.10') if x.startswith('empty=') else x for x in p['model_transplant']]
c=f'{-.395*S:.4f},{y(.6569)-.004:.4f},{z(.8246):.4f}:.63,.63,.63:-4,0';ec=f'{.0179*S:.4f},{y(.6539)-.004:.4f},{z(.8855):.4f}:1.05,1,.66:-4,-5.3';T+=['move=2.11:-1,-.2:'+c,'move=2.9:-1,-.2:'+c,'move=2.9:-.2,1:'+ec]
g=t/'g';shutil.copytree(w/'groups',g);shutil.copy2(I.ROOT/'game/custom/i8v13'/sys.argv[1],g/'badge.npz')
subprocess.run([sys.executable,I.TOOLS/'import/transplant_groups.py',e/n/f'{f}.fragment',f,g,t/'from'/n/f'{f}.fragment',p['bone'],*T],check=True,stdout=subprocess.DEVNULL)
try:I.openrage('rpf9','import',I.rel(a),'--from',I.rel(t/'from'),'--out',I.rel(t/'o'),'--exe',I.rel(I.EXE))
finally:shutil.rmtree(t,ignore_errors=True)
print('TIENT')
