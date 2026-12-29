b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
starts=[]
for o in range(0,len(b)-0x40):
    if b[o+0x16:o+0x1b]==b'dummy' and b[o+0x29:o+0x2e]==b'dummy': starts.append(o)
for i in range(len(starts)-1):
    gap=starts[i+1]-starts[i]
    if gap>300:
        for j in [i,i+1]:
            s=starts[j]
            print('idx',j,hex(s),repr(b[s:s+11].split(b'\0')[0].decode('big5','replace')),repr(b[s+0xb:s+0x16].split(b'\0')[0].decode('big5','replace')),'stats',list(b[s+0x92:s+0x96]))
        print('  gap',gap,hex(gap))
