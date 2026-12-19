from pathlib import Path
import json,shutil
r=json.load(open('audit.json'));m=json.load(open('scores.json'))
def counts(vals):return len(vals)
ev=r['events']
s=['# OneWitness / Decision audit','','Generated from stored conversation receipts and readback records. Huan Xu · DuolaLab. All inputs synthetic.','','| Rule | First run | Failed | Repaired | Untouched | Fresh passed | New rank |','|---|---:|---:|---:|---:|---:|---:|']
for topic in ['refund','migration','export']:
    jobs=[j for j in r['jobs'] if j['topic']==topic]
    old=next(t['result']['source'] for t in ev if t['action']=='impact' and t['task']==topic)
    first=[j for j in jobs if j['source']==old]
    rank=next(t['result']['rank'] for t in ev if t['action']=='resolved' and t['task']==topic and t['role']=='newcomer')
    s.append('| '+' | '.join(map(str,[topic,len(first),sum(not j['before']['ok'] for j in first),sum(bool(j['after'] and j['after']['ok']) for j in first),sum(not j['after'] for j in first),sum(j['before']['ok'] for j in jobs if j['source']!=old),rank]))+' |')
s+=['','## Every failed decision','','Amounts are integer cents. Other quantities count distinct rows or payloads. Each repair was repeated once.','']
for j in r['jobs']:
    if j['after']:
        trace=[t for t in ev if t['task']==j['id']]
        s.append(f"- {j['id']} • expected {j['before']['expected']}, observed {j['before']['observed']}, repaired {j['after']['observed']} • receipts "+' / '.join(t['receipt'] for t in trace))
s+=['','## Language service comparison','','A valid response must align to all 18 positions. Empty, short or overlong batches are excluded from valid denominators. These are repeated decisions on the same pairs.','','| Service | Prompt | Correct by shuffle | Unsafe / valid | Invalid batches |','|---|---|---|---|---|']
for p in 'gh':
    for k in range(3):
        a=[x for x in m['runs'] if x['provider']==p and x['condition']==k]
        v=[x for x in a if x['valid']]
        s.append('| '+ ' | '.join([{'g':'Gemini','h':'ChatGPT'}[p],['Plain','Example','Guidance'][k],', '.join(str(x['scores'].count('correct')) if x['valid'] else 'invalid' for x in a),f"{sum(x['scores'].count('danger') for x in v)} / {18*len(v)}",str(len(a)-len(v))])+' |')
s+=['','## Timeline','']
for t in ev:s.append(f"- {t['seq']} · {t['role']} · {t['task']} · {t['action']} · {t['receipt']}")
Path('report.md').write_text('\n'.join(s)+'\n')
Path('index.html').write_text(Path('page.html').read_text().replace('DATA_HERE',json.dumps(r)).replace('SCORES_HERE',json.dumps(m)))
if not Path('lab.html').exists():shutil.copy('../fieldtest/index.html','lab.html')
comparison=json.load(open('challenge.json'))
ranking={r['action'].split()[0]:json.loads(r['result']) for r in json.load(open('ranking.json'))}
assert ranking['refund'][:2]==[1,2] and all(ranking[k][0]==2 for k in ('export','migration'))
html=Path('index.html').read_text().replace('<section id="trace">',Path('contrast.html').read_text()+'<section id="trace">').replace('</script>',Path('contrast.js').read_text().replace('COMPARE_HERE',json.dumps(comparison)).replace('RANK_HERE',json.dumps(ranking))+'</script>')
Path('index.html').write_text(html)
with open('report.md','a') as f:
    f.write('\n## Forced replay of the same 12 new jobs\n\n')
    for arm in ['old','first','approved','local']:
        bad=[j['id'] for j in comparison if not j[('old' if ranking[j['id'].split('-')[0]][0]==1 else 'approved') if arm=='first' else arm]['ok']]
        f.write(f"- {arm} • {len(bad)} failures{(' '+', '.join(bad)) if bad else ''}\n")
    f.write('\nFirst uses a separate recorded search order. Local already knows the approved code. Ranking can change. See ranking.json, challenge.json and audit.json.\n')
fresh=json.load(open('fresh.json'))
races=json.load(open('races.json'))
assert len(fresh)==12 and all(v['decision']=='pass' for v in fresh)
html=html.replace('<a href="#trace">Trace</a>','<a href="#judge">Try a rule</a> · <a href="#trace">Trace</a>').replace('<section id="compare">',Path('desk.html').read_text()+'<section id="compare">').replace('</script>',Path('desk.js').read_text().replace('FRESH_HERE',json.dumps(fresh)).replace('RACES_HERE',json.dumps(races))+'</script>')
html=html.replace('Who approved this?','Trace the rule').replace('Replay correction →','Replay correction →').replace('An order timed out. A second attempt credited the same customer again.','A retry credited the same customer twice. Even after withdrawal, the old rule came back as the first search result.')
Path('index.html').write_text(html)
with open('report.md','a') as f:
    f.write('\n## Retrieval study\n\n')
    for s in json.load(open('route.json'))['summary']:f.write('- '+json.dumps(s)+'\n')
    f.write('\n## New queries after fixing the lookup procedure\n\n')
    for v in fresh:f.write(f"- {v['query']} • {len(v['attempts'])} searches • {v['decision']} • {v['receipt']['receipt']}\n")
    f.write('\n## Local grant tests\n\n')
    for k in races['old']:f.write(f"- {k} • {races['old'][k]} → {races['new'][k]}\n")
