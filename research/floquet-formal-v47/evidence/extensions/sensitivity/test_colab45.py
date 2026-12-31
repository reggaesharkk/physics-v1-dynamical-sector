"""Check the notebook's code, Git pins and private-key resume guard."""
import ast
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

p=argparse.ArgumentParser()
p.add_argument('--notebook',type=Path,required=True)
p.add_argument('--repo',type=Path,required=True)
p.add_argument('--report',type=Path)
a=p.parse_args()
nb=json.loads(a.notebook.read_text(encoding='utf-8'))
codes=[''.join(c['source']) for c in nb['cells'] if c['cell_type']=='code']
for code in codes: ast.parse(code)
config=next(code for code in codes if 'CODE_COMMIT =' in code)
tree=ast.parse(config)
def literal(name):
    return ast.literal_eval(next(n.value for n in tree.body if isinstance(n,ast.Assign) and
        any(isinstance(t,ast.Name) and t.id==name for t in n.targets)))
commit=literal('CODE_COMMIT'); pins=literal('PINNED_HELPERS')
assert commit=='a141041a0c064ec256dc554c151f9c4a5b683715'
prefix='research/floquet-formal-v47/'
for name,h in pins.items():
    path='campaign.py' if name=='../../../campaign.py' else 'evidence/extensions/sensitivity/'+name
    raw=subprocess.check_output(['git','show',commit+':'+prefix+path],cwd=a.repo)
    assert hashlib.sha256(raw).hexdigest()==h,name
code=next(code for code in codes if 'def authenticate_resume' in code)
fn=next(n for n in ast.parse(code).body if isinstance(n,ast.FunctionDef) and n.name=='authenticate_resume')
with tempfile.TemporaryDirectory(prefix='floquet-notebook-test-') as t:
    root=Path(t); work=root/'work'; work.mkdir(); keyfile=root/'keys'/'key'
    ns=dict(WORK=work,KEY=keyfile,MODE='run',base64=base64,os=os,serialization=serialization,
            Ed25519PrivateKey=Ed25519PrivateKey)
    exec(compile(ast.Module(body=[fn],type_ignores=[]),'<notebook>','exec'),ns)
    ns['authenticate_resume']()
    key=Ed25519PrivateKey.from_private_bytes(keyfile.read_bytes())
    public=key.public_key().public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw)
    pub=work/'local-public-key.json'; pub.write_text(base64.b64encode(public).decode()+'\n')
    ns['authenticate_resume']()
    pub.write_text(base64.b64encode(bytes(32)).decode()+'\n')
    try: ns['authenticate_resume']()
    except RuntimeError: pass
    else: raise AssertionError('substituted key accepted')
    keyfile.unlink()
    try: ns['authenticate_resume']()
    except RuntimeError: pass
    else: raise AssertionError('missing key accepted')
report=dict(commit=commit,cells=len(nb['cells']),code_cells=len(codes),pinned_helpers=len(pins),
    checks=['AST','Git blob hashes','matching key','substituted key rejected','missing key rejected'],
    notebook_sha256=hashlib.sha256(a.notebook.read_bytes()).hexdigest(),live_colab_run=False)
if a.report:
    with a.report.open('x',encoding='utf-8',newline='\n') as f: f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
print('NOTEBOOK_TESTS',json.dumps(report,sort_keys=True))
