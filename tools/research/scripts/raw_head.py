b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
for i in range(0,0x260,16):
    c=b[i:i+16]; print(f'{i:06x}  {c.hex(" "):<48}  {"".join(chr(x) if 32<=x<127 else "." for x in c)}')
print('--- dwords first 0x100 ---')
import struct
for i in range(0,0x100,4): print(f'{i:04x}: {struct.unpack_from("<I",b,i)[0]:10d} 0x{struct.unpack_from("<I",b,i)[0]:08x}')
print('--- 16-bit sequence check around 0x200 ---')
for i in range(0x1d0,0x240,16):
    c=b[i:i+16]; print(f'{i:06x}  {c.hex(" "):<48}  {"".join(chr(x) if 32<=x<127 else "." for x in c)}')
