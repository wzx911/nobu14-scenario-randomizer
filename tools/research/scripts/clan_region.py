b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
for start,end in [(0xda900,0xdab80),(0xdb7c0,0xdb8a0)]:
    print('===',hex(start))
    for i in range(start,end,16):
        c=b[i:i+16]
        print(f'{i:06x}  {c.hex(" "):<48}  {"".join(chr(x) if 32<=x<127 else "." for x in c)}')
# list big5 runs in 0xd9000-0xde000 with min 2, dedupe overlaps
def runs(data,a,z,minchars=2):
    out=[]; i=a
    while i<z:
        st=i; chars=0
        while i+1<z and 0x81<=data[i]<=0xfe and (0x40<=data[i+1]<=0x7e or 0xa1<=data[i+1]<=0xfe):
            i+=2; chars+=1
        if chars>=minchars and chars<=12: out.append((st,data[st:i]))
        i+=1
    return out
print('=== big5 short runs ===')
for st,x in runs(b,0xd9000,0xde000,2):
    print(hex(st), x.hex(), x.decode('big5','replace'))
