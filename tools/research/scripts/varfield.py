b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
for label,s in [('rec95',0x2bad5),('rec96',0x2bba1),('rec97',0x2bc6f),('rec123',0x2d127),('rec124',0x2d1f5)]:
    print('===',label,hex(s))
    for off in range(0x2e,0x88,16):
        c=b[s+off:s+off+16]
        print(f'+{off:02x} {c.hex(" ")} | {c.decode("big5","replace")}')
