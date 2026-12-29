b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
start=0x26f21; stride=0xCC
def valid_name(x):
    x=x.split(b'\0')[0]
    if not x: return True
    try: s=x.decode('big5')
    except: return False
    return all(ord(c)>=0x20 for c in s)
lastvalid=0
for n in range(0,1100):
    s=start+n*stride
    if s+stride>len(b): break
    rec=b[s:s+stride]
    # print representative around transitions
    if n>=480 and n<=760 and (n%10==0):
        print(n,hex(s),repr(rec[0:11].split(b'\0')[0].decode('big5','replace')),repr(rec[11:22].split(b'\0')[0].decode('big5','replace')),'stats',list(rec[0x92:0x96]),'b16',rec[0x60:0x70].hex())
    if valid_name(rec[0:11]) and valid_name(rec[11:22]) and max(rec[0x92:0x96])<=100:
        lastvalid=n
print('last valid',lastvalid,hex(start+lastvalid*stride))
# print 600-720 full summary
for n in range(600,740):
    s=start+n*stride; rec=b[s:s+stride]
    print(n,hex(s),repr(rec[0:11].split(b'\0')[0].decode('big5','replace')),repr(rec[11:22].split(b'\0')[0].decode('big5','replace')),'stats',list(rec[0x92:0x96]))
