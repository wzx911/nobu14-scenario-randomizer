import os, sys
from capstone import *
d=os.path.dirname(__file__)
b=open(os.path.join(d,'unpacked_base.bin'),'rb').read()
for off in [0x1e150,0x1e1f0,0x1e200,0x1e210,0x1e220,0x1e238,0x1e260]:
    print(hex(off), b[off:off+64].hex(' '))
base=0xa0000
md=Cs(CS_ARCH_X86, CS_MODE_32); md.detail=True; md.skipdata=True
for start in [base+0x1e200, base+0x1e238]:
    print('---',hex(start-base))
    n=0
    for ins in md.disasm(b[start-base:start-base+512], start):
        print(f'{ins.address-base:08x} {ins.mnemonic:8s} {ins.op_str}')
        n+=1
        if n>50: break
