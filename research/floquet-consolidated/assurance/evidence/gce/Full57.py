import os,sys,hashlib,json,shutil,tarfile,subprocess as sp,time,platform,fcntl,zipfile,signal
from pathlib import Path
PARTS={'Floquet.part00': [848208596, 'd10241e6b6cf0f6d3d167f7f453fe5fddde5bf11eb1d32b3a2387bb1943ae795'], 'Floquet.part01': [848614561, '66e870249ad89f22c1f8e6f4b590594370c31e30bda6f4660924693970865bd7'], 'Floquet.part02': [845157448, '735b231016b02fc1501f3574c6c7c58ccd5534f21cc0bcd271740a24b3a0ad46'], 'Floquet.part03': [845472976, '1e705a13eae12d59702a748e7a6810f03f2567db166ef3290cbad12533418695'], 'Floquet.part04': [842443628, 'c48a1580b7c6698b69c01881a12fa6e6a0269bbd517b30d9fdcbe9098303de8d'], 'Floquet.part05': [48203805, 'ce1966086eccb0d10bbdc2a84353219c4dfb7bca7b1fa3e9552889281e915fd9']}
H=Path.home();C=H/'calibration-7bb6f13';M=H/'mathlib';O=H/'full-7bb6f13'
T=H/'.elan/toolchains/leanprover--lean4---v4.35.0'
ROOT='FloquetConcreteLedger.verified_floquet_return'
AX=['Classical.choice','Quot.sound','propext']
HEAD='7bb6f1328c5020e707f7250e0bdb5317b4d76f93'
LEAN='eb6cafb7290e8bd5f2937522d8d804f58f02bafc'
ML='56a005855ea17e0b0958f73ec801ae140b0a1679'
EX='51fbcd9a90f152d4a166984fe03416a007ba0e69ecd45352dbd1cc269225e5d2'
NA='c240b74c152a6b5f5a3abc51045d325effff746b6db40d2fe46b84a10bd63610'
def need(ok,msg):
 if not ok:raise RuntimeError(msg)
def sha(f):
 with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def pin(f,h):
 need(sha(f)==h,'hash mismatch '+str(f));return f
def write(f,data):
 t=f.with_suffix('.tmp');t.write_text(json.dumps(data,sort_keys=True,indent=2)+'\n');t.replace(f)
