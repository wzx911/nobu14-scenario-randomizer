b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
for i in range(0x3c60,0x3e50,16):
    c=b[i:i+16]; print(f'{i:06x}  {c.hex(" "):<48}  {c.decode("big5","replace")}')
