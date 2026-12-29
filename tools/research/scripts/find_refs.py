import os, struct, collections, math, sys
d=os.path.dirname(__file__)
b=open(os.path.join(d,'unpacked_base.bin'),'rb').read()
def ent(x):
    c=collections.Counter(x); n=len(x)
    return -sum(v/n*math.log2(v/n) for v in c.values()) if n else 0
for off in range(0,len(b),0x10000):
    print(f'{off:06x} {ent(b[off:off+0x10000]):.2f}', end='  ')
    if (off//0x10000)%4==3: print()
print()
# find refs to RVA 0x1f9344 (string) in memory with base relocated and base preferred
for base in [0xa0000,0x400000]:
    addr=base+0x1f9344
    pat=struct.pack('<I',addr)
    pos=[]; st=0
    while True:
        p=b.find(pat,st)
        if p<0: break
        pos.append(p); st=p+1
    print('refs base',hex(base),'addr',hex(addr),'count',len(pos), [hex(p) for p in pos[:30]])
# find refs to 0x1f932c NOBU14...
for rva in [0x1f932c,0x1f9344]:
    for base in [0xa0000,0x400000]:
        pat=struct.pack('<I',base+rva)
        pos=[]; st=0
        while True:
            p=b.find(pat,st)
            if p<0: break
            pos.append(p); st=p+1
        print(hex(rva),hex(base),len(pos),[hex(p) for p in pos[:20]])
