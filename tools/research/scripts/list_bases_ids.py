import os
d=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis'
rows=[line.split('\t') for line in open(os.path.join(d,'bases_clip.txt'),encoding='utf-8-sig').read().splitlines()]
bases=[r for r in rows[1:] if r and r[0].strip()!='']
print('total',len(bases))
ids=[int(r[0]) for r in bases]
print('minmax',min(ids),max(ids))
missing=[i for i in range(max(ids)+1) if i not in set(ids)]
print('missing count',len(missing)); print('missing',missing)
for r in bases: print(r[0],r[1],r[3],r[4],r[6])
