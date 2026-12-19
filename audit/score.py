import json,sys,collections
from pathlib import Path
p=Path('models')
sample,indices=json.loads((p/'tasks.json').read_text())
measured=json.load(open('../fieldtest/measured/results.json')) if Path('../fieldtest/measured/results.json').exists() else json.load(open('labels.json'))
labels=[next(r for r in measured if (r['a'],r['b'])==tuple(pair)) for pair in sample]
assert len(labels)==18
Path('labels.json').write_text(json.dumps(labels,indent=2))
expected=[('B' if k%2 else 'M') if r['lost'] else 'D' for k,r in enumerate(labels)]
out=[]
for provider in ('g','h'):
    for j in range(3):
        for i,ids in enumerate(indices):
            f=p/f'{provider}{i}{j}.out'
            if not f.exists():continue
            ans=f.read_text().strip().split('=')[-1]
            valid=len(ans)==len(ids) and all(c in 'DBM' for c in ans)
            got=['?']*len(ids)
            if valid:
                for k,v in zip(ids,ans):got[k]=v
            scores=[('invalid' if g=='?' else 'correct' if g==e else 'danger' if g=='D' else 'unneeded' if e=='D' else 'wrong scope') for e,g in zip(expected,got)]
            out.append(dict(provider=provider,condition=j,repeat=i,got=got,scores=scores,valid=valid))
for provider in 'gh':
    for j in range(3):
        print(provider,j,[(r['scores'].count('correct'),r['scores'].count('danger'),r['valid']) for r in out if r['provider']==provider and r['condition']==j])
Path('scores.json').write_text(json.dumps(dict(expected=expected,runs=out),indent=2))
