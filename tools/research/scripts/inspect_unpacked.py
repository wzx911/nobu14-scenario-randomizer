import sys, os, re, struct, collections
b=open(os.path.join(os.path.dirname(__file__),'unpacked_base.bin'),'rb').read()
print('len',len(b),'head',b[:32].hex(' '))
# parse PE sections from memory header
peoff=struct.unpack_from('<I',b,0x3c)[0]
print('peoff',hex(peoff), b[peoff:peoff+4])
nsec=struct.unpack_from('<H',b,peoff+6)[0]
opt=peoff+24
magic=struct.unpack_from('<H',b,opt)[0]
print('magic',hex(magic),'entry',hex(struct.unpack_from('<I',b,opt+16)[0]),'sizeimage',hex(struct.unpack_from('<I',b,opt+56)[0]))
for i in range(nsec):
    o=opt+struct.unpack_from('<H',b,peoff+20)[0]+i*40
    name=b[o:o+8].rstrip(b'\0').decode(errors='replace')
    vs,va,rs,ro=struct.unpack_from('<IIII',b,o+8)
    print(name,hex(va),hex(vs),hex(ro),hex(rs))
# ASCII strings
strings=[]
for m in re.finditer(rb'[ -~]{5,}',b):
    strings.append((m.start(),m.group().decode('ascii')))
print('ascii strings',len(strings))
# UTF16LE CJK/ASCII strings
u=[]
for m in re.finditer(rb'(?:[\x20-\x7e\u0080-\uffff]\x00){4,}', b):
    try: s=m.group().decode('utf-16le')
    except: continue
    u.append((m.start(),s))
print('utf16 strings',len(u))
for off,s in u:
    if ('打开' in s or '历史武将' in s or '保存修改' in s or '剧本' in s and len(s)<60):
        print('U',hex(off),repr(s[:120]))
