import os,struct
d=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis'
b=open(os.path.join(d,'sceda19.raw.bin'),'rb').read()
# 扫描 +13 处 dummy 的候选，不限范围
cands=[]
for o in range(0,len(b)-0x40):
    if b[o+13:o+18]==b'dummy':
        raw=b[o:o+12].split(b'\0')[0]
        try: name=raw.decode('big5')
        except: name=raw.decode('big5','replace')
        cands.append((o,name))
print('total candidates',len(cands))
# 聚类：相邻候选距离 42
clusters=[]; cur=[]
for o,n in cands:
    if cur and o-cur[-1][0]>42: clusters.append(cur); cur=[]
    cur.append((o,n))
if cur: clusters.append(cur)
for cl in clusters:
    print('cluster',hex(cl[0][0]),hex(cl[-1][0]),'n',len(cl),'gaps',set(cl[i+1][0]-cl[i][0] for i in range(len(cl)-1)),'first',cl[:3],'last',cl[-3:])
# 导出据点列表
base_rows=[line.split('\t') for line in open(os.path.join(d,'bases_clip.txt'),encoding='utf-8-sig').read().splitlines()]
bases=[r for r in base_rows[1:] if r and r[0].strip()!='']
bnames=set(r[1] for r in bases)
# 用简体/繁体转换？先按原名精确找
for label,cl in [('A',clusters[0]),('B',clusters[1] if len(clusters)>1 else [])]:
    names=[n for o,n in cl]
    exact=sum(1 for n in names if n in bnames)
    print(label,'names',len(names),'exact match base names',exact, 'nonempty',sum(1 for n in names if n.strip()))
print('cluster0 names after 70:')
for o,n in clusters[0][70:]: print(hex(o),repr(n))
