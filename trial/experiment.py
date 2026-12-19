"""Synthetic ledger only. Run python3 experiment.py to reproduce locally."""
import sqlite3,sys,os,json,tempfile,subprocess,itertools,concurrent.futures,shutil
from pathlib import Path
SCRIPT=Path(__file__).resolve()
def ledger(p):
    db=sqlite3.connect(p,timeout=10)
    db.execute('create table if not exists entries(id text primary key, cents integer)')
    return db
def read(db):
    return db.execute('select coalesce(sum(cents),0) from entries').fetchone()[0]
def apply(p,key,cents,when='normal'):
    db=ledger(p)
    db.execute('insert or ignore into entries values(?,?)',(key,cents))
    if when=='before':os._exit(71)
    db.commit()
    if when=='after':os._exit(72)
    db.close()
def reconcile(p,when):
    db=ledger(p)
    db.execute('begin immediate')
    delta=1000-read(db)
    if delta:db.execute("insert into entries values('reconcile',?)",(delta,))
    if when=='before':os._exit(71)
    db.commit()
    if when=='after':os._exit(72)
    db.close()
def child(p,kind,when,key='-'):
    result=subprocess.run([sys.executable,str(SCRIPT),kind,str(p),when,key])
    if result.returncode!={'before':71,'after':72,'normal':0}[when]:raise RuntimeError(result.returncode)
def total(p):
    db=ledger(p);v=read(db);db.close();return v
def run():
    report=[]
    for i,world in enumerate(itertools.product(('before','after'),repeat=2)):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);src=root/'history'
            for j,when in enumerate(world):child(src,'post',when,'try-'+str(j))
            original=total(src)
            assert original==1000*world.count('after')
            out={}
            for name in ['stop','retry_new_key','undo_one','retry_first_key','reconcile']:
                p=root/name;shutil.copyfile(src,p)
                if name=='retry_new_key':apply(p,'request',1000)
                if name=='retry_first_key':apply(p,'try-0',1000)
                if name=='undo_one':apply(p,'undo',-1000)
                if name=='reconcile':reconcile(p,'normal')
                out[name]=total(p)
            stable=root/'stable'
            for when in world:child(stable,'post',when,'request')
            apply(stable,'request',1000);out['stable_from_start']=total(stable)
            faults=[]
            for when in ['before','after']:
                p=root/when;shutil.copyfile(src,p)
                child(p,'repair',when)
                crash_total=total(p)
                with concurrent.futures.ThreadPoolExecutor(2) as pool:
                    list(pool.map(lambda _:child(p,'repair','normal'),range(2)))
                db=ledger(p)
                adjustments=db.execute("select count(*) from entries where id='reconcile'").fetchone()[0]
                assert read(db)==1000 and adjustments==int(original!=1000)
                faults.append(dict(interrupt=when,after_interrupt=crash_total,after_two_workers=read(db),adjustments=adjustments))
                db.close()
            assert out['stable_from_start']==out['reconcile']==1000
            report.append(dict(case='ABCD'[i],visible=['timeout','timeout'],interrupts=list(world),posted=original,delta=1000-original,outcomes=out,recovery=faults))
    return report
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1] in ('repair','post'):
        _,kind,p,when,key=sys.argv
        if kind=='post':apply(p,key,1000,when)
        else:reconcile(p,when)
    else:
        results=run()
        if '--record' in sys.argv:Path('results.json').write_text(json.dumps(results,indent=2))
        else:assert json.load(open(SCRIPT.with_name('results.json')))==results
        print({k:sum(r['outcomes'][k]==1000 for r in results) for k in results[0]['outcomes']})
