"""Fresh natural requests. Only use the live retrieval and archived source bindings."""
from engine import *
questions={
'refund':['A webhook arrived twice for purchase 202. How many credits?', 'We lost the first response. Should I resend the reimbursement?', 'Which identifier survives a delayed payment callback?', 'My shopper sees two balance adjustments for the same operation.'],
'migration':['Keep both employee IDs 7 and 07 in the new CRM.', 'The join dropped users with padded account numbers.', 'Two clients share a numeric value but differ in spelling.', 'The CSV import silently coalesces padded product codes.'],
'export':['Archive two reservations whose labels look alike.', 'Why did one attachment disappear after a successful backup?', 'Does this output folder distinguish accented document names?', 'My report writer says success but one of the files is missing.']}
def resolve(a,topic,q,tag,catalog):
    tries=[]
    for query in [q,'OneWitness '+topic+' policy '+tag+' '+q]:
        hits=a.op('knowledgebase_search',query=query,limit=25)['results']
        tries.append([])
        for i,h in enumerate(hits,1):
            m=catalog.get(h.get('metadata_filters',{}).get('memory_id'))
            if not m or h['chunk_text'].strip()!=m['text']:continue
            tries[-1].append([i,m['version']])
            if not m['active']:continue
            card=a.read(m['hash'])
            if card['topic']==topic and card['revision']==m['version'] and card['action']==rules[topic][m['version']-1]:
                return (m['mid'],card['action']),tries
    return None,tries
def study():
    results=[]
    for topic,qs in questions.items():
        a=Agent('ow-fresh','Unseen query '+topic)
        catalog={r['mid']:r for r in rows('select * from rules where topic=?',topic)}
        for i,q in enumerate(qs):
            grant,tries=resolve(a,topic,q,Path('tag').read_text().strip(),catalog)
            suffix=str(i+82)
            x={'refund':dict(cents=875+i*9,attempts=3),'migration':dict(names=[suffix,'00'+suffix]),'export':dict(names=[suffix+'A.txt',suffix+'a.txt'])}[topic]
            result=dict(topic=topic,query=q,attempts=tries,input=x,decision='hold')
            if grant:
                with db:
                    db.execute('BEGIN IMMEDIATE');db.execute('savepoint holdout')
                    read=effect('holdout-'+topic+suffix,topic,x,*grant)
                    db.execute('rollback to holdout');db.execute('release holdout')
                result.update(decision='pass' if read['ok'] else 'failed',observed=read,source=grant[0])
            result['receipt']=a.note(q,json.dumps(result))
            results.append(result)
    Path('fresh.json').write_text(json.dumps(results,indent=2))
    print([(x['topic'],len(x['attempts']),x['decision']) for x in results])
if __name__=='__main__':study()
