from check import ROOT
import json
d={name:json.loads((ROOT/f'evidence/{name}.json').read_text()) for name in ['cloud','run','stress']}
d['run']['rows']+=json.loads((ROOT/'evidence/extra.json').read_text())
assert len(d['run']['rows'])==30
(ROOT/'index.html').write_text((ROOT/'page.html').read_text().replace('/*DATA*/',json.dumps(d).replace('</','<\\/')))
