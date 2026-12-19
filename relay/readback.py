"""Re-read original Meko messages in a separate MCP connection. Export only public fields."""
from run import *
from meko import Meko
m=Meko('recheck')
records=[]
for file in ('run.json','matrix.json','resume.json'):
    data=json.loads(Path(file).read_text())
    if file=='run.json':items=data['rules']+data['rows']
    elif file=='matrix.json':items=[data[s][k] for s in ('queued','fresh') for k in ('local','sql','meko')]
    else:items=data
    for entry in items:
        role=entry.get('worker') or (entry['card']['author'] if file=='run.json' else 'reader-'+entry['action'].split()[-1] if file=='matrix.json' else 'recovery-'+str(entry['job']%8))
        y=m.call('conversation_get',agent_id='onewitness-'+role,conversation_id=entry['session'],include_messages=True)
        msg=next(v for v in y['messages'] if v['message_id']==entry['receipt'])
        assert msg['input']==entry['action'] and msg['output']==entry['result']
        records.append({k:msg[k] for k in ['conversation_id','message_id','input','output','created_at']})
Path('messages.json').write_text(dump(records,indent=2))
