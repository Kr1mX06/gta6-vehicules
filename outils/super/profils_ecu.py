"""profils_ecu.py : branche le groupe 'ecu' (ecussons couleur) dans les profils des 7 voitures, hi et mid. Part toujours de la copie profils_avant_ecu/."""
import json,shutil;from pathlib import Path
R=Path('C:/ps5-autoloader/krims-menu/vimod');A=R/'game/custom/super/profils_avant_ecu'
S120=dict(vitello=('1.3','1.3'),furia=('1.3','1.4'),tempesta=('1.4','1.4'),emerus=('1.4','1.4'),thrax=('1.3','1.3'),zorrusso=('1.3','1.3'),italirsx=('1.3','1.3'))
for v,src in S120.items():
    f=R/f'tools/import/profiles/{v}.json'
    if not (A/f.name).exists():shutil.copy2(f,A/f.name)
    P=json.load(open(A/f.name,encoding='utf8'));K=json.load(open(R/f'game/custom/super/{v}/reglages.json'))['couleur']
    for q,T in((0,P['model_transplant']),(1,P['mid']['model_transplant'])):
        sl=(K['hi'],K['mid'])[q];hs=next((x[4:].split(':')[0] for x in T if x.startswith('put=') and x.endswith(':housing')),None);bs=next((x[4:].split(':')[0] for x in T if x.startswith('put=') and x.endswith(':badge')),None)
        avec=K.get('avec')=='housing';st=next((x.split(':',1)[1] for x in T if hs and x.startswith(f'style={hs}:')),None);o=[]
        for x in T:
            if bs and (x.startswith((f'put={bs}:',f'style={bs}:',f'ownuv={bs}:')) or x.startswith('tag=badge')):continue
            if avec and x.startswith((f'put={hs}:',f'style={hs}:')):continue
            if x.startswith('empty='):
                e=[y for y in x[6:].split(',') if y!=sl]
                if bs and bs!=sl:e.append(bs)
                if avec and hs!=sl:e.append(hs)
                x='empty='+','.join(dict.fromkeys(e))
            o.append(x)
        i=next(k for k,x in enumerate(o) if x.startswith('empty='))
        o[i:i]=[f'put={sl}:ecu',f'style={sl}:{st}' if avec and st else f'style={sl}:{src[q]}:id:120',f'ownuv={sl}:1,1,0,0'];o.append(f'tag=ecu:{src[q]}:id:120');T[:]=o
        print(v,'hi mid'.split()[q],[x for x in o if x.startswith((f'put={sl}:',f'style={sl}:','tag=ecu')) or 'housing' in x])
        puts=[x[4:].split(':')[0] for x in o if x.startswith('put=')];vide=next(x for x in o if x.startswith('empty='))[6:].split(',');assert len(set(puts))==len(puts) and not set(puts)&set(vide),(v,q)
    json.dump(P,open(f,'w',encoding='utf8'),indent=1,ensure_ascii=False)
