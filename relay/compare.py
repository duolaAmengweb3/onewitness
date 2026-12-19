"""Interleave queued work, correction and fresh reads. Use the same rule references."""
from run import *
r=json.loads(Path('run.json').read_text())
old,new=r['rules']
db=sqlite3.connect(':memory:')
db.executescript('create table policy(id primary key,card,active); create table ledger(job,k,amount,unique(job,k));')
db.execute('insert into policy values(?,?,1)',(old['mid'],dump(old['card'])))
def read(channel,stage):
    a=Agent('reader-'+channel,stage)
    ref=db.execute('select id from policy where active').fetchone()[0]
    if channel=='local':v=dict(source=old['mid'],card=old['card'])
    if channel=='sql':v=dict(source=ref,card=json.loads(db.execute('select card from policy where id=?',(ref,)).fetchone()[0]))
    if channel=='meko':v=search(a,r['tag'],dict(mid=ref,**{k:next(x[k] for x in r['rules'] if x['mid']==ref) for k in ('hash','text')}))
    return dict(**v,**a.note(stage+' '+channel,dump(v)))
channels=['local','sql','meko']
cache={k:read(k,'queued') for k in channels}
with db:
    db.execute('update policy set active=0')
    db.execute('insert into policy values(?,?,1)',(new['mid'],dump(new['card'])))
fresh={k:read(k,'fresh') for k in channels}
rows=[]
for stage,reads in [('queued',cache),('fresh',fresh)]:
    for channel,v in reads.items():
        for check in [False,True]:
            for i in range(8):
                job=len(rows)
                pairs=[dict(case=i,delivery=i*2+j) for j in range(2)]
                if i>=4:pairs=pairs[:1]
                with db:
                    db.execute('begin immediate')
                    blocked=check and not db.execute('select active from policy where id=?',(v['source'],)).fetchone()[0]
                    if not blocked:
                        for p in pairs:db.execute('insert or ignore into ledger values(?,?,1000)',(job,p[v['card']['key']]))
                    paid=db.execute('select coalesce(sum(amount),0) from ledger where job=?',(job,)).fetchone()[0]
                rows.append(dict(job=job,stage=stage,channel=channel,check=check,retry=i<4,paid=paid))
Path('matrix.json').write_text(dump(dict(queued=cache,fresh=fresh,rows=rows),indent=2))
