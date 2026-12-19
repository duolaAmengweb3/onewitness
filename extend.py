from audit import *
base=json.loads((ROOT/'evidence/run.json').read_text())
seen={(x['package'],x['version']) for x in base['rows']}
if __name__=='__main__':
    todo=[(n,v) for n,v in matrix() if (n,v) not in seen]
    if len(todo)!=18:raise RuntimeError('Run sh extend.sh')
    rows=[]
    for n,v in todo:
        r=finish(capture(n,v,base['book']),base['book'])
        print(n,v,r['decision'],r['oracle']['passed'],flush=True)
        rows.append(r)
    write(ROOT/'evidence/extra.json',rows)
