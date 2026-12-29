b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
start=0x26f21; stride=0xCC
def dec(x):
    return x.split(b'\0')[0].decode('big5','replace')
for n in range(0,40):
    s=start+n*stride
    rec=b[s:s+stride]
    print(n,hex(s),repr(dec(rec[0:11])),repr(dec(rec[11:22])),'stats',list(rec[0x92:0x96]),'num14c?',rec[0x84:0x92].hex())
print('--- late ---')
for n in list(range(800,820))+list(range(1200,1220))+list(range(1500,1520)):
    s=start+n*stride
    if s+stride>len(b): print(n,'past end'); break
    rec=b[s:s+stride]
    print(n,hex(s),repr(dec(rec[0:11])),repr(dec(rec[11:22])),'stats',list(rec[0x92:0x96]),'tail',rec[-4:].hex())
