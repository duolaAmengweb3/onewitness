from engine import *
from meko import Meko
def audit(live=False):
    ev=rows('select * from events order by seq')
    jobs=rows('select * from jobs order by rowid')
    ruleset=rows('select * from rules order by topic,version')
    assert len(ev)==len({t['receipt'] for t in ev})==63 and len({t['session'] for t in ev})==6
    logs={}
    for t in ev:
        sid=t['session'];agent='ow-'+t['role']
        if live:
            if sid not in logs:logs[sid]=Meko(agent).call('conversation_get',agent_id='onewitness-'+agent,conversation_id=sid,include_messages=True)['messages']
            assert any(r['message_id']==t['receipt'] and r['output']==t['result'] and r['input']==t['task']+' · '+t['action'] for r in logs[sid])
        t['result']=json.loads(t['result'])
    assert len(jobs)==30
    def one(name,action):
        values=[e for e in ev if e['task']==name and e['action']==action]
        assert len(values)==1
        return values[0]['result']
    for j in jobs:
        t=j['topic'];job=j['id']
        for k in ('before','input','after'):j[k]=json.loads(j[k]) if j[k] else None
        e=one(job,'executed')
        assert e['source']==j['source'] and e['input']==j['input'] and all(e[k]==v for k,v in j['before'].items())
        assert (job in one(t,'impact')['affected'])==(not e['ok'])==bool(j['after'])
        if j['after']:
            r=one(job,'repaired')
            assert r['replaced']==j['source'] and r['stale_blocked'] and r['repeated'] and r['ok']
            assert any(z['active'] and z['mid']==r['source'] for z in ruleset)
        if t=='refund':assert db.execute('select sum(amount) from ledger where job=?',(job,)).fetchone()[0]==j['input']['cents']
        if t=='migration':assert {r['slot']:r['body'] for r in rows('select * from imported where job=?',job)}==dict(zip(j['input']['names'],[0,1]))
    assert len([j for j in jobs if j['after']])==9
    assert len(rows("select * from ledger where key='adjustment'"))==3
    return dict(events=ev,jobs=jobs,rules=ruleset,ledger=rows('select * from ledger'))
if __name__=='__main__':
    r=audit('--live' in sys.argv)
    if '--live' in sys.argv:Path('audit.json').write_text(json.dumps(r,indent=2))
    else:assert r==json.load(open('audit.json'))
    print('validated',len(r['events']),[(t['result']['rank'],t['result']['seen_old']) for t in r['events'] if t['action']=='resolved'])
