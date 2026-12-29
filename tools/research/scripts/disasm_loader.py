import os, struct
from capstone import *
d=os.path.dirname(__file__)
b=open(os.path.join(d,'unpacked_base.bin'),'rb').read()
for rva in [0x1f932c,0x1f9350,0x1f935a,0x1f9374,0x1f9394,0x1f93a0,0x1f93b0]:
    print(hex(rva), b[rva:rva+64].hex(' '), repr(b[rva:rva+64]))
def dis(rva1,rva2):
    md=Cs(CS_ARCH_X86,CS_MODE_32); md.skipdata=True
    for ins in md.disasm(b[rva1:rva2],0xa0000+rva1):
        print(f'{ins.address-0xa0000:08x} {ins.mnemonic:8s} {ins.op_str}')
dis(0x1dc00,0x1e150)
