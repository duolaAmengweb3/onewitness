from run import *
import hashlib
r=json.loads(Path('run.json').read_text())
m=json.loads(Path('matrix.json').read_text())
old,new=r['rules']
for rule in r['rules']:
    assert hashlib.sha256(dump(rule['card'],sort_keys=True).encode()).hexdigest()==rule['hash']
    assert rule['hash'] in rule['text']==rule['result']
assert len({x['session'] for x in r['rows']})==12
assert len({x['receipt'] for x in r['rows']})==12
assert len(r['rows'])==12
report=['# OneWitness / A rule travels between workers','', 'Generated from Meko conversation readbacks and local SQLite outcomes. Target $10 per job.','', '| Worker | Decision | Paid | Meko receipt |','|---|---|---|---|']
for j,x in enumerate(r['rows']):
    assert x['i']==j%4 and x['phase']==['blind','shared','corrected'][j//4]
    assert x['pairs']==r['rows'][j%4]['pairs']
    assert json.loads(x['result'])=={k:v for k,v in x.items() if k not in ('session','receipt','action','result')}
    if j<4:assert not x['lookup']
    else:
        source=r['rules'][j//4-1]
        assert x['lookup']['source']==source['mid'] and x['lookup']['card']==source['card']
    assert x['model']['prompt'].endswith(dump(x['lookup']['card']) if j>=4 else 'none')
    assert execute(x['pairs'],x['model']['choice'])==x['paid']
    report.append(f"| {x['worker']} | {x['model']['choice']} | ${x['paid']/100:g} | {x['receipt']} |")
assert any(x['receipt'] in new['card']['reason'] and x['paid']==2000 for x in r['rows'])
report+=['','## Same approval switch, three ways to read a rule','','Each cell covers four retry pairs and four single deliveries. A hold delays a legitimate refund.','', '| Read | Store | Check at write | Correct | Duplicate | Held |','|---|---|---|---|---|---|']
assert len(m['rows'])==96
for stage in ('queued','fresh'):
    for path in ('local','sql','meko'):
        v=m[stage][path]
        ref=old if stage=='queued' or path=='local' else new
        assert v['source']==ref['mid'] and v['card']==ref['card'] and json.loads(v['result'])['card']==ref['card']
        for gate in (False,True):
            rows=[z for z in m['rows'] if (z['stage'],z['channel'],z['check'])==(stage,path,gate)]
            assert len(rows)==8 and sum(z['retry'] for z in rows)==4
            for z in rows:assert z['paid']==(0 if gate and ref==old else 2000 if ref==old and z['retry'] else 1000)
            report.append('| '+ ' | '.join(map(str,[stage,path,gate]+[sum(z['paid']==p for z in rows) for p in (1000,2000,0)]))+' |')
report+=['','One subscription CLI, four paired inputs, fixed order. The dispatcher and reviewer are scripted. Model decisions use a closed action set. These are repeated synthetic scenarios, not independent estimates of production risk. The matrix is deterministic and uses an explicit active reference. Offline checks test consistency, not service authenticity.']
Path('report.md').write_text('\n'.join(report)+'\n')
print('\n'.join(report[6:18]))
recovery=json.loads(Path('resume.json').read_text())
assert len(recovery)==24
report+=['','## Queued Meko jobs after rejection','','Each job attempts the final write twice. Missing reads and a second withdrawal are injected locally.','']
for fault in ('none','unavailable','withdrawn during refresh'):
    group=[x for x in recovery if x['fault']==fault]
    assert len(group)==8 and sum(x['retry'] for x in group)==4
    for x in group:
        assert json.loads(x['result'])=={k:v for k,v in x.items() if k not in ('session','receipt','action','result')}
        assert x['paid']==(1000 if fault=='none' else 0)
        if fault!='unavailable':assert x['lookup']['source']==new['mid'] and x['lookup']['card']==new['card']
    report.append('- Fault '+fault+' / '+str(sum(x['paid']==1000 for x in group))+' of 8 paid once. All others held.')
Path('report.md').write_text('\n'.join(report)+'\n')
messages=json.loads(Path('messages.json').read_text())
assert len(messages)==len({x['message_id'] for x in messages})==44
items=r['rules']+r['rows']+[m[s][k] for s in ('queued','fresh') for k in ('local','sql','meko')]+recovery
for msg,item in zip(messages,items,strict=True):
    assert [msg[k] for k in ('conversation_id','message_id','input','output')]==[item[k] for k in ('session','receipt','action','result')]
print('44 Meko messages match.')
