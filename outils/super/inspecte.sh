# inspecte.sh <voiture> : lance inspecte.py puis planches
cd /c/ps5-autoloader/krims-menu/vimod/game/custom/super; v=$1; . <(grep '^GLB\|^ESSIEUX' $v/env); c=$(python -I -c "import json;print(json.load(open('$v/outil.json'))['carte'])")
AXLES=$ESSIEUX timeout 280 $HOME/scoop/apps/blender/current/blender.exe -b --factory-startup --disable-autoexec -P inspecte.py -- $v $v/src/$GLB ../../../tools/import/models/$c.json > $v/journal/inspecte.txt 2>&1; grep -i "error\|Traceback" -A4 $v/journal/inspecte.txt | tail -6
python -I - $v <<'P'
import sys,glob;from PIL import Image,ImageDraw
v=sys.argv[1];F=sorted(glob.glob(f'{v}/inspecte/logo_*_s.png'));c=6;w,h=300,200;o=Image.new('RGB',(c*w,((len(F)+c-1)//c)*(2*h+18)))
for i,f in enumerate(F):
    x,y=i%c*w,i//c*(2*h+18);ImageDraw.Draw(o).text((x+4,y+3),f[-8:-6],fill='yellow')
    for j,g in enumerate((f,f[:-5]+'n.png')):o.paste(Image.open(g).convert('RGB').resize((w-4,h-3)),(x,y+18+j*h))
o.save(f'{v}/inspecte/planche.png');print(v,len(F))
P
