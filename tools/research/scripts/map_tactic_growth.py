import os,csv,collections
d=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis'
b=open(os.path.join(d,'sceda19.raw.bin'),'rb').read()
rows=[line.split('\t') for line in open(os.path.join(d,'officers_clip.txt'),encoding='utf-8-sig').read().splitlines()]
data=[r for r in rows[1:] if r and r[0].strip()!='']
allmap=list(csv.DictReader(open(os.path.join(d,'officer_all_offsets.csv'),encoding='utf-8-sig')))
recs=[(int(row['列表序号']),int(row['记录起始'],16),int(row['k'],16)) for row in allmap]
# 成长类型一致性
label2id=collections.defaultdict(collections.Counter); id2label=collections.defaultdict(collections.Counter)
for (idx,s,k),r in zip(recs,data):
    growth_id=b[s+0x9A+k]
    label2id[r[32]][growth_id]+=1
    id2label[growth_id][r[32]]+=1
print('成长类型标签数',len(label2id),'ID数',len(id2label))
conf=[(lab,c) for lab,c in label2id.items() if len(c)>1]
print('标签对应多个ID的冲突',len(conf),conf[:10])
print('id->label:')
for i in sorted(id2label): print(i,id2label[i].most_common(3))
# 寻找战法字段：对每个偏移/宽度/是否随k移位，做 值->标签纯度
tactic_labels=[r[22] for r in data]
best=[]
for width in [1,2]:
    for shiftmode in [0,1]:
        for off in range(0x30,0xd0):
            # 计算 total purity
            groups=collections.defaultdict(collections.Counter)
            ok=0
            for (idx,s,k),lab in zip(recs,tactic_labels):
                o=off+(k if shiftmode else 0)
                if s+o+width>len(b): continue
                v=int.from_bytes(b[s+o:s+o+width],'little')
                groups[v][lab]+=1; ok+=1
            # purity score = sum max counts / total, but penalize groups with only 1 row? require groups>=2 and id->label unique
            total=sum(sum(c.values()) for c in groups.values())
            correct=sum(c.most_common(1)[0][1] for c in groups.values())
            # unique label per id, and distinct labels count
            if total<len(data)*0.9: continue
            # adjusted: count groups where purity=1 and group size>=2, plus rows covered
            pure_groups=sum(1 for c in groups.values() if len(c)==1)
            best.append((correct/total, pure_groups, len(groups), off, width, shiftmode, tuple((v,groups[v].most_common(2)) for v in sorted(groups)[:6])))
best=sorted(best,reverse=True)[:15]
for x in best[:10]: print('tactic candidate',x[:6])
# also list tactic label count
print('tactics',len(set(tactic_labels)))
