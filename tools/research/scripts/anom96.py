b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
s=0x2bba1
print('stat pattern positions',[hex(i) for i in range(s,s+0xcc) if b[i:i+4]==bytes([39,45,58,51])])
for i in range(0x80,0xb0):
    print(f'+{i:02x} {b[s+i]:3d} 0x{b[s+i]:02x}')
