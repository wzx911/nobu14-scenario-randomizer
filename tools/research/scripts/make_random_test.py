import os,csv,json,random,sys,collections
d=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis'
sys.path.insert(0,d)
from lwc import lwc_encode
orig=open(os.path.join(d,'sceda19.orig.n14'),'rb').read()
raw=bytearray(open(os.path.join(d,'sceda19.raw.bin'),'rb').read())
officers=list(csv.DictReader(open(os.path.join(d,'officer_all_offsets.csv'),encoding='utf-8-sig')))
maps=json.load(open(os.path.join(d,'id_mappings.json'),encoding='utf-8'))
tnames={int(k):max(v.items(),key=lambda x:x[1])[0] for k,v in maps['tactic'].items()}
gnames={int(k):max(v.items(),key=lambda x:x[1])[0] for k,v in maps['growth'].items()}
# save clean mapping for reuse
json.dump({'tactic':tnames,'growth':gnames},open(os.path.join(d,'id_labels_clean.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('clean maps saved; tactics',len(tnames),'growth',len(gnames))
seed=12345
rng=random.Random(seed)
idx_tactic=[]; idx_growth=[]; idx_stats=[[],[],[],[]]
for row in officers:
    s=int(row['记录起始'],16); k=int(row['k'],16)
    for j in range(4): idx_stats[j].append(s+0x92+k+j)
    idx_tactic.append(s+0x6A+k); idx_growth.append(s+0x9A+k)
for j in range(4):
    vals=[raw[p] for p in idx_stats[j]]; rng.shuffle(vals)
    for p,v in zip(idx_stats[j],vals): raw[p]=v
vals=[raw[p] for p in idx_tactic]; rng.shuffle(vals)
for p,v in zip(idx_tactic,vals): raw[p]=v
vals=[raw[p] for p in idx_growth]; rng.shuffle(vals)
for p,v in zip(idx_growth,vals): raw[p]=v
lwc=lwc_encode(bytes(raw))
test=orig[:0x4CE]+lwc
outpath=os.path.join(d,'sceda19_random_test.n14')
open(outpath,'wb').write(test)
expected=[]
for row in officers:
    s=int(row['记录起始'],16); k=int(row['k'],16)
    tid=raw[s+0x6A+k]; gid=raw[s+0x9A+k]
    expected.append({'idx':row['列表序号'],'name':row['名称'],
        'stats':[raw[s+0x92+k+j] for j in range(4)],
        'tactic_id':tid,'tactic':tnames[tid],
        'growth_id':gid,'growth':gnames[gid]})
json.dump(expected,open(os.path.join(d,'expected_random_test.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('wrote',outpath,'size',len(test),'lwc',len(lwc),'seed',seed)
