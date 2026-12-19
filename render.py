from pathlib import Path
import json
rows=json.load(open('trial/results.json'));logs=json.load(open('trial/traces.json'))
assert [v['posted'] for v in rows]==[0,1000,1000,2000]
assert json.loads(json.load(open('audit/ranking.json'))[0]['result'])[:2]==[1,2]
Path('index.html').write_text(Path('landing.tpl').read_text().replace('DATA_HERE',json.dumps(rows)).replace('LOGS_HERE',json.dumps(logs)))
