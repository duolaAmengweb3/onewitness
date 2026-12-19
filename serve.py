from http.server import BaseHTTPRequestHandler,HTTPServer
from check import *
rows=json.loads((ROOT/'evidence/run.json').read_text())['rows']+json.loads((ROOT/'evidence/extra.json').read_text())
class Handler(BaseHTTPRequestHandler):
    def send(self,b,typ):
        self.send_response(200)
        self.send_header('Content-Type',typ)
        self.send_header('Content-Length',str(len(b)))
        self.send_header('Cache-Control','no-store')
        self.end_headers();self.wfile.write(b)
    def do_GET(self):
        if self.path!='/':return self.send_error(404)
        self.send((ROOT/'index.html').read_bytes(),'text/html; charset=utf-8')
    def do_POST(self):
        if self.headers.get('Origin')!='http://127.0.0.1:8741' or self.headers['Host']!='127.0.0.1:8741':return self.send_error(403)
        if self.path not in ['/run/'+str(i) for i in range(len(rows))]:return self.send_error(404)
        r=rows[int(self.path.split('/')[-1])]
        n,v=r['package'],r['version']
        try:
            checks={k:run(n,v,t) for k,t in [('smoke','smoke'),('extra',CASES[n][0]),('oracle','oracle')]}
            if n=='click':
                from audit import publish
                checks['followup']=publish(v)
        except Exception:return self.send_error(500)
        self.send(json.dumps(checks).encode(),'application/json')
if __name__=='__main__':HTTPServer(('127.0.0.1',8741),Handler).serve_forever()
