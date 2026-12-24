# toute donnee hors fragments Comet doit rester identique octet par octet a BMW v8
import json,re,sys
W='game/custom/porsche/';A='game/custom/i8v8/out/fini/vehicles_cars_sport.rpf';F=W+'out/fini/vehicles_cars_sport.rpf'
import os
touch={x.split('.')[0].replace('hash_','').upper() for x in os.listdir(W+'from/vehicles_cars_sport.rpf')}
L=sorted(json.load(open(W+'liste.json')),key=lambda r:r['start']);print(L[0]);a=open(A,'rb').read();b=open(F,'rb').read();assert len(a)==len(b)
bad=[];ch=0;print('entete identique',a[:L[0]['start']]==b[:L[0]['start']])
for r,n in zip(L,L[1:]+[{'start':len(a)}]):
    if a[r['start']:n['start']]!=b[r['start']:n['start']]:
        ch+=1
        if r['hash'][2:].upper() not in touch:bad.append(r['hash'])
print('entrees',len(L),'changees',ch,'attendues',len(touch),'changees hors Comet',bad)
for h in('62367F8C81ABAB61','8301DB4A578F18C5'):
    r=next(r for r in L if r['hash'][2:].upper()==h);n=min(x['start'] for x in L if x['start']>r['start']);print('BMW',h,a[r['start']:n]==b[r['start']:n])
