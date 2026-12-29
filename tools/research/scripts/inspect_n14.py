import os, sys, re, struct, collections
p=os.path.join(os.path.dirname(__file__),'sceda19.orig.n14')
b=open(p,'rb').read()
print('len',len(b))
# dwords near start
for i in range(0,256,16):
    chunk=b[i:i+16]
    print(f'{i:08x}  {chunk.hex(" "):<48}  {"".join(chr(c) if 32<=c<127 else "." for c in chunk)}')
print('known title sjis decode:', b[31:80].decode('shift_jis','replace'))
# count zero bytes and frequency each byte
print('zero count', b.count(0), 'nulls positions first 100:', [i for i,c in enumerate(b[:500]) if c==0][:60])
# high entropy areas
import math
def entropy(x):
    if not x: return 0
    c=collections.Counter(x); n=len(x)
    return -sum(v/n*math.log2(v/n) for v in c.values())
for off in range(0,len(b),0x4000):
    print(f'{off:06x} {entropy(b[off:off+0x4000]):.2f}', end='  ')
    if (off//0x4000)%6==5: print()
print()
# UTF16 runs with Chinese/ascii
for enc,pat in [('utf-16le', rb'(?:[\x20-\x7e]\x00|[\x00-\xff][\x4e-\x9f]){2,}')]:
    pass
