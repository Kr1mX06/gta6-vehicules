"""bas_pose.py <super|hyper|sport|europe> : met les modeles de chargement (bas.py) dans l'archive finie, cages refaites, drapeau os, relecture. Sur copie, puis remplace l'archive. A refaire apres chaque assemblage."""
import sys,os,json,glob,shutil,struct,subprocess,numpy as np;from pathlib import Path
sys.path.insert(0,'C:/ps5-autoloader/krims-menu/vimod/game/custom/super');import vraies_matieres as Z;V=Z.V;R=Path(Z.R);os.chdir(R);sys.path[:0]=[str(R/'tools'),str(R/'tools/import')];import import_car as I;from gta6hash import hash64
src=open(Z.S+'bas.py',encoding='utf8').read();i=src.index('D=dict(');exec(src[i:src.index('\n',i)])
n=sys.argv[1];F=Path(Z.A[n]);arc=F.name;C=[v for v,(a,*_) in Z.H.items() if a==n or n=='europe' and a=='sport' and arc.endswith('sport.rpf')];T=Path(Z.S)/('tmp_bas_'+n);shutil.rmtree(T,ignore_errors=True)
for v in C:shutil.copytree(Path(Z.S)/v/'bas_from'/arc/D[v][1],T/'from'/arc/D[v][1])
I.openrage('rpf9','import',I.rel(F),'--from',I.rel(T/'from'),'--out',I.rel(T/'out'),'--exe',I.rel(I.EXE));N=T/'out'/arc;assert N.stat().st_size==F.stat().st_size
t='\n'.join(I.openrage('rpf9','list',I.rel(N),'--json','--exe',I.rel(I.EXE),quiet=True));st={r['hash'][2:].lower():r['start'] for r in json.loads(t[t.index('['):t.rindex(']')+1])}
def brut(a,nom,d):
    I.openrage('rpf9','export',I.rel(a),'--out',I.rel(d),'--kind','fragment','--under',f'{Path(a).name}/{nom}','--exe',I.rel(I.EXE),quiet=True,tool_env={'VIMOD_RAW':'1'});return str(next(Path(d).rglob('*.virtual')).parent)
for v in C:
    nom=D[v][1];h=nom.split('_')[1].split('.')[0] if nom.startswith('hash_') else '%016x'%hash64(nom);at=st[h];don=R/'game/donor'/f'vehicles_cars_{D[v][0]}'/arc
    a=brut(N,nom,T/(v+'_n'));b=brut(don,nom,T/(v+'_o'));r=subprocess.run([sys.executable,'tools/import/fit_cells_bones.py',str(N),str(at),a,b],capture_output=True,text=True,encoding='utf8');assert r.returncode==0,r.stdout[-300:]+r.stderr[-500:]
    c=V.load(a);nd=0
    with open(N,'r+b') as f:
        for M in c.models:
            for g in M.geometries:
                j=g.channels.get(20)
                if j and 16 not in g.channels and j.code==0x39:
                    w=struct.unpack('<I',g.index_data[:4])[0]
                    if not w>>17&1:f.seek(at+16+len(c.v)+g.index_at);assert f.read(4)==g.index_data[:4];f.seek(-4,1);f.write(struct.pack('<I',w|0x20000));nd+=1
    c=V.load(brut(N,nom,T/(v+'_f')));g=c.models[0].geometries[0];o=V.load(b);print(v,nom,'sommets',g.count,'tri',len(g.triangles),'boite',g.positions().min(0).round(2),g.positions().max(0).round(2),'origine',o.models[0].geometries[0].count,'drapeaux',nd,[l for l in r.stdout.split('\n') if 'off median' in l][:2],flush=True)
os.replace(N,F);shutil.rmtree(T,ignore_errors=True);print('OK',F)
