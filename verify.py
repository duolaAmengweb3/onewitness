"""Recompute the evidence graph and independently rerun each probe."""
from audit import *
import collections
def check(r,book,online=False):
    n,v=r['package'],r['version']
    h=lambda x:digest(json.dumps(x,sort_keys=True).encode())
    raw={'package':n,'version':v,'smoke':r['smoke']}
    assert h(raw)==r['artifact']
    top=r['ranking'][0]
    assert book['ids'][top['source']]==top['method']
    result=dict(parent=r['artifact'],method=top['method'],extra=r['extra'],source=top['source'])
    assert h(result)==r['proof']
    assert [t['result'] for t in r['trace']]==[r['artifact'],json.dumps(result),r['decision']]
    assert r['decision']==decision(top['method'],CASES[n][0],r['smoke'],r['extra'])
    for k,t in [('smoke','smoke'),('direct',CASES[n][0]),('oracle','oracle')]:
        assert run(n,v,t)==r[k],(n,v,k)
    if r['extra']:assert r['direct']==r['extra']
    if r['followup']:assert publish(v)==r['followup']
    if online:
        a=Agent('auditor','verify '+n+' '+v)
        assert a.read(r['artifact'])==raw and a.read(r['proof'])==result
        for role,t in zip(['observer','tester','reviewer'],r['trace']):
            args=dict(agent_id='onewitness-'+role,conversation_id=t['session'],include_messages=True)
            if os.getenv('MEKO_DATAPACK_ID'):args['datapack_id']=os.environ['MEKO_DATAPACK_ID']
            msgs=a.m.call('conversation_get',**args)['messages']
            assert any(row['message_id']==t['receipt'] and row['input']==t['action'] and row['output']==t['result'] for row in msgs)
if __name__=='__main__':
    base=json.loads((ROOT/'evidence/run.json').read_text())
    rows=base['rows']+json.loads((ROOT/'evidence/extra.json').read_text())
    assert len(set((x['package'],x['version']) for x in rows))==len(rows)==30
    assert len(set(t['session'] for x in rows for t in x['trace']))==90
    assert base['resumeAt']==base['rows'][0]['artifact']
    for r in rows:check(r,base['book'],'--online' in sys.argv)
    for n in CASES:
        group=[r for r in rows if r['package']==n]
        print(n,collections.Counter((r['decision'],r['oracle']['passed']) for r in group))
    print('Verified 30 versions and 90 trace links. Online readback:', '--online' in sys.argv)
