import json,random
from pathlib import Path
rng=random.Random(7419)
old={tuple(v[:2]) for b in json.load(open('../../fieldtest/model/tasks.json')) for v in b.values()}
rows=json.load(open('../../fieldtest/measured/results.json'))
sample=[]
for g,n in [('canonical',6),('case',5),('width+',4),('control',3)]:
 sample+=rng.sample([(v['a'],v['b']) for v in rows if v['group']==g and (v['a'],v['b']) not in old],n)
base=Path('../../fieldtest/model/b00.txt').read_text().split('\nA ')[0].replace('compact JSON mapping each letter A-R to one of D M B','a single line starting ANSWER= followed by exactly 18 letters D M B without spaces in order A through R')
def code(s):return ' '.join('%04X'%ord(c) for c in s)
tasks=[]
for i in range(3):
 ids=list(range(18));rng.shuffle(ids);tasks.append(ids)
 for j in range(3):
    prefix=Path(f'../../fieldtest/model/b0{j}.txt').read_text().splitlines()[1:2] if j else []
    Path(f'{i}{j}.txt').write_text('\n'.join([base]+prefix+[f"{chr(65+k)} {code(sample[t][0])} / {code(sample[t][1])} {'literal' if t%2 else 'manifest'}" for k,t in enumerate(ids)]))
Path('tasks.json').write_text(json.dumps([sample,tasks]))
