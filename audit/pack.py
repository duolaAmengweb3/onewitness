from pathlib import Path
import tempfile,hashlib,zipfile,subprocess,sys
files=sorted([p for p in Path('.').iterdir() if p.is_file() and p.name not in ['archive.sha256','enhance.py','preview.sh']]+[p for p in Path('models').iterdir() if p.is_file() and p.suffix!='.sh'])
Path('archive.sha256').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p)+'\n' for p in files))
archive='../OneWitness-Candidate.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for p in files+[Path('archive.sha256')]:z.write(p)
with tempfile.TemporaryDirectory() as tmp:
    with zipfile.ZipFile(archive) as z:z.extractall(tmp)
    for f in ('verify.py','challenge.py','verify.py'):subprocess.run([sys.executable,f],cwd=tmp,check=True,env={'PATH':'/usr/bin:/bin'})
