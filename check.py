from pathlib import Path
import subprocess,sys,json,os
ROOT=Path(__file__).resolve().parent
CASES={
'click':('switch',dict(help=False,version=False,name='Robert'),dict(help=True,version=False,name='Robert'),dict(help=True,version=True,name='John Doe')),
'rich':('capture',True,True,True),
'packaging':('legacy','pytz','pytz','pytz')}
def run(name,version,kind):
    action,smoke,extra,oracle=CASES[name]
    expected={'smoke':smoke,action:extra,'oracle':oracle}[kind]
    folder=ROOT/'.deps'/f'{name}-{version}'
    assert (folder/'.ok').exists()
    p=subprocess.run([sys.executable,'-S',str(ROOT/'probe.py'),name,version,kind],env={**os.environ,'PYTHONPATH':str(folder),'PYTHONNOUSERSITE':'1'},capture_output=True,timeout=10)
    if p.returncode:raise RuntimeError(p.stderr.decode()[-320:])
    value=json.loads(p.stdout)
    return dict(test=kind,observed=value,expected=expected,passed=value==expected,exit=p.returncode)
def matrix():
    for path in sorted((ROOT/'.deps').glob('*/.ok')):
        name,v=path.parent.name.split('-')
        yield name,v
if __name__=='__main__':
    for n,v in matrix():print(n,v,[run(n,v,k)['passed'] for k in ('smoke',CASES[n][0],'oracle')])
