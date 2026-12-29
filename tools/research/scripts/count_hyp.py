import struct
from collections import Counter
b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
rows=[line.split('\t') for line in open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\officers_clip.txt',encoding='utf-8-sig').read().splitlines()]
data=[r for r in rows[1:] if r and r[0].strip()!='']
starts=[]
for o in range(0,len(b)-0x40):
    if b[o+0x16:o+0x1b]==b'dummy' and b[o+0x29:o+0x2e]==b'dummy': starts.append(o)
i0=starts.index(0x26f21); seg=starts[i0:i0+1910]
ok=0; mism=[]
counts=Counter()
for n in range(1910):
    r=data[n]; s=seg[n]
    stats=bytes(int(x) for x in r[18:22])
    # observed shift
    shift=None
    for sh in range(0,10,2):
        if b[s+0x92+sh:s+0x96+sh]==stats: shift=sh; break
    # read possible counts at positions 0x62 and maybe others
    c62=struct.unpack_from('<I',b,s+0x62)[0]
    c60=struct.unpack_from('<I',b,s+0x60)[0]
    c5e=struct.unpack_from('<I',b,s+0x5e)[0]
    counts[(shift,c62 if c62<10 else 'big',c60 if c60<10 else 'big',c5e if c5e<10 else 'big')]+=1
    if shift is not None and c62*2==shift: ok+=1
    elif shift: mism.append((n,shift,c62,c60,c5e))
print('match count c62*2',ok,'of 1910; mismatch sample',mism[:20])
for k,v in counts.most_common(15): print(k,v)
