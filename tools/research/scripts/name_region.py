b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
for i in range(0x26ec0,0x27240,16):
    c=b[i:i+16]
    print(f'{i:06x}  {c.hex(" "):<48}  {"".join(chr(x) if 32<=x<127 else "." for x in c)}')
