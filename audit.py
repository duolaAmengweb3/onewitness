"""OneWitness: use a remembered method, never a remembered verdict."""
from check import ROOT,CASES,matrix,run
from meko import Meko
import json,re,time,base64,hashlib,sys,os,uuid,subprocess
from pathlib import Path
from datetime import datetime,timezone
lessons={
 'switch':'CLI boolean options: inspect the parsed callback argument with an explicit switch, not just a successful process.',
 'capture':'Terminal recorder: capture printed text in a buffer and inspect the exported transcript after leaving the capture block.',
 'legacy':'Dependency reader: preserve support for old year and letter release identifiers in version constraints.',
 'color':'Shell command output: verify ANSI colors when the output device is a terminal.',
 'default':'Confirm the CLI default user name with no arguments.',
 'version':'Check that a normal numeric library version sorts before the next major version.'}
questions={
 'click':'Does passing a command line flag actually change the boolean received by the handler?',
 'rich':'Will text redirected during console capture survive in an exported recording?',
 'packaging':'Can the requirement parser still read historical timezone dependencies with alphabetic suffixes?'}
state=ROOT/'.state'
state.mkdir(exist_ok=True)
def write(path,obj):
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
    tmp.replace(path)
def digest(b):return hashlib.sha256(b).hexdigest()
class Agent:
    def __init__(self,role,label):
        self.m=Meko(role)
        self.args={'agent_id':'onewitness-'+role}
        if os.getenv('MEKO_DATAPACK_ID'):self.args['datapack_id']=os.environ['MEKO_DATAPACK_ID']
        self.args['conversation_id']=self.op('conversation_create',title='OneWitness / '+label)['id']
    def op(self,tool,**kw):
        r=self.m.call(tool,**self.args,**kw)
        if isinstance(r,dict) and r.get('error'):raise RuntimeError(str(r)[:240])
        return r
    def note(self,q,answer):
        mid=self.op('conversation_add_message',input=q,output=answer)['message_id']
        for _ in range(10):
            logs=self.op('conversation_get',include_messages=True)['messages']
            if any(x['message_id']==mid and x['output']==answer for x in logs):
                return dict(session=self.args['conversation_id'],receipt=mid,action=q,result=answer)
            time.sleep(.25)
        raise ValueError('Unconfirmed Meko message')
    def put(self,key,data):
        raw=json.dumps(data,sort_keys=True).encode()
        h=self.op('artifact_put',filename=key+'.json',content_base64=base64.b64encode(raw).decode(),content_type='application/json')['content_hash']
        if h!=digest(raw):raise ValueError('Wrong artifact')
        return h
    def read(self,h):
        b=base64.b64decode(self.op('artifact_get',content_hash=h)['content_base64'])
        if digest(b)!=h:raise ValueError('Corrupt artifact')
        return json.loads(b)
def seed(tag):
    a=Agent('librarian','publish tested methods')
    ids={}
    for k,s in lessons.items():
        mid=a.op('memory_add',text=f'{tag} [{k}] {s}')['results'][0]['id']
        r=a.op('memory_promote',memory_ids=[mid])
        if mid not in r['inserted_ids']+r['updated_ids']:raise ValueError(r)
        ids[mid]=k
    return {'tag':tag,'ids':ids,'trace':a.note('Publish methods without verdicts',json.dumps(ids))}
def rank(agent,book,q):
    hits=agent.op('knowledgebase_search',query=q,limit=25)['results']
    keep=[]
    for hit in hits:
        mid=hit.get('metadata_filters',{}).get('memory_id')
        if mid in book['ids']:
            key=book['ids'][mid]
            if hit['chunk_text'].strip()!=f"{book['tag']} [{key}] {lessons[key]}":continue
            keep.append(dict(method=key,source=mid,score=hit.get('rerank_score'),text=lessons[key]))
    if not keep:raise RuntimeError('No verified lesson returned. Retry after indexing.')
    return keep
