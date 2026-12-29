import os, csv
p=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\officers_clip.txt'
rows=[line.split('\t') for line in open(p,encoding='utf-8').read().splitlines()]
hdr=rows[0]; data=[r for r in rows[1:] if r and r[0].strip()!='']
print('header n',len(hdr),hdr[:60])
print('data n',len(data),'first idx',data[0][0],'last idx',data[-1][0], 'col count range',sorted(set(len(r) for r in data)))
for i in list(range(0,3))+list(range(1905,1920))+list(range(2355,2370)):
    if i < len(data):
        r=data[i]
        print(i, r[0], r[1], 'sex',r[7], 'face',r[8], 'lp14C',r[10], 'blood',r[11], 'stats',r[18:22], 'tactic',r[22], 'growth',r[32])
