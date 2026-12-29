import struct, os, sys
LWC_MAGIC=0x1A43574C
LWC_HEADER=0x10C
class BitReader:
    def __init__(self,data): self.p=0; self.data=data; self.cur=0; self.bits=0
    def read_bits(self,n):
        v=0
        for _ in range(n):
            if self.bits==0:
                self.cur=self.data[self.p]; self.p+=1; self.bits=8
            v=(v<<1)|((self.cur>>7)&1)
            self.cur=(self.cur<<1)&0xff
            self.bits-=1
        return v
    def read_code(self):
        prefix=0; width=0
        while True:
            bit=self.read_bits(1); width+=1; prefix=(prefix<<1)|bit
            if bit==0: break
        return prefix + self.read_bits(width)
def lwc_decode(blob):
    magic,orig,pay=struct.unpack_from('<III',blob,0)
    assert magic==LWC_MAGIC, hex(magic)
    assert len(blob)==LWC_HEADER+pay, (len(blob),LWC_HEADER+pay)
    table=blob[12:12+256]
    br=BitReader(blob[LWC_HEADER:])
    out=bytearray()
    while len(out)<orig:
        code=br.read_code()
        if code<0x100:
            out.append(table[code])
        else:
            dist=code-0x100
            cnt=br.read_code()+3
            if dist<=0 or dist>len(out): raise ValueError('bad dist')
            for _ in range(cnt):
                out.append(out[-dist])
                if len(out)>orig: break
    return bytes(out)
def lwc_encode(data):
    out=bytearray()
    cur=0; used=0
    def write_bits(n,val):
        nonlocal cur,used
        for i in range(n-1,-1,-1):
            cur=((cur<<1)|((val>>i)&1))&0xff; used+=1
            if used==8:
                out.append(cur); cur=0; used=0
    def write_code(val):
        threshold=0x7FFFFFFE; width=31
        while val < threshold:
            threshold=(threshold>>1)-1; width-=1
        write_bits(width,threshold); write_bits(width,val-threshold)
    for b in data: write_code(b)
    if used:
        out.append((cur<<(8-used))&0xff)
    return struct.pack('<III',LWC_MAGIC,len(data),len(out))+bytes(range(256))+bytes(out)
if __name__=='__main__':
    src=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.orig.n14','rb').read()
    payload=src[0x4ce:]
    raw=lwc_decode(payload)
    open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','wb').write(raw)
    print('payload',len(payload),'raw',len(raw),'header orig',struct.unpack_from('<II',payload,4))
    print('raw head',raw[:256].hex(' '))
    print('raw ascii',repr(raw[:256]))
    blob=lwc_encode(raw)
    print('re-encoded literal-only size',len(blob),'roundtrip',lwc_decode(blob)==raw)
    print('prefix raw vs lwc',src[:0x4ce].hex(' '))
