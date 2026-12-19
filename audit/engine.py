"""Private, synthetic workspace. No customer accounts or payment rails."""
import sqlite3,json,tempfile,subprocess,sys,uuid,time,os
from pathlib import Path
from disk import stage,payloads
from audit import Agent
db=sqlite3.connect('state.db')
db.row_factory=sqlite3.Row
db.executescript('''
create table if not exists events(seq integer primary key, role, task, action, result, session, receipt);
create table if not exists rules(topic,version,mid unique,hash,text,active,primary key(topic,version));
create table if not exists jobs(id primary key,topic,input,source,before,after);
create table if not exists ledger(id integer primary key,job,key,amount,unique(job,key));
create table if not exists imported(job,slot,body,primary key(job,slot));
''')
def rows(sql,*args):return [dict(r) for r in db.execute(sql,args)]
def log(task,action,value):
    q=task+' · '+action
    t=a.note(q,json.dumps(value,sort_keys=True))
    db.execute('insert into events(role,task,action,result,session,receipt) values(?,?,?,?,?,?)',(role,task,action,t['result'],t['session'],t['receipt']))
    db.commit()
rules={'refund':['per-attempt','per-request'],'migration':['integer-key','literal-key'],'export':['direct','exclusive']}
def push(topic,v,reason):
    old=rows('select mid from rules where topic=?',topic)
    card=dict(topic=topic,revision=v,action=rules[topic][v-1],supersedes=old,reason=reason)
    h=a.put(topic,card); text='OneWitness '+topic+' policy '+tag+' v'+str(v)+' '+h+' '+card['action']
    m=a.op('memory_add',text=text)['results'][0]['id']
    p=a.op('memory_promote',memory_ids=[m])
    assert m in p['inserted_ids']
    with db:
        db.execute('update rules set active=0 where topic=?',(topic,))
        db.execute('insert into rules values(?,?,?,?,?,1)',(topic,v,m,h,text))
    log(topic,'shared',dict(card=card,source=m,artifact=h,receipt=p))
def get(topic):
    live=rows('select * from rules where topic=? and active=1',topic)
    if len(live)!=1:raise ValueError('no active policy')
    m=live[0]
    for i in range(8):
        hits=a.op('knowledgebase_search',query='OneWitness '+topic+' policy '+tag,limit=25)['results']
        for pos,h in enumerate(hits,1):
            if h.get('metadata_filters',{}).get('memory_id')==m['mid'] and h['chunk_text'].strip()==m['text']:
                data=a.read(m['hash'])
                if data['topic']!=topic or data['revision']!=m['version'] or data['action']!=rules[topic][m['version']-1]:raise ValueError('wrong scope')
                log(topic,'resolved',dict(source=m['mid'],rank=pos,version=m['version'],action=data['action'],seen_old=any(y.get('metadata_filters',{}).get('memory_id') in {s['mid'] for s in data['supersedes']} for y in hits)))
                return m['mid'],data['action']
        time.sleep(1)
    raise RuntimeError('No verified policy '+topic)
def effect(job,topic,x,m,action):
    # Caller owns commit. Reserve SQLite's writer slot before reading the grant.
    if not db.in_transaction:db.execute('BEGIN IMMEDIATE')
    else:db.execute('UPDATE rules SET active=active WHERE 0')
    grant=rows('select mid,version from rules where topic=? and active=1',topic)
    if len(grant)!=1 or grant[0]['mid']!=m:raise ValueError('revoked')
    revision=grant[0]['version']
    if topic not in rules or revision not in (1,2) or rules[topic][revision-1]!=action:
        raise ValueError('unapproved action')
    return trial(job,topic,x,action)
