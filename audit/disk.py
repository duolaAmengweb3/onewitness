from pathlib import Path
import tempfile,sqlite3,json,zipfile,platform,sys
def pair(source):
    values=json.loads(Path(source+'.json').read_text())['B']
    if len(values)!=2 or values[0]==values[1] or not all(isinstance(s,str) and 1<=len(s)<=15 and not set(s)&set('/\\\0') for s in values):raise ValueError('Unsafe fixture')
    return [s+'.txt' for s in values]
payloads=[b'booking-A',b'booking-B']
def outcome(out):
    return dict(readback=[b.decode() for b in out],distinct=len(set(out)),correct=out==payloads)
def control(base,names):
    with zipfile.ZipFile(base/'archive.zip','w') as z:
        for n,b in zip(names,payloads):z.writestr(n,b)
    with zipfile.ZipFile(base/'archive.zip') as z:archive=outcome([z.read(n) for n in names])
    db=sqlite3.connect(base/'state.db')
    db.execute('create table docs(name text primary key, body blob)')
    db.executemany('insert into docs values (?,?)',zip(names,payloads))
    db.commit();db.close()
    db=sqlite3.connect(base/'state.db')
    saved=outcome([db.execute('select body from docs where name=?',(n,)).fetchone()[0] for n in names])
    db.close()
    return dict(zip=archive,binary=saved)
def native(base,names):
    folder=base/'legacy';folder.mkdir()
    writes=[(folder/n).write_bytes(b) for n,b in zip(names,payloads)]
    return dict(writes=writes,count=len(list(folder.iterdir())),**outcome([(folder/n).read_bytes() for n in names]))
def stage(base,names,permit=False,fail=False):
    # Private unique test root. No untrusted filenames enter the production path.
    final=base/'release'
    for remap in (False,True):
        if remap and not permit:return 'blocked'
        with tempfile.TemporaryDirectory(dir=base) as tmp:
            d=Path(tmp)/'stage';d.mkdir()
            manifest={}
            try:
                for i,(name,body) in enumerate(zip(names,payloads)):
                    if fail and i==1:raise OSError('injected read failure')
                    obj=f'obj-{i}' if remap else name
                    with (d/obj).open('xb') as f:f.write(body)
                    manifest[name]=obj
            except FileExistsError:continue
            if set(manifest.values())!={f.name for f in d.iterdir()}:continue
            with (d/'manifest.json').open('x') as out:json.dump(manifest,out)
            if [(d/manifest[n]).read_bytes() for n in names]!=payloads:raise RuntimeError('mismatch')
            if final.exists():raise FileExistsError('release exists')
            d.rename(final)
            return 'remapped' if remap else 'direct'
    raise RuntimeError('unresolved')
def trial(names):
    with tempfile.TemporaryDirectory(dir='.') as tmp:
        base=Path(tmp)
        result=dict(names=names,native=native(base,names),**control(base,names))
        for mode in ('fault','strict','logical'):
            d=base/mode;d.mkdir()
            try:decision=stage(d,names,mode=='logical',mode=='fault')
            except OSError as e:
                if mode!='fault' or str(e)!='injected read failure':raise
                decision='aborted'
            final=d/'release'
            if decision in ('aborted','blocked'):
                assert not list(d.iterdir())
                result[mode]=dict(decision=decision,released=False)
            else:
                manifest=json.loads((final/'manifest.json').read_text())
                out=outcome([(final/manifest[n]).read_bytes() for n in names])
                assert out['correct'] and list(manifest)==names
                result[mode]=dict(decision=decision,released=True,manifest=manifest,**out)
        assert result['logical']['correct'] and not result['fault']['released']
        return result
def run():
    pairs=dict(plain=pair('keyplain'),guided=pair('keyguided'),case=['Doc.txt','doc.txt'],normal=['oak.txt','elm.txt'])
    return dict(system=platform.system(),os=platform.mac_ver()[0],sqlite=sqlite3.sqlite_version,rows={k:trial(v) for k,v in pairs.items()})
if __name__=='__main__':
    r=run()
    for k,v in r['rows'].items():print(k,v['native'],v['strict']['decision'],v['logical']['decision'])
    if '--save' in sys.argv:
        with open('disk.json','x') as f:json.dump(r,f,indent=2)
