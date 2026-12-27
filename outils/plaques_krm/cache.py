import subprocess,sys,os,shutil,json,paq,surf
Y=dict(rs6='0,-2.30,.335',m5='0,-2.47,.19',tempesta='0,-1.92,.06',bmw='0,-2.15,.20',porsche='0,-2.07,-.045')
for v in sys.argv[1:]:
    for q in('hi','mid'):
        c,g,b=paq.charge(v,q);t=paq.R+f'plaques_krm/tmpc_{v}';shutil.rmtree(t,ignore_errors=True);os.makedirs(t);open(t+'/x.virtual','wb').write(c.v);open(t+'/x.physical','wb').write(c.p);st=b-len(c.v)-16
        r=subprocess.run([sys.executable,paq.R+'tools/import/move_hinges.py',paq.VO[v][0],str(st),t,'plate_r='+Y[v]],capture_output=True,text=True);shutil.rmtree(t);print(v,q,r.returncode,(r.stdout.strip().split('\n')[-1] if not r.returncode else r.stderr[-300:]));assert not r.returncode
        print('   relu',surf.osm(paq.charge(v,q)[0])['plate_r'].round(3).tolist())
