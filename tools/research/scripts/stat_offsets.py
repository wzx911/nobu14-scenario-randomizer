from collections import Counter
b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
rows=[line.split('\t') for line in open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\officers_clip.txt',encoding='utf-8-sig').read().splitlines()]
data=[r for r in rows[1:] if r and r[0].strip()!='']
starts=[]
for o in range(0,len(b)-0x40):
    if b[o+0x16:o+0x1b]==b'dummy' and b[o+0x29:o+0x2e]==b'dummy': starts.append(o)
i0=starts.index(0x26f21)
seg=starts[i0:i0+1910]
offs=Counter(); bad=[]; recs=[]
for n in range(1910):
    r=data[n]; s=seg[n]; nxt=seg[n+1] if n+1<len(seg) else s+0xce
    stats=bytes(int(x) for x in r[18:22])
    pos=[]; st=s; lim=min(nxt, s+0x130)
    while True:
        p=b.find(stats,st,lim)
        if p<0: break
        pos.append(p-s); st=p+1
    recs.append((n,hex(s),nxt-s,pos, r[0], r[1], r[12],r[13],r[14],r[15], r[32]))
    if pos: offs[pos[0]]+=1
    else: bad.append((n,r[0],r[1],r[18:22]))
print('offset distribution',offs)
print('bad',len(bad),bad[:20])
# show rows with non-0x92 offsets
for rec in recs:
    if rec[3] and rec[3][0]!=0x92:
        print('SHIFT',rec[:4],'idx',rec[4],rec[5],'father',rec[6],'adopt',rec[7],'mother',rec[8],'spouse',rec[9],'growth',rec[10])
