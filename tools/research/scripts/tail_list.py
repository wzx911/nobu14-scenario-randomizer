b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
starts=[]
for o in range(0,len(b)-0x40):
    if b[o+0x16:o+0x1b]==b'dummy' and b[o+0x29:o+0x2e]==b'dummy': starts.append(o)
idx={s:i for i,s in enumerate(starts)}
for i,s in enumerate(starts):
    if 0x44b00 <= s <= 0x46200:
        nm=b[s:s+11].split(b'\0')[0].decode('big5','replace'); gn=b[s+0xb:s+0x16].split(b'\0')[0].decode('big5','replace')
        print(i,hex(s),repr(nm),repr(gn),'stats',list(b[s+0x92:s+0x96]),'gapnext', (starts[i+1]-s) if i+1<len(starts) else None)
