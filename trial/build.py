from pathlib import Path
import json
d=json.load(open('results.json'));t=json.load(open('traces.json'))
assert len(t)==len(d)==4
for r,events in zip(d,t):
    a,b,c,e=[x['result'] for x in events]
    assert a['artifact']==b['artifact']==c['incident'] and c['artifact']==e['artifact']
    assert c['cents']==r['posted'] and e['delta']==r['delta'] and e['readback']==1000
assert len({x['receipt'] for group in t for x in group})==16
Path('index.html').write_text(Path('trial.tpl').read_text().replace('=DATA,logs=LOGS','= '+json.dumps(d)+',logs='+json.dumps(t)))
