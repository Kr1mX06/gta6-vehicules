"""donneur.py <profil> : prepare la voiture du jeu a remplacer. A lancer a la racine, apres `import_car.py fetch --donor <profil>`.
Exporte les modeles de son archive et les sections brutes proche + moyenne (game/donor/<archive>/raw_hash_...). Ce qui existe deja est garde."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/import'));import import_car as I
I.PROFILE_NAME=sys.argv[1];p=I.load_profile(sys.argv[1]);arc,_=I.donor_paths(p);print('export',I.rel(I.ensure_export(p)))
for f in (p['fragment'],p['mid']['fragment']):
    d=arc.parent/('raw_'+f)
    if not d.exists():I.raw_export(arc,f,d)
    print('brut',I.rel(d))
