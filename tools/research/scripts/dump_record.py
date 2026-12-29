raw = open(r'nobu14_analysis\sceda07\sceda07.raw.bin', 'rb').read()
s = 0x26fad
r = raw[s:s+0x100]
for i in range(0, len(r), 16):
    chunk = r[i:i+16]
    hx = ' '.join(f'{x:02x}' for x in chunk)
    asc = ''.join(chr(x) if 32 <= x < 127 else '.' for x in chunk)
    print(f'{i:04x}  {hx:<47}  {asc}')
