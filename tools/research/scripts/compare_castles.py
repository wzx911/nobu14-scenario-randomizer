import os,opencc
d=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis'
b=open(os.path.join(d,'sceda19.raw.bin'),'rb').read()
cc=opencc.OpenCC('t2s')
# A/B
A=[];B=[]
for o in range(0x3cb7,0x3cb7+76*42,42): A.append(b[o:o+12].split(b'\0')[0].decode('big5'))
for o in range(0x4b7b,0x4b7b+236*42,42): B.append(b[o:o+12].split(b'\0')[0].decode('big5'))
rows=[line.split('\t') for line in open(os.path.join(d,'bases_clip.txt'),encoding='utf-8-sig').read().splitlines()]
bases=[r for r in rows[1:] if r and r[0].strip()!='']
byid={int(r[0]):r for r in bases}
by_name={r[1]:r for r in bases}
As=[cc.convert(x) for x in A]; Bs=[cc.convert(x) for x in B]
print('A count',len(A),'B',len(B))
print('editor id 0-75 count',sum(1 for i in byid if i<76))
print('editor id >=76 count',sum(1 for i in byid if i>=76))
# 主城按序号直接对
mismatch=[]; matched=[]
for i,name in enumerate(As):
    r=byid.get(i)
    if r and r[1]!=name: mismatch.append((i,name,r[1]))
    if r: matched.append((i,name,r[1]))
print('main ids present',len(matched),'mismatch',mismatch[:10])
print('main missing ids',[i for i in range(76) if i not in byid])
print('A19',As[19])
# 支城：找 editor id -90 对齐
print('branch list vs B offset90:')
ok=0; bad=[]; present=[]
for i,name in enumerate(Bs):
    rid=90+i; r=byid.get(rid)
    if r:
        present.append((rid,name,r[1]))
        if r[1]==name: ok+=1
        else: bad.append((rid,name,r[1]))
print('present',len(present),'ok',ok,'bad',bad[:10])
# 支城若按 76+i 对齐
ok2=0; present2=0
for i,name in enumerate(Bs):
    r=byid.get(76+i)
    if r:
        present2+=1
        if r[1]==name: ok2+=1
print('offset76 present',present2,'ok',ok2)
# 多出来的 editor id 名单不在 A/B 中
allnames=set(As)|set(Bs)
extra=[(i,r[1]) for i,r in byid.items() if r[1] not in allnames]
print('extra names',extra[:20],'count',len(extra))
print('A19 name',As[19])
