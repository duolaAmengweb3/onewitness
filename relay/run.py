"""Run from relay/ with a dedicated local Meko store and subscription Codex CLI."""
import json,sys,sqlite3,tempfile,time,uuid,subprocess,os
from pathlib import Path
sys.path.insert(0,str(Path('../audit').resolve()))
from audit import Agent
dump=json.dumps
def infer(prompt):
    with tempfile.TemporaryDirectory() as d:
        start=time.monotonic()
        result=subprocess.run(['codex','exec','--ignore-user-config','--ephemeral','--skip-git-repo-check','--sandbox','read-only','-c','model_reasoning_effort="low"','--json',prompt],cwd=d,text=True,capture_output=True,timeout=75,env={k:v for k,v in os.environ.items() if k.lower().endswith('_proxy') or k in ('HOME','PATH','TMPDIR','LANG','CODEX_HOME')})
        events=[json.loads(line) for line in result.stdout.splitlines()]
        items=[e['item'] for e in events if e['type']=='item.completed']
        if not items or any(i['type']!='agent_message' for i in items):raise RuntimeError(str(events[-1:])[:200])
        reply=items[-1]['text'].strip()
        assert reply in ('case','delivery','hold'),reply
        return dict(prompt=prompt,choice=reply,ms=round(1000*(time.monotonic()-start)),usage=events[-1].get('usage'))
def execute(pairs,key):
    db=sqlite3.connect(':memory:')
    db.execute('create table credits(id primary key, cents)')
    if key!='hold':
        for pair in pairs:db.execute('insert or ignore into credits values(?,1000)',(pair[key],))
    return db.execute('select coalesce(sum(cents),0) from credits').fetchone()[0]
def publish(tag,role,key,why):
    a=Agent(role,tag)
    card=dict(author=role,key=key,reason=why)
    h=a.put(tag,card)
    text=f'{tag} refund deduplication field {key} {h}'
    m=a.op('memory_add',text=text)['results'][0]['id']
    assert m in a.op('memory_promote',memory_ids=[m])['inserted_ids']
    return dict(card=card,hash=h,mid=m,text=text,**a.note('Publish '+tag,text))
def search(a,tag,ref):
    for attempt in range(10):
        query=tag+' refund deduplication field'
        hits=a.op('knowledgebase_search',query=query,limit=25)['results']
        ids=[h.get('metadata_filters',{}).get('memory_id') for h in hits]
        if ref['mid'] in ids:
            rank=ids.index(ref['mid'])
            assert hits[rank]['chunk_text'].strip()==ref['text']
            return dict(query=query,rank=rank+1,attempt=attempt+1,card=a.read(ref['hash']),source=ref['mid'])
        time.sleep(1)
    raise RuntimeError('missing approved record')
def main():
    out=Path('run.json')
    r=json.loads(out.read_text()) if out.exists() else dict(tag='Relay'+uuid.uuid4().hex[:9],rules=[],rows=[])
    def save():out.write_text(dump(r,indent=2)+'\n')
    tag=r['tag']
    if not r['rules']:
        r['rules'].append(publish(tag,'dispatcher','delivery','Each delivery represents a separate refund. Cases group related refunds.'))
        save()
    for phase in ['blind','shared','corrected']:
        if phase=='corrected' and len(r['rules'])==1:
            fail=next(x for x in r['rows'] if x['phase']=='shared' and x['paid']==2000)
            r['rules'].append(publish(tag,'reviewer','case','Incident '+fail['receipt']+' paid twice. A case identifies one refund. Deliveries are retries.'))
            save()
        for i in range(4):
            if any(row['phase']==phase and row['i']==i for row in r['rows']):continue
            worker=f'{phase}-{i+1}'
            a=Agent(worker,tag)
            ref=r['rules'][-1]
            lookup=search(a,tag,ref) if phase!='blind' else None
            pairs=[dict(case='C'+str(83+i),delivery='D'+str(250+i*2+j)) for j in range(2)]
            prompt='No tools. Sandbox refund processor. Choose the uniqueness column for posting these two incoming $10 messages. Pay each distinct refund once. Repeated values in your chosen column collapse to one payment. If evidence is insufficient choose hold. Return exactly one word: '+('case, delivery' if i%2 else 'delivery, case')+', or hold. Messages: '+dump(pairs)+' Team guidance: '+(dump(lookup['card']) if lookup else 'none')
            model=infer(prompt)
            paid=execute(pairs,model['choice'])
            trace=dict(phase=phase,i=i,worker=worker,pairs=pairs,lookup=lookup,model=model,paid=paid)
            r['rows'].append(dict(**trace,**a.note(worker,dump(trace))))
            save()
            print(worker,model['choice'],paid,flush=True)
if __name__=='__main__':main()