def lexical(q):
    words=lambda s:set(re.findall('[a-z]+',s.lower()))-set('a the to by is with an in after of for'.split())
    return max(lessons,key=lambda k:len(words(q)&words(lessons[k])))
def decision(selected,action,smoke,extra):
    if not smoke['passed']:return 'BLOCK'
    if selected!=action or not extra or extra['test']!=action:return 'REVIEW'
    return 'PASS' if extra['passed'] else 'BLOCK'
def publish(v):
    raw=subprocess.check_output([sys.executable,'-S',str(ROOT/'publish.py')],env={**os.environ,'PYTHONPATH':str(ROOT/'.deps'/('click-'+v))},timeout=10)
    return json.loads(raw)
def capture(n,v,book):
    key=n+'-'+v
    a=Agent('observer',key+' observe')
    smoke=run(n,v,'smoke')
    h=a.put(key,dict(package=n,version=v,smoke=smoke))
    receipt=a.note('Store only measured behavior for '+key,h)
    return dict(name=n,version=v,artifact=h,trace=receipt)
def finish(c,book):
    n,v,h=c['name'],c['version'],c['artifact']
    q=questions[n];key=n+'-'+v
    b=Agent('tester',key+' inspect')
    record=b.read(h)
    if (n,v)!=(record['package'],record['version']):raise ValueError('Stale proof')
    hits=rank(b,book,q)
    method=hits[0]['method'];action=CASES[n][0]
    extra=run(n,v,method) if method==action else None
    outcome=dict(parent=h,method=method,extra=extra,source=hits[0]['source'])
    proof=b.put(key+'-check',outcome)
    test=b.note(q,json.dumps(outcome))
    a=Agent('reviewer',key+' decide')
    receipt=a.read(proof)
    if receipt['parent']!=h:raise ValueError('Wrong parent')
    result=decision(receipt['method'],action,record['smoke'],receipt['extra'])
    final=a.note('Review '+key+' against '+proof,result)
    # The validation branch runs only AFTER sealing the decision.
    oracle=run(n,v,'oracle')
    direct=extra or run(n,v,action)
    return dict(**record,question=q,ranking=hits,extra=extra,direct=direct,oracle=oracle,
        artifact=h,proof=proof,trace=[c['trace'],test,final],decision=result,
        keyword=lexical(q),keywordDecision=decision(lexical(q),action,record['smoke'],direct),
        followup=publish(v) if n=='click' else None)
def main():
    cp=state/'checkpoint.json'
    if '--resume' in sys.argv:
        x=json.loads(cp.read_text())
    else:
        if cp.exists():raise RuntimeError('Resume unfinished audit with --resume')
        x=dict(book=seed('ow'+uuid.uuid4().hex[:8]),rows=[],pending=None,started=datetime.now(timezone.utc).isoformat())
        write(cp,x)
    specs=(ROOT/'prepare.sh').read_text().split('for spec in ')[1].split(';')[0].split()
    pilot={(spec.split(':')[0],v) for spec in specs for v in spec.split(':')[1:]}
    if len(pilot.intersection(matrix()))!=12:raise RuntimeError('Run sh prepare.sh first')
    for n,v in sorted(pilot):
        if any(z['package']==n and z['version']==v for z in x['rows']):continue
        if not x['pending']:
            x['pending']=capture(n,v,x['book'])
            write(cp,x)
            if '--interrupt' in sys.argv:print('Stopped after durable observation:',n,v); return
        c=x['pending']
        if (n,v)!=(c['name'],c['version']):raise RuntimeError('Different matrix')
        row=finish(c,x['book'])
        row['resumed']='--resume' in sys.argv and not x.get('resumeAt')
        if row['resumed']:x['resumeAt']=c['artifact']
        print(n,v,row['ranking'][0]['method'],row['decision'],row['keywordDecision'],flush=True)
        x['rows'].append(row); x['pending']=None; write(cp,x)
    x['engine']='Meko local' if os.getenv('MEKO_URL','').startswith('http://127.') else 'Meko Cloud'
    write(ROOT/'evidence/run.json',x)
    cp.unlink()
if __name__=='__main__':main()
