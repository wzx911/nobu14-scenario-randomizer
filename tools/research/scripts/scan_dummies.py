b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
starts=[]
for o in range(0x26000,0x46000):
    if b[o+0x16:o+0x1b]==b'dummy' and b[o+0x29:o+0x2e]==b'dummy':
        starts.append(o)
print('candidates',len(starts))
# group consecutive if false positives? print gaps
print('first', [hex(x) for x in starts[:10]])
gaps=[starts[i+1]-starts[i] for i in range(len(starts)-1)]
from collections import Counter
print('gap freq',Counter(gaps).most_common(20))
# show gaps != 0xCC
for i,g in enumerate(gaps):
    if g!=0xCC:
        print('gap',hex(g),'between',i,hex(starts[i]),'and',i+1,hex(starts[i+1]), 'names',repr(b[starts[i]:starts[i]+11].split(b'\0')[0].decode('big5','replace')), repr(b[starts[i+1]:starts[i+1]+11].split(b'\0')[0].decode('big5','replace')))
