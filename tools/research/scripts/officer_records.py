b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
for idx,start in [(0,0x26f21),(1,0x26fed),(2,0x270b9),(3,0x27185)]:
    rec=b[start:start+0xCC]
    print('==== officer',idx,'start',hex(start))
    for off in range(0,0xCC,16):
        c=rec[off:off+16]
        asc=''.join(chr(x) if 32<=x<127 else '.' for x in c)
        print(f'+{off:02x} {c.hex(" "):<48} {asc}')
