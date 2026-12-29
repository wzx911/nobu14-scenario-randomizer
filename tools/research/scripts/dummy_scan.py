b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
start=0x26f21; stride=0xCC
def ok(n):
    s=start+n*stride; rec=b[s:s+stride]
    return rec[0x16:0x1b]==b'dummy' and rec[0x29:0x2e]==b'dummy'
last=-1; bad=[]
for n in range(0,1000):
    if ok(n): last=n
    else: bad.append(n)
print('last ok',last,'first bad',bad[:10], 'num bad',len(bad))
# report around transition
for n in range(540,620):
    s=start+n*stride; rec=b[s:s+stride]
    print(n,hex(s),ok(n),repr(rec[0:11].split(b'\0')[0].decode('big5','replace')),repr(rec[11:22].split(b'\0')[0].decode('big5','replace')),repr(rec[0x16:0x1b]),repr(rec[0x29:0x2e]),'stats',list(rec[0x92:0x96]))
