b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
for idx,s in [(96,0x2bba1),(97,0x2bc6f),(123,0x2d127),(124,0x2d1f5),(338,0x37c9b),(339,0x37d6b)]:
    print('==== candidate',idx,hex(s))
    for off in range(0,0xCC,16):
        c=b[s+off:s+off+16]
        print(f'+{off:02x} {c.hex(" "):<48} {c.decode("big5","replace")}')
