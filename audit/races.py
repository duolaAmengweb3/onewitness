"""Deterministic interleavings. Only copies, never the source ledger."""
import tempfile,sqlite3,json,threading,shutil
from pathlib import Path
import previous
def check(lib):
    results={}
    for mode in ('before','during','mismatch','duplicate','valid'):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'state.db'
            backup=lib.db
            lib.db=sqlite3.connect(p);backup.backup(lib.db)
            lib.db.row_factory=sqlite3.Row
            m=lib.rows("select mid from rules where topic='refund' and active=1")[0]['mid']
            sequence=[]
            def revoke():
                with sqlite3.connect(p,timeout=0) as writer:
                    try:
                        writer.execute("update rules set active=0 where mid=?",(m,))
                        writer.commit();sequence.append('revoked')
                    except sqlite3.OperationalError as ex:
                        if 'locked' not in str(ex):raise
                        sequence.append('busy')
            real=lib.trial
            def pause(*args):
                if mode=='during':
                    t=threading.Thread(target=revoke);t.start();t.join()
                return real(*args)
            lib.trial=pause
            try:
                if mode=='before':revoke()
                if mode=='duplicate':
                    lib.db.execute("update rules set active=1 where topic='refund'");lib.db.commit()
                try:
                    with lib.db:
                        lib.effect('sandbox-test','refund',dict(cents=1000,attempts=2),m,'per-attempt' if mode=='mismatch' else 'per-request')
                    sequence.append('wrote')
                except ValueError:sequence.append('blocked')
                if 'busy' in sequence:revoke()
                amount=lib.db.execute("select coalesce(sum(amount),0) from ledger where job='sandbox-test'").fetchone()[0]
                results[mode]=[sequence,amount]
            finally:
                lib.db.close();lib.db=backup;lib.trial=real
    return results
if __name__=='__main__':
    print(check(previous))
    import engine
    after=check(engine)
    assert after=={'before':[['revoked','blocked'],0],'during':[['busy','wrote','revoked'],1000],'mismatch':[['blocked'],0],'duplicate':[['blocked'],0],'valid':[['wrote'],1000]}
    print(after)
    Path('races.json').write_text(json.dumps(dict(old=check(previous),new=after),indent=2))
