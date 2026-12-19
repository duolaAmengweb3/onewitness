"""Optional Meko session capture in dedicated loopback sandbox."""
import sys,json,os,tempfile
from pathlib import Path
from experiment import run,apply,total,reconcile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from audit import Agent
assert os.environ['MEKO_URL']=='http://127.0.0.1:17777/mcp'
history=run()
assert history==json.load(open('results.json'))
writer=Agent('incident','Two missing replies')
inspector=Agent('observer','Close attempts and check stored credits')
worker=Agent('settle','Check evidence before action')
def note(a,question,record):
    t=a.note(question,json.dumps(record,sort_keys=True))
    return dict(question=question,result=record,receipt=t['receipt'][:12])
log=[]
for r in history:
    key=r['case']
    first=dict(request=1000,keys=['try-0','try-1'],replies=r['visible'],grant='withdrawn')
    h=writer.put('incident-'+key,first)
    events=[note(writer,key+' / May the old retry run?',dict(artifact=h,decision='block cached rule'))]
    assert worker.read(h)==first
    events.append(note(worker,key+' / Is the amount known?',dict(artifact=h,decision='hold until verified')))
    with tempfile.TemporaryDirectory() as d:
        db=Path(d)/'ledger'
        from experiment import child
        for k,w in zip(first['keys'],r['interrupts']):child(db,'post',w,k)
        obs=dict(incident=h,case=key,final=True,cents=total(db))
        src=inspector.put('observation-'+key,obs)
        events.append(note(inspector,key+' / What actually posted?',dict(artifact=src,**obs)))
        proof=worker.read(src)
        if proof['case']!=key or proof['incident']!=h or not proof['final']:raise ValueError()
        delta=first['request']-proof['cents']
        if delta!=first['request']-total(db):raise ValueError('stale')
        reconcile(db,'normal')
        assert total(db)==1000 and delta==r['delta']
        events.append(note(worker,key+' / How much should change?',dict(artifact=src,delta=delta,readback=total(db))))
    log.append(events)
Path('traces.json').write_text(json.dumps(log,indent=2))
