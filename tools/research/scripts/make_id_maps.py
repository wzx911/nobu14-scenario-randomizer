import os,csv,collections,json
d=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis'
b=open(os.path.join(d,'sceda19.raw.bin'),'rb').read()
rows=[line.split('\t') for line in open(os.path.join(d,'officers_clip.txt'),encoding='utf-8-sig').read().splitlines()]
data=[r for r in rows[1:] if r and r[0].strip()!='']
allmap=list(csv.DictReader(open(os.path.join(d,'officer_all_offsets.csv'),encoding='utf-8-sig')))
recs=[(int(row['列表序号']),int(row['记录起始'],16),int(row['k'],16)) for row in allmap]
# tactic
t2i=collections.defaultdict(collections.Counter); i2t=collections.defaultdict(collections.Counter)
for (idx,s,k),r in zip(recs,data):
    tid=b[s+0x6A+k]
    t2i[r[22]][tid]+=1; i2t[tid][r[22]]+=1
print('tactics labels',len(t2i),'ids',len(i2t))
print('conflicts label multiple IDs',[(k,dict(v)) for k,v in t2i.items() if len(v)>1][:5])
print('conflicts id multiple labels',[(k,dict(v)) for k,v in i2t.items() if len(v)>1][:5])
# check byte offset if any data has k using CSV k byte shift
for tid in sorted(i2t): print(tid, i2t[tid].most_common(2))
# save json
out={'tactic':{str(k):v for k,v in sorted(i2t.items())},'growth':{}}
# growth
g2i=collections.defaultdict(collections.Counter); gi2g=collections.defaultdict(collections.Counter)
for (idx,s,k),r in zip(recs,data):
    gid=b[s+0x9A+k]; g2i[r[32]][gid]+=1; gi2g[gid][r[32]]+=1
out['growth']={str(k):v for k,v in sorted(gi2g.items())}
json.dump(out,open(os.path.join(d,'id_mappings.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('growth labels',len(g2i),'ids',len(gi2g),'conflicts',[(k,dict(v)) for k,v in g2i.items() if len(v)>1][:5])
# check extra bytes k vs lengths
for (idx,s,k),r in zip(recs,data):
    if k not in (0,2,4,6): print('unusual k',idx,k)
print('k count',collections.Counter(x[2] for x in recs))
