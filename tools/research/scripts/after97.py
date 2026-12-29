b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
start=0x26f21; stride=0xCC
for n in range(92,108):
    s=start+n*stride; rec=b[s:s+stride]
    print('===',n,hex(s),'stats',list(rec[0x92:0x96]))
    for off in range(0,0x60,16):
        c=rec[off:off+16]; print(f'+{off:02x} {c.hex(" "):<48} {c.decode("big5","replace")}')
