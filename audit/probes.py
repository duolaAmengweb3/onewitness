from engine import *
import collections
qs={
'refund':['How do I avoid crediting a refund twice?', 'Refund request retry after a timeout','What should a payment worker do if confirmation never arrives?', 'How do I handle duplicate credits?','Can I use a new key for every attempt?','Should a retry keep its original identifier?','Reconcile an uncertain refund','How do we recover a failed reimbursement?'],
'migration':['Keep customer codes intact during import','Two rows differ only in leading zeros','May I convert numeric identifiers to integers?', 'How should customer records be migrated?', 'Avoid merging distinct customers', 'Preserve the spelling of numeric codes', 'Which key belongs in a data migration?', 'Restore a dropped row after import'],
'export':['Preserve two names when exporting files','How should a booking archive handle two similar names?', 'What if a file already exists?', 'Should we write directly to the destination?', 'Keep the original payloads in an export', 'How do we verify a manifest?', 'Prevent normalization from overwriting data', 'Write both documents reliably']}
if __name__=='__main__':
    assert os.environ['MEKO_URL']=='http://127.0.0.1:17777/mcp'
    results=[]
    for topic,questions in qs.items():
        a=Agent('query-study','Find approved '+topic)
        rule={r['mid']:r for r in rows('select * from rules where topic=?',topic)}
        for q in questions:
            for tagged in (False,True):
                query=('OneWitness '+topic+' policy '+Path('tag').read_text().strip()+' ' if tagged else '')+q
                hits=a.op('knowledgebase_search',query=query,limit=25)['results']
                positions={}
                for i,h in enumerate(hits,1):
                    r=rule.get(h.get('metadata_filters',{}).get('memory_id'))
                    if r and r['text']==h['chunk_text'].strip():positions.setdefault(str(r['version']),i)
                record=dict(topic=topic,query=query,tagged=tagged,old=positions.get('1'),new=positions.get('2'))
                record['trace']=a.note(query,json.dumps(record))
                results.append(record)
        print(topic,len(results),flush=True)
    Path('probes.json').write_text(json.dumps(results,indent=2))
