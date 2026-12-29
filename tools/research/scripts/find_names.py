b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.orig.n14','rb').read()
print('--- region 0x180-0x380 ---')
for i in range(0x180,0x380,16):
    chunk=b[i:i+16]
    print(f'{i:06x}  {chunk.hex(" "):<48}  {"".join(chr(c) if 32<=c<127 else "." for c in chunk)}')
for name in ['織田信長','德川家康','石田三成','豐臣秀吉','本多忠勝','真田昌幸','伊達政宗','上杉謙信','武田信玄','毛利元就','島津義弘','前田利家','松永久秀','竹中半兵衛']:
    enc=name.encode('big5','replace')
    pos=[]; start=0
    while True:
        p=b.find(enc,start)
        if p<0: break
        pos.append(p); start=p+1
    # also big5 variants maybe utf16
    print(name, enc.hex(), pos[:20], 'count',len(pos))
# Search ASCII markers
for s in [b'NB14',b'SCENARIO',b'Version',b'VERSION']:
    pos=[]; st=0
    while True:
        p=b.find(s,st)
        if p<0: break
        pos.append(p); st=p+1
    print(s,pos[:30])
