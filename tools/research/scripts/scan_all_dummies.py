b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
starts=[]
for o in range(0,len(b)-0x40):
    if b[o+0x16:o+0x1b]==b'dummy' and b[o+0x29:o+0x2e]==b'dummy':
        starts.append(o)
print('candidates',len(starts),'first',hex(starts[0]),'last',hex(starts[-1]))
from collections import Counter
gaps=[starts[i+1]-starts[i] for i in range(len(starts)-1)]
print(Counter(gaps).most_common(10))
print('last 10:')
for s in starts[-15:]:
    print(hex(s),repr(b[s:s+11].split(b'\0')[0].decode('big5','replace')),repr(b[s+0xb:s+0x16].split(b'\0')[0].decode('big5','replace')),list(b[s+0x92:s+0x96]))
print('beyond 0x46000', [hex(s) for s in starts if s>=0x46000][:20], 'count',sum(1 for s in starts if s>=0x46000))
