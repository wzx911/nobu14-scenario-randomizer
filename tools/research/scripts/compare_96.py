b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
rows=[line.split('\t') for line in open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\officers_clip.txt',encoding='utf-8-sig').read().splitlines()]
data=[r for r in rows[1:] if r and r[0].strip()!='']
print('data idx 90-100:')
for r in data[90:101]: print(r[0],r[1],r[8],r[10],r[18:22],r[32])
start=0x26f21
# compute candidate starts
starts=[]
for o in range(0,len(b)-0x40):
    if b[o+0x16:o+0x1b]==b'dummy' and b[o+0x29:o+0x2e]==b'dummy': starts.append(o)
i0=starts.index(0x26f21)
for n in range(90,101):
    s=starts[i0+n]
    print('raw',n,hex(s),b[s:s+11].split(b'\0')[0].decode('big5','replace'),list(b[s+0x92:s+0x96]),'u16s',[hex(__import__('struct').unpack_from('<H',b,s+o)[0]) for o in (0x84,0x86,0x88,0x8a,0x8c)])
