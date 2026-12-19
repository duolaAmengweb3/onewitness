from run import *
r=json.loads(Path('run.json').read_text())
m=json.loads(Path('matrix.json').read_text())
old,new=r['rules']
out=[]
db=sqlite3.connect(':memory:')
db.executescript('create table approval(mid);create table credits(job,k,cents,unique(job,k));')
for fault in ('none','unavailable','withdrawn during refresh'):
    for i in range(8):
        a=Agent('recovery-'+str(i),r['tag'])
        job=len(out)
        with db:
            db.execute('delete from approval')
            db.execute('insert into approval values(?)',(new['mid'],))
        assert not db.execute('select 1 from approval where mid=?',(m['queued']['meko']['source'],)).fetchone()
        lookup=None if fault=='unavailable' else search(a,r['tag'],new)
        if fault=='withdrawn during refresh':
            with db:db.execute('delete from approval')
        for attempt in range(2):
            with db:
                db.execute('begin immediate')
                if lookup and db.execute('select 1 from approval where mid=?',(lookup['source'],)).fetchone():
                    for j in range(2 if i<4 else 1):
                        pair=dict(case=i,delivery=i*2+j)
                        db.execute('insert or ignore into credits values(?,?,1000)',(job,pair[lookup['card']['key']]))
        paid=db.execute('select coalesce(sum(cents),0) from credits where job=?',(job,)).fetchone()[0]
        record=dict(job=job,fault=fault,retry=i<4,lookup=lookup,paid=paid)
        out.append(dict(**record,**a.note('Refresh and recheck',dump(record))))
Path('resume.json').write_text(dump(out,indent=2))
