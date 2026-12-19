"""Generate a human-readable report from saved decision traces."""
from check import ROOT,json
from collections import Counter
def get(name):return json.loads((ROOT/'evidence'/f'{name}.json').read_text())
d=get('run');rows=d['rows']+get('extra');phrases=get('stress')
def count(key):return Counter(x[key] for x in rows)
lines=['# Release audit','',f"{len(rows)} package versions, {sum(x['smoke']['passed'] for x in rows)} basic passes. Each decision covers only the named consumer behavior. No release was published.",'',
'|Method|Pass|Block|Review|','|---|---:|---:|---:|']
for title,c in [('Basic check only',Counter('PASS' if x['smoke']['passed'] else 'BLOCK' for x in rows)),('Token overlap + method gate',count('keywordDecision')),('Meko + method gate',count('decision')),('Direct check by package',Counter('PASS' if x['direct']['passed'] else 'BLOCK' for x in rows))]:
    lines.append(f"|{title}|{c['PASS']}|{c['BLOCK']}|{c['REVIEW']}|")
lines+=['','The direct check knows the package-to-test mapping. In this small set it matches the full workflow. The extra value measured below is method retrieval across different wording. These are authored tests, with no blind holdout.','','## Method selection','']
for k in ['meko','bm25']:
    lines.append(f"- {k.upper()} selected the intended method on {sum(x[k]==x['target'] for x in phrases[:24])}/24 related prompts and returned a method on {sum(x[k]!='none' for x in phrases[24:])}/6 unrelated prompts.")
lines+=['','The token overlap policy above and the BM25 wording test are different comparisons. The release runs use three fixed questions repeated across versions. A second input checks each decision after it has been recorded.','',
'## Decisions','']
for x in rows:
    a,b,c=x['trace']
    lines+=['### '+x['package']+' '+x['version']+' / '+c['result'],'',b['action'],'',
        'The basic check observed `'+json.dumps(x['smoke']['observed'])+'`. '+x['ranking'][0]['text'],
        '', 'Follow-up: `'+json.dumps(x['extra'])+'`. Second input: `'+json.dumps(x['oracle'])+'`.','',
        'Meko message receipts: '+', '.join('`'+t['receipt']+'`' for t in (a,b,c))+'.','']
(ROOT/'AUDIT.md').write_text('\n'.join(lines))
