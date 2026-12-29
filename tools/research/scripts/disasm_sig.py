import os, sys
from capstone import *
d=os.path.dirname(__file__)
b=open(os.path.join(d,'unpacked_base.bin'),'rb').read()
base=0xa0000
md=Cs(CS_ARCH_X86, CS_MODE_32); md.detail=True
def dis(start,end,baseaddr=base):
    off=start-baseaddr
    for ins in md.disasm(b[off:off+(end-start)], start):
        print(f'{ins.address-baseaddr:08x} {ins.mnemonic:8s} {ins.op_str}')
print('--- 0x1e150-0x1e300 ---')
dis(0xa0000+0x1e150, 0xa0000+0x1e300)
