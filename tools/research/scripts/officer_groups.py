import os
d=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis'
rows=[line.split('\t') for line in open(os.path.join(d,'officers_clip.txt'),encoding='utf-8-sig').read().splitlines()]
data=[r for r in rows[1:] if r and r[0].strip()!='']
# 按序号连续性分组
groups=[]; cur=[data[0]]
for r in data[1:]:
    if int(r[0])!=int(cur[-1][0])+1: groups.append(cur); cur=[r]
    else: cur.append(r)
groups.append(cur)
for gi,g in enumerate(groups):
    print('group',gi,'rows',len(g),'idx',g[0][0],'-',g[-1][0],'first names',[r[1] for r in g[:6]],'last names',[r[1] for r in g[-3:]])
