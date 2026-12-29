import os,json,collections
d=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis'
rows=[line.split('\t') for line in open(os.path.join(d,'random_clip.txt'),encoding='utf-8-sig').read().splitlines()]
data=[r for r in rows[1:] if r and r[0].strip()!='']
exp=json.load(open(os.path.join(d,'expected_random_test.json'),encoding='utf-8'))
print('rows',len(data),'expected',len(exp))
bad=[]; check=collections.Counter()
for r,e in zip(data,exp):
    if int(r[0])!=int(e['idx']): bad.append(('idx',r[0],e['idx']))
    vals=[int(x) for x in r[18:22]]
    if vals!=e['stats']: bad.append(('stats',r[0],vals,e['stats']))
    if r[22]!=e['tactic']: bad.append(('tactic',r[0],r[22],e['tactic'],e['tactic_id']))
    if r[32]!=e['growth']: bad.append(('growth',r[0],r[32],e['growth'],e['growth_id']))
    check['rows']+=1
print('bad',len(bad),bad[:10])
print('checked',check)
# diff other columns vs original export to make sure only intended columns changed
orig_rows=[line.split('\t') for line in open(os.path.join(d,'officers_clip.txt'),encoding='utf-8-sig').read().splitlines()]
orig=[r for r in orig_rows[1:] if r and r[0].strip()!='']
diffcols=collections.Counter(); examples={}
for i,(a,b) in enumerate(zip(orig,data)):
    for ci,(x,y) in enumerate(zip(a,b)):
        if x!=y:
            diffcols[ci]+=1
            examples.setdefault(ci,(i,orig_rows[0][ci],x,y))
print('diff columns',[(ci,n,orig_rows[0][ci]) for ci,n in diffcols.items()])
for ci,ex in examples.items(): print('ex',ci,ex)
