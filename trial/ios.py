# Polaris in the real Safari of an iPhone or iPad (Apple's simulator, on a Mac): ios.py iPhone|iPad
import json, os, re, subprocess, sys, time, importlib.util
here=os.path.dirname(os.path.abspath(__file__)); spec=importlib.util.spec_from_file_location('psite',os.path.join(here,'site.py')); S=importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
want=sys.argv[1]; OUT='shots'; os.makedirs(OUT,exist_ok=True)
def sh(*a,t=300): r=subprocess.run(a,capture_output=True,text=True,timeout=t); return (r.stdout+r.stderr).strip()
D=json.loads(subprocess.run(['xcrun','simctl','list','devices','available','-j'],capture_output=True,text=True).stdout)['devices']; L=[(tuple(int(x) for x in re.findall(r'\d+',k.split('iOS-')[-1])),d['name'],d['udid']) for k,v in D.items() if 'iOS-' in k for d in v if d['name'].startswith(want)]
L.sort(key=lambda x: x[0]); new=[x for x in L if x[0]==L[-1][0]]; plain=[x for x in new if re.match(r'iPhone \d+$|iPad \(A|iPad Air',x[1])] or new; ver,name,U=plain[0]; print('using',name,'iOS','.'.join(map(str,ver)),flush=True)
t0=time.time(); print(sh('xcrun','simctl','boot',U)); print(sh('xcrun','simctl','bootstatus',U,'-b',t=600)[-200:],round(time.time()-t0),'s',flush=True)
def shoot(n):
    f=f'{OUT}/{want}-{n}.jpg'; e=sh('xcrun','simctl','io',U,'screenshot','--type=jpeg',f,t=60); sh('sips','-Z','860','-s','formatOptions','55',f)
    if os.path.exists(f): S.show(f'{want}-{n}',open(f,'rb').read())
    else: print('  no picture',n,e[-200:],flush=True)
s=S.Site(8123,shoot)
def go(q,what,secs,again=True):
    print(sh('xcrun','simctl','openurl',U,'http://localhost:8123/'+q),flush=True); t=time.time()
    while time.time()-t<45 and not s.log[-1:] and again: time.sleep(1)
    if not s.log and again: shoot('0-nothing'); print(sh('xcrun','simctl','openurl',U,'http://localhost:8123/'+q),flush=True)
    return s.wait(what,secs)
go('#todo','main',420); shoot('99-end-main'); go('?step=add#add','add',60,False)
for f in ('a.pdf','b.png','c.txt'): go('?step=file-'+f,'9-'+f,40,False)
bad=[x for x in s.log if not x['ok']]; print('ALL GOOD' if not bad else 'FINDINGS %d'%len(bad))
