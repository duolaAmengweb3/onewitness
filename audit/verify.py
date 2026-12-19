import hashlib,subprocess,sys,json
from pathlib import Path
if not __debug__:raise SystemExit('No -O')
for file in [Path('archive.sha256'),Path('models/frozen.sha256')]:
    for l in file.read_text().splitlines():
        h,f=l.split('  ')
        assert hashlib.sha256((file.parent/f).read_bytes()).hexdigest()==h,f
from review import audit
r=audit()
assert r==json.load(open('audit.json'))
for j in r['jobs']:
    assert sum(e['task']==j['id'] and e['action']=='repaired' for e in r['events'])==int(bool(j['after']))
before=[Path(f).read_bytes() for f in ['scores.json','labels.json','index.html','report.md']]
for file in ['score.py','build.py']:subprocess.run([sys.executable,file],check=True)
assert before==[Path(f).read_bytes() for f in ['scores.json','labels.json','index.html','report.md']]
assert len(json.load(open('scores.json'))['runs'])==18
print('Recorded audit, ledger, scores and generated files agree.')
for f in ('probes.sha256','fresh.sha256'):
    h,p=Path(f).read_text().strip().split('  ')
    assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
import routing
routing.run(False)
from races import check
import previous,engine
assert json.load(open('races.json'))==dict(old=check(previous),new=check(engine))
fresh=json.load(open('fresh.json'))
assert len(fresh)==12 and sum(len(r['attempts'])==2 for r in fresh)==7
for v in fresh:
    t=v['receipt']
    assert json.loads(t['result'])=={k:x for k,x in v.items() if k!='receipt'}
    assert v['observed']['ok'] and v['observed']['expected']==v['observed']['observed']
    assert any(q['mid']==v['source'] and q['active'] and v['topic']==q['topic'] for q in r['rules'])
print('Retrieval, fresh receipts and grant interleavings checked.')
