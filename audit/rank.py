from engine import *
tag=Path('tag').read_text().strip()
a=Agent('ow-rankcheck','Inspect live ranking')
saved=[]
for topic in rules:
    hits=a.op('knowledgebase_search',query='OneWitness '+topic+' policy '+tag,limit=25)['results']
    versions={r['mid']:r['version'] for r in rows('select * from rules where topic=?',topic)}
    order=[versions.get(x.get('metadata_filters',{}).get('memory_id')) for x in hits]
    print(topic,order[:5])
    saved.append(a.note(topic+' search order (null means other)',json.dumps(order)))
Path('ranking.json').write_text(json.dumps(saved,indent=2))