def git(p,*a):return sp.check_output(['git','-C',p,*a],text=True).strip()
def resources():
 ram=int(next(x for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')).split()[1])/1048576
 return ram,shutil.disk_usage(H).free/2**30
def locate(n):
 for p in [H/n,Path.cwd()/n,H/'uploads'/n]:
  if p.is_file():return p
 raise FileNotFoundError(n)
def modules(idx):
 fs={Path(k).name:v for k,v in idx['artifact_hashes'].items()}
 need(len(fs)==4490 and fs['VerifiedReturn57.olean']=='bcdc1e08e7ae3c548bacbc4128db09f62975a4a835062cf0237210b6996c5675','manifest')
 flat=O/'imports';flat.mkdir(exist_ok=True)
 if all((flat/n).is_file() for n in fs):
  print('Rechecking staged objects')
  for n,h in fs.items():pin(flat/n,h)
  return flat
 parts=[]
 for n,(size,h) in sorted(PARTS.items()):
  p=locate(n);need(p.stat().st_size==size,n);parts.append(pin(p,h));print('Verified',n)
 old=pin(C/'objects.zip','a2d831f70a3afc8756f4d86f58b4fb626c49a1d7de13ab92879fba31fa844a7e')
 seen=set()
 def store(n,src):
  need(n in fs and n not in seen,'unexpected or duplicate '+n);seen.add(n)
  f=flat/n;tmp=flat/(n+'.partial')
  with tmp.open('wb') as out:shutil.copyfileobj(src,out,2**20)
  pin(tmp,fs[n]).replace(f)
  if len(seen)%500==0:print('Verified files',len(seen),'/ 4490')
 with zipfile.ZipFile(old) as z:
  for info in z.infolist():
   with z.open(info) as src:store(info.filename,src)
 need(len(seen)==1245,'prior set')
 with sp.Popen(['zstd','-dc',*parts],stdout=sp.PIPE) as proc:
  try:
   with tarfile.open(fileobj=proc.stdout,mode='r|',bufsize=1048576) as tar:
    for item in tar:
     need(item.isfile(),'non-file')
     with tar.extractfile(item) as src:store(item.name,src)
   proc.stdout.read();need(proc.wait()==0,'decompression')
  finally:
   if proc.poll() is None:proc.kill()
 need(seen==set(fs),'coverage')
 return flat
def inspect(raw,target=ROOT,expected=AX):
 names={0:()};found=0;ax=[];count=0;h=hashlib.sha256()
 with raw.open('rb') as s:
  for i,line in enumerate(s):
   h.update(line)
   if i==0:
    m=json.loads(line)['meta'];need(m['lean']['githash']==LEAN and m['format']['version']==m['exporter']['version']=='3.1.0','metadata')
   elif line.startswith(b'{"in":'):
    d=json.loads(line);v=d.get('str',d.get('num'));need(d['in'] not in names,'duplicate name')
    names[d['in']]=names[v['pre']]+(v.get('str',v.get('i')),)
   elif line.startswith(b'{"inductive":'):
    obj=json.loads(line)['inductive'];count+=sum(len(obj[t]) for t in ['types','ctors','recs'])
   elif line.startswith((b'{"thm":',b'{"def":',b'{"opaque":',b'{"axiom":',b'{"quot":')):
    count+=1
    if line.startswith(b'{"axiom":'):
     n=names[json.loads(line)['axiom']['name']];need(n in {tuple(x.split('.')) for x in expected},str(n));ax.append('.'.join(n))
    if line.startswith(b'{"thm":'):
     t=json.loads(line)['thm']
     if names[t['name']]==tuple(target.split('.')):
      need('value' in t,'missing proof');found+=1
 need(found==1 and sorted(ax)==expected,'target or axiom mismatch')
 return dict(sha256=h.hexdigest(),bytes=raw.stat().st_size,axioms=sorted(ax),declarations=count)
def main():
 need(platform.machine()=='aarch64' and platform.node().split('.')[0]=='floquet-audit-7bb6f13','SSH into the Floquet ARM VM')
 O.mkdir(exist_ok=True);lock=(O/'lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 need(not (O/'ACCEPT.json').exists(),'previous acceptance exists')
 ram,disk=resources();print('Available GiB RAM / disk',ram,disk)
 need(ram>36 and disk>55,'resource preflight')
 idx=json.loads(pin(C/'evidence-index.json','c666f9754a85543e75c8d7131c915035d4223f6f21292acabf93ad81d3563daf').read_bytes())
 need(idx['checkpoint']==HEAD,'checkpoint')
 exe=pin(T/'bin/leanexport',EX);checker=pin(T/'bin/nanoda_bin',NA)
 need(sp.check_output([checker,'--help'],text=True).startswith('nanoda_bin 0.4.19\n'),'checker')
 paths=[]
 for p,h in [(M,ML)]+[(M/'.lake/packages'/q['name'],q['rev']) for q in json.loads((M/'lake-manifest.json').read_bytes())['packages'] if q['type']=='git']:
  need(git(p,'rev-parse','HEAD')==h and not git(p,'status','--porcelain','--untracked-files=no'),str(p))
  paths.append(p/'.lake/build/lib/lean')
 flat=modules(idx);need(set(f.name for f in flat.iterdir())=={Path(x).name for x in idx['artifact_hashes']},'unexpected imports')
 env={k:v for k,v in os.environ.items() if not k.startswith('LEAN_')}
 env.update(LEAN_SYSROOT=str(T),LEAN_PATH=os.pathsep.join(map(str,[flat,*paths])))
 run=O/str(time.time_ns());run.mkdir();raw=O/'final.ndjson'
 identity=dict(checkpoint=HEAD,root=ROOT,exporter=EX,checker=NA,mathlib=ML,lean=LEAN,driver=sha(Path(__file__)))
 result=dict(identity=identity,status='INCOMPLETE')
 def timed(label,cmd,src,dst):
  print('Starting',label,time.ctime());start=time.monotonic();stats=run/(label+'.rss')
  with (run/(label+'.log')).open('xb') as log:
   q=sp.Popen(['/usr/bin/time','-o',stats,'-f','%M',*cmd],cwd=flat,env=env,stdin=src,stdout=dst or log,stderr=log,start_new_session=True)
   try:
    tick=0
    while q.poll() is None:
     mem,space=resources()
     if tick%15==0:
      size=dst.tell() if dst else raw.stat().st_size
      print(label,round(time.monotonic()-start),'s | NDJSON',round(size/2**30,3),'GiB | free RAM / disk',round(mem,1),round(space,1),'GiB')
     need(mem>4 and space>10,'resource stop');tick+=1;time.sleep(2)
   finally:
    if q.poll() is None:os.killpg(q.pid,signal.SIGKILL);q.wait()
  result[label]=dict(seconds=time.monotonic()-start,exit=q.returncode,peak_KiB=stats.read_text().splitlines()[-1],log_sha256=sha(run/(label+'.log')))
  write(run/'status.json',result);print(result[label]);need(q.returncode==0,label+' failed, see '+str(run))
 receipt=O/'export.json'
 if receipt.is_file():
  prior=json.loads(receipt.read_bytes());need(prior['identity']==identity,'export binding');pin(raw,prior['stream']['sha256']);result=prior;print('Reusing completed export')
 else:
  tmp=run/'export.partial'
  with tmp.open('xb') as dst:timed('export',[exe,'VerifiedReturn57','--',ROOT],None,dst)
  print('Auditing root and axiom set');result['stream']=inspect(tmp);print(result['stream']);tmp.replace(raw);write(receipt,result)
 cfg=run/'strict.json';policy=dict(use_stdin=True,num_threads=min(8,len(os.sched_getaffinity(0))),permitted_axioms=AX,unpermitted_axiom_hard_error=True,unsafe_permit_all_axioms=False,nat_extension=True,string_extension=True,print_success_message=True)
 write(cfg,policy);result['policy']=policy
 with raw.open('rb') as src:timed('nanoda',[checker,cfg],src,None)
 pin(raw,result['stream']['sha256']);log=(run/'nanoda.log').read_text()
 need('no typechecker errors' in log,'review Nanoda log before acceptance')
 result['status']='ACCEPT';write(O/'ACCEPT.json',result);print('STRICT NANODA ACCEPT',ROOT)
if __name__=='__main__':main()
