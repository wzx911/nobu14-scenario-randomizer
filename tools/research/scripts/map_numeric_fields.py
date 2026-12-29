import os,struct,collections,csv
d=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis'
b=open(os.path.join(d,'sceda19.raw.bin'),'rb').read()
rows=[line.split('\t') for line in open(os.path.join(d,'officers_clip.txt'),encoding='utf-8-sig').read().splitlines()]
hdr=rows[0]; data=[r for r in rows[1:] if r and r[0].strip()!='']
allmap=list(csv.DictReader(open(os.path.join(d,'officer_all_offsets.csv'),encoding='utf-8-sig')))
recs=[(int(row['列表序号']),int(row['记录起始'],16),int(row['k'],16)) for row in allmap]
assert [x[0] for x in recs]==[int(r[0]) for r in data]
fields=[('血族',11),('顔',8),('合戦顔',9),('lp14C',10),('生年',25),('登场年',26),('没年',27),('仕官年',28),('相性',30),('創造力',31),('必要忠誠',42),('lp1F0_17',39),('lp1F0_18',40),('马印',48),('旗',49),('lp1E7',50),('lp12C',16),('lp134',17)]
for name,ci in fields:
    samples=[]
    for (idx,s,k),r in zip(recs,data):
        v=r[ci].strip()
        if not v: continue
        try: val=int(v)
        except: continue
        if val<0: continue
        samples.append((s,k,val))
    cands=collections.Counter()
    for s,k,val in samples[:80]:
        for w in (1,2,4):
            if val >= (1<<(8*w)): continue
            pat=val.to_bytes(w,'little')
            p=s
            while True:
                q=b.find(pat,p,s+0xd0+2*k)
                if q<0: break
                cands[(q-s,w)]+=1; p=q+1
    best=[]
    for (o,w),cnt in cands.most_common(12):
        for mode in ['fixed','shift']:
            hit=0; total=0
            for s,k,val in samples:
                if val >= (1<<(8*w)): continue
                off=o+(2*k if mode=='shift' else 0)
                if b[s+off:s+off+w]==val.to_bytes(w,'little'): hit+=1
                total+=1
            if total: best.append((hit,total,o,w,mode))
    best=sorted(best,reverse=True)[:5]
    print(name, 'samples',len(samples), best)
