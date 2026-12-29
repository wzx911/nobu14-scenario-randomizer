import struct
b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
def find_seq(vals, fmt):
    pat=b''.join(struct.pack('<'+fmt,v) for v in vals)
    pos=[]; st=0
    while True:
        p=b.find(pat,st)
        if p<0: break
        pos.append(p); st=p+1
    return pos
seqs={'row0':[66,54,74,79],'row1':[68,54,71,83],'row2':[50,46,37,68],'row3':[42,46,52,62],'row0b':[54,74,79,66]}
for name,vals in seqs.items():
    for fmt in ['I','H','B']:
        pos=find_seq(vals,fmt)
        if pos: print(name,fmt,[hex(p) for p in pos[:20]],'count',len(pos))
# broader search for row1 as two 32bit? stats maybe uint8? print around candidates
