b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.orig.n14','rb').read()
print('len',len(b))
for i in range(0x4c0,0x600,16):
    c=b[i:i+16]; print(f'{i:06x}  {c.hex(" "):<48}  {"".join(chr(x) if 32<=x<127 else "." for x in c)}')
import struct
print('dwords at 0x4ce:')
for i in range(0,0x10c,4):
    print(f'+{i:03x}: {struct.unpack_from("<I",b,0x4ce+i)[0]:08x} ({struct.unpack_from("<I",b,0x4ce+i)[0]})')
