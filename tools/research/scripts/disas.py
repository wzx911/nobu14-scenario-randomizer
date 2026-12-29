import os, re, sys
from capstone import *
b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\unpacked_base.bin','rb').read()
BASE=0xa0000
def norm(s):
    def rep(m):
        v=int(m.group(0),16)
        if BASE <= v < BASE+len(b):
            return f'RVA_{v-BASE:x}'
        return m.group(0)
    return re.sub(r'0x[0-9a-f]+',rep,s)
def dis(rva1,rva2):
    md=Cs(CS_ARCH_X86,CS_MODE_32); md.skipdata=True
    for ins in md.disasm(b[rva1:rva2],BASE+rva1):
        print(f'{ins.address-BASE:08x}  {ins.mnemonic:8s} {norm(ins.op_str)}')
if __name__=='__main__':
    dis(int(sys.argv[1],16),int(sys.argv[2],16))
