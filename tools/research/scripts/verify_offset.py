b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
for a in [0x2bc60,0x2bc68,0x2bc6c,0x2bc6d,0x2bc6e,0x2bc6f,0x2bc70,0x2bc71]:
    print(hex(a), b[a:a+16].hex(' '))
for s in [0x2bc6d,0x2bc6e,0x2bc6f,0x2bc70]:
    print('start',hex(s),'dummy1',b[s+0x16:s+0x1b],'dummy2',b[s+0x29:s+0x2e], 'name',b[s:s+11])
