import struct
b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\unpacked_base.bin','rb').read()
for i in range(0x240a80,0x2411c0,16):
    c=b[i:i+16]
    vals=struct.unpack('<4I',c)
    print(f'{i:06x}  '+' '.join(f'{v:08x}' for v in vals)+'  '+' '.join(f'{v:5d}' if v<100000 else '     ' for v in vals))
