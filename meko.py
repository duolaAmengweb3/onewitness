"""Small JSON/SSE MCP client for a dedicated Meko datapack."""
import json, os, urllib.request, itertools
from pathlib import Path
class Meko:
    def __init__(self,role):
        self.url=os.environ.get('MEKO_URL','https://mcp.mekodata.ai/mcp')
        token=os.getenv('MEKO_API_KEY') if self.url=='https://mcp.mekodata.ai/mcp' else None
        if self.url.startswith('http://127.0.0.1:'):
            token=(Path(os.environ['MEKO_HOME'])/'client.token').read_text().strip()
        if not token: raise ValueError('Configure MEKO_API_KEY for cloud or MEKO_HOME and loopback MEKO_URL for local')
        self.headers={'Authorization':'Bearer '+token,'Accept':'application/json, text/event-stream','Content-Type':'application/json'}
        self.ids=itertools.count(1)
        self.rpc('initialize',dict(protocolVersion='2025-03-26',capabilities={},clientInfo=dict(name='onewitness-'+role,version='1.0')))
        self.rpc('notifications/initialized',{},True)
    def rpc(self,method,params,notify=False):
        data=dict(jsonrpc='2.0',method=method,params=params)
        if not notify:data['id']=next(self.ids)
        with urllib.request.urlopen(urllib.request.Request(self.url,json.dumps(data).encode(),self.headers),timeout=45) as r:
            if r.headers.get('Mcp-Session-Id'): self.headers['Mcp-Session-Id']=r.headers['Mcp-Session-Id']
            if notify:return
            if 'event-stream' in r.headers.get('Content-Type',''):
                x=next(json.loads(l[5:]) for l in r if l.startswith(b'data:'))
            else:x=json.load(r)
        if 'error' in x:raise RuntimeError(x['error'])
        return x['result']
    def call(self,name,**args):
        r=self.rpc('tools/call',dict(name=name,arguments=args))
        s=r['content'][0]['text']
        if r.get('isError'):raise RuntimeError(s[:240])
        try:return json.loads(s)
        except ValueError:return s
