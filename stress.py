"""Frozen, authored query variants. Not independent releases or blind labels."""
from audit import *
import math,collections
GROUPS={
'switch':['How does a CLI boolean flag reach the callback?','Verify that typing -h sets the parsed value to true.','A command succeeds but ignores an explicitly supplied option.','Passing --verbose should toggle the value my function gets.','Can a short switch silently arrive as False?','What proves the argument parser respects a presence-only option?','Shell reported success even though verbose mode stayed off.','Check whether the handler receives a boolean from the command line.'],
'capture':['Inspect exported transcript after console capture.','My recorded text disappears in HTML after redirecting standard output.','Will the print buffer reach the saved report?','A terminal recording is empty after leaving a capture block.','Audit text export while intercepting the console stream.','The terminal can show a line but my saved document is blank.','Our report drops lines produced inside the output context manager.','Recover messages printed while recording was redirected.'],
'legacy':['Support old year and letter release identifiers in version constraints.','Does the requirement reader accept pytz >= 2011k?','A dependency string includes a calendar year ending with a letter.','Can I load historical metadata that predates modern version rules?','Check an old timezone pin with a nonnumeric suffix.','A package requirement no longer parses the date-like release.','Will a 2014g constraint survive this upgrade?','Older distribution labels mix digits and letters.'],
'none':['How do I restore a deleted invoice?','What is the latency of this web endpoint?','Which license applies to exported photos?','Should our callback refund an order?','Does this package run on an ARM laptop?','Is the terminal connected to the internet?']}
def bm(q):
    tokens=lambda s:re.findall('[a-z0-9]+',s.lower())
    docs={k:tokens(s) for k,s in lessons.items()}
    avg=sum(map(len,docs.values()))/len(docs)
    def score(doc):
        v=0
        for word in set(tokens(q)):
            f=doc.count(word)
            count=sum(word in d for d in docs.values())
            v+=math.log(1+(len(docs)-count+.5)/(count+.5))*f*2.5/(f+1.5*(.25+.75*len(doc)/avg))
        return v
    best=max(docs,key=lambda k:score(docs[k]))
    return best if score(docs[best]) else 'none'
if __name__=='__main__':
    book=json.loads((ROOT/'evidence/run.json').read_text())['book']
    a=Agent('challenger','30 wording and irrelevant controls')
    rows=[]
    for target,group in GROUPS.items():
        for q in group:
            try:top=rank(a,book,q)[0]['method']
            except RuntimeError as err:
                if not str(err).startswith('No verified lesson'):raise
                top='none'
            rows.append(dict(query=q,target=target,meko=top,bm25=bm(q)))
    for k in ('meko','bm25'):
        print(k,sum(x[k]==x['target'] for x in rows[:24]),'of 24',sum(x[k]!='none' for x in rows[24:]),'of 6 unrelated returned a hit')
    write(ROOT/'evidence/stress.json',rows)
