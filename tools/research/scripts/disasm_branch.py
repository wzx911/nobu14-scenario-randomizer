import os
from capstone import *
b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\unpacked_base.bin','rb').read()
md=Cs(CS_ARCH_X86,CS_MODE_32); md.skipdata=True
for ins in md.disasm(b[0x1e146:0x1e210],0xa0000+0x1e146):
    print(f'{ins.address-0xa0000:08x} {ins.mnemonic:8s} {ins.op_str}')
