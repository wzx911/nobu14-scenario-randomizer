import os
from collections import Counter
b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
starts=[]
for o in range(0,len(b)-0x40):
    if b[o+0x16:o+0x1b]==b'dummy' and b[o+0x29:o+0x2e]==b'dummy': starts.append(o)
i0=starts.index(0x26f21); i1=starts.index(0x86177)
seg=starts[i0:i1+1]
print('officer record count',len(seg),'first',hex(seg[0]),'last',hex(seg[-1]))
print('span',hex(seg[-1]-seg[0]),'gap counts',Counter(seg[i+1]-seg[i] for i in range(len(seg)-1)))
print('before first', [hex(x) for x in starts[i0-3:i0+2]])
print('after last', [hex(x) for x in starts[i1-1:i1+3]])
# rows in clipboard
p=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\officers_clip.txt'
if os.path.exists(p):
    lines=open(p,encoding='utf-8').read().splitlines()
    print('officer clipboard lines',len(lines),'header cols',len(lines[0].split('	')),'first row cols',len(lines[1].split('	')) if len(lines)>1 else 0)
    print('last line idx',lines[-2].split('	')[:3] if len(lines)>1 else None)