def trial(job,topic,x,action):
    if topic=='refund':
        cents=x['cents']
        entries=rows('select * from ledger where job=? order by id',job)
        if not entries:
            for i in range(x['attempts']):
                key='request' if action=='per-request' else str(i)
                db.execute('insert or ignore into ledger(job,key,amount) values(?,?,?)',(job,key,cents))
        elif action=='per-request':
            surplus=sum(r['amount'] for r in entries)-cents
            if surplus>0:db.execute('insert or ignore into ledger(job,key,amount) values(?,?,?)',(job,'adjustment',-surplus))
        amount=db.execute('select sum(amount) from ledger where job=?',(job,)).fetchone()[0]
        return dict(expected=cents,observed=amount,ok=amount==cents)
    names=x['names']
    if topic=='migration':
        db.execute('delete from imported where job=?',(job,))
        for i,k in enumerate(names):
            db.execute('insert or replace into imported values(?,?,?)',(job,str(int(k)) if action=='integer-key' else k,i))
        got={r['slot']:r['body'] for r in rows('select * from imported where job=?',job)}
        return dict(expected=2,observed=len(got),ok=got==dict(zip(names,[0,1])))
    with tempfile.TemporaryDirectory() as d:
        base=Path(d)
        if action=='direct':
            for n,b in zip(names,payloads):(base/n).write_bytes(b)
            out=[(base/n).read_bytes() for n in names]
        else:
            stage(base,names,True)
            f=base/'release';lookup=json.loads((f/'manifest.json').read_text())
            out=[(f/lookup[n]).read_bytes() for n in names]
        return dict(expected=2,observed=len(set(out)),ok=out==payloads)
def cases(topic,fresh):
    for i in range(4 if fresh else 6):
        j=i+10 if fresh else i
        k=str(700+j)
        if topic=='refund':x=dict(attempts=1 if i%2 else 2,cents=1000+25*j)
        elif topic=='migration':x=dict(names=[k,str(900+j) if i%2 else '0'+k])
        else:x=dict(names=[k+'é.txt',k+('x.txt' if i%2 else 'é.txt')])
        yield topic+'-'+str(j),x
def main():
    for topic in rules:
        if role=='author':push(topic,1,'Worked on single attempts and plain keys');continue
        if role in ('worker','newcomer'):
            m,action=get(topic)
            for job,x in cases(topic,role=='newcomer'):
                with db:
                    result=effect(job,topic,x,m,action)
                    db.execute('insert into jobs values (?,?,?,?,?,null)',(job,topic,json.dumps(x),m,json.dumps(result)))
                log(job,'executed',dict(source=m,input=x,**result))
        if role=='auditor':
            old=rows('select * from rules where topic=? and active=1',topic)[0]
            impact=rows('select * from jobs where source=?',old['mid'])
            bad=[j['id'] for j in impact if not json.loads(j['before'])['ok']]
            proof=a.put('impact',impact)
            log(topic,'impact',dict(source=old['mid'],affected=bad,reviewed=len(impact),artifact=proof))
            with db:db.execute('update rules set active=0 where mid=?',(old['mid'],))
            try:get(topic)
            except ValueError:log(topic,'suspended',dict(blocked=True,source=old['mid']))
            else:raise AssertionError()
            Path(topic+'.json').write_text(json.dumps(dict(old=old['mid'],proof=proof)))
        if role=='editor':
            ref=json.load(open(topic+'.json'))
            records=a.read(ref['proof'])
            assert records==rows('select * from jobs where source=?',ref['old'])
            assert any(not json.loads(j['before'])['ok'] for j in records)
            scores={}
            for action in rules[topic]:
                db.execute('savepoint candidate')
                try:
                    scores[action]=[j['id'] for j in records if not trial('shadow-'+j['id'],topic,json.loads(j['input']),action)['ok']]
                finally:
                    db.execute('rollback to candidate');db.execute('release candidate')
            log(topic,'evaluated',scores)
            if scores[rules[topic][1]] or not scores[rules[topic][0]]:raise ValueError('no safe improvement')
            push(topic,2,ref|dict(trial=scores))
        if role=='repair':
            m,action=get(topic)
            ref=json.load(open(topic+'.json'))
            for j in a.read(ref['proof']):
                if json.loads(j['before'])['ok']:continue
                job=j['id'];x=json.loads(j['input'])
                try:
                    with db:effect(job,topic,x,ref['old'],rules[topic][0])
                except ValueError:pass
                else:raise AssertionError('stale version ran')
                with db:
                    r=effect(job,topic,x,m,action)
                    assert r['ok']
                    previous=rows('select * from ledger')
                    assert effect(job,topic,x,m,action)==r
                    assert rows('select * from ledger')==previous
                    db.execute('update jobs set after=? where id=?',(json.dumps(r),job))
                log(job,'repaired',dict(source=m,replaced=ref['old'],repeated=True,stale_blocked=True,**r))
if __name__=='__main__':
    assert os.environ['MEKO_URL']=='http://127.0.0.1:17777/mcp'
    role,tag=sys.argv[1:]
    a=Agent('ow-'+role,role+' '+tag)
    main()
