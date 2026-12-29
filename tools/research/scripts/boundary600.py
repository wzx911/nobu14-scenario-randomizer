import struct
b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
start=0x26f21; stride=0xCC
for n in range(590,604):
    s=start+n*stride; rec=b[s:s+stride]
    print(n,hex(s),repr(rec[0:11].split(b'\0')[0].decode('big5','replace')),repr(rec[11:22].split(b'\0')[0].decode('big5','replace')),'stats',list(rec[0x92:0x96]),'fields',rec[0x60:0x70].hex())
print('bytes at end of rec599 / start rec600 region:')
s=start+599*stride
for i in range(s, s+stride+64,16):
    c=b[i:i+16]; print(f'{i:06x}  {c.hex(" "):<48}  {"".join(chr(x) if 32<=x<127 else "." for x in c)}')
# check if 600 count appears before table
for off in range(start-0x100,start):
    if off+4<=len(b) and struct.unpack_from('<I',b,off)[0]==600: print('600 at',hex(off))
# search 600 around earlier 0x0-0x1000
for off in range(0,len(b)-4):
    if struct.unpack_from('<I',b,off)[0]==600: print('dword 600 at',hex(off))
