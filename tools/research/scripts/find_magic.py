import os, struct
from capstone import *
b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.orig.n14','rb').read()
for pat in [bytes.fromhex('4c57431a'), bytes.fromhex('4c57431a')]:
    pos=[]; st=0
    while True:
        p=b.find(pat,st)
        if p<0: break
        pos.append(p); st=p+1
    print('magic',pos)
# file around 0x18
for off in [0x18,0x100,0x120,0x124,0x150,0x1c0]:
    print(hex(off), b[off:off+32].hex(' '))
u=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\unpacked_base.bin','rb').read()
md=Cs(CS_ARCH_X86,CS_MODE_32); md.skipdata=True
print('--- b97f0 ---')
for ins in md.disasm(u[0xb97f0:0xb98a0],0x400000+0xb97f0):
    print(f'{ins.address-0x400000:08x} {ins.mnemonic:8s} {ins.op_str}')
