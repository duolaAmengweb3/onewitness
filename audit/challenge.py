"""Re-run the recorded first-hit vs approved policies on isolated copy, never pay anyone."""
import json,sqlite3
from pathlib import Path
import engine
def test():
    r=json.load(open('audit.json')); trace=r['events']
    original=engine.db
    engine.db=sqlite3.connect(':memory:');original.backup(engine.db)
    engine.db.row_factory=sqlite3.Row
    out=[]
    try:
        for j in r['jobs']:
            t=j['topic']
            route=next(e['result'] for e in trace if e['role']=='newcomer' and e['action']=='resolved' and e['task']==t)
            if j['source']!=route['source']:continue
            base,fix=engine.rules[t]
            z={}
            for arm,action in [('old',base),('local',fix),('approved',route['action'])]:
                z[arm]=engine.trial(arm+j['id'],t,j['input'],action)
            wrong=next(m for m in r['rules'] if m['topic']==t and not m['active'])
            try:engine.effect('stale-test',t,j['input'],wrong['mid'],base)
            except ValueError as ex:assert str(ex)=='revoked'
            else:raise AssertionError()
            assert z['local']==z['approved']==j['before']
            out.append(dict(id=j['id'],stale_rejected=True,**z))
    finally:engine.db.close();engine.db=original
    assert len(out)==12
    return out
if __name__=='__main__':
    data=test()
    print('stale failures',sum(not r['old']['ok'] for r in data))
    Path('challenge.json').write_text(json.dumps(data,indent=2))
