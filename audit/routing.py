from engine import *
def classify(x):
    if x['new']==1:return 'current'
    if x['old']==1:return 'retired'
    return 'other'
def run(live):
    data=json.load(open('probes.json'))
    assert len(data)==48
    summary=[]
    for group in [data[::2],data[1::2]]:
        summary.append(dict(queries=len(group),top=sum(x['new']==1 for x in group),stale=sum(x['old']==1 for x in group),present=sum(bool(x['new']) for x in group)))
    if live:
        a=Agent('ow-routing','Verify retrieved corrections')
        cards={}
        for r in rows('select * from rules where active=1'):
            card=a.read(r['hash'])
            assert card['action']==rules[r['topic']][1] and card['revision']==2 and card['topic']==r['topic']
            cards[r['topic']]=(r['mid'],card['action'])
    pairs=[]
    for i,(plain,scoped) in enumerate(zip(data[::2],data[1::2])):
        topic=plain['topic']
        assert scoped['query'].endswith(plain['query']) and scoped['topic']==topic
        for record in [plain,scoped]:
            t=record['trace'];assert t['action']==record['query'] and json.loads(t['result'])=={k:v for k,v in record.items() if k!='trace'}
        pick=plain if plain['new'] else scoped
        row=dict(topic=topic,question=plain['query'],first=classify(plain),second=classify(scoped),rank=pick['new'],retried=pick is scoped)
        if live:
            m,action=cards[topic]
            job,x=next(cases(topic,True))
            if not pick['new']:raise RuntimeError('No verified hit')
            with db:
                db.execute('BEGIN IMMEDIATE')
                db.execute('savepoint test')
                result=effect('probe-'+str(i),topic,x,m,action)
                db.execute('rollback to test');db.execute('release test')
            assert result['ok']
            row['trace']=a.note('Replay '+pick['trace']['receipt'],json.dumps(dict(source=m,**result)))
        pairs.append(row)
    print(summary,'fallback',sum(x['retried'] for x in pairs))
    if live:Path('route.json').write_text(json.dumps(dict(summary=summary,pairs=pairs),indent=2))
    else:
        saved=json.load(open('route.json'))
        assert summary==saved['summary'] and pairs==[{k:v for k,v in x.items() if k!='trace'} for x in saved['pairs']]
if __name__=='__main__':run('--live' in sys.argv)
