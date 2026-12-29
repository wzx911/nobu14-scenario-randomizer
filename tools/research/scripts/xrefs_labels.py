import struct
b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\unpacked_base.bin','rb').read()
def refs_to(rva):
    pat=struct.pack('<I',0xa0000+rva)
    out=[]; st=0
    while True:
        p=b.find(pat,st)
        if p<0: break
        out.append(p); st=p+1
    return out
for rva,label in [(0x1f8910,'lp14C'),(0x1f88d0,'lp12C'),(0x1f88e4,'lp134'),(0x1f8954,'統率经验'),(0x1f8e5c,'統率成长'),(0x1f8d98,'固有血族'),(0x1f8b40,'同盟势力数'),(0x1f8c60,'保有勢力')]:
    print(label,hex(rva),[hex(x) for x in refs_to(rva)[:20]])
