"""ecu_fin.py <voiture> : cles d'image d'ecusson dans l'archive finie de la voiture (hi + mid)."""
import sys,json,subprocess,hashlib;from pathlib import Path
sys.path.insert(0,'C:/ps5-autoloader/krims-menu/vimod/tools/import');import import_car as I
v=sys.argv[1];w=I.ROOT/'game/custom/super'/v;J=json.loads((w/'reglages.json').read_text());P=I.load_profile(J['profil']);F=w/'out'/P['archive']['name'];K=J['couleur'];C=json.loads((w.parent/'cles.json').read_text())['texture'][v]
for n,f in(('hi',P['fragment']),('mid',P['mid']['fragment'])):subprocess.run([sys.executable,str(w.parent/'matiere_ecu.py'),str(F),hex(int(I.row_start(F,f))),str(w/'fen'/n),K[n],C],check=True)
print('sha final',hashlib.sha256(F.read_bytes()).hexdigest())
