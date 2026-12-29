import struct

# LWC (KOEI Nobu14 PK scenario) codec, reverse engineered from Nobu14EditorPKTC.exe
def _tables(exe_path):
    d=open(exe_path,'rb').read()
    T0=[struct.unpack_from('<I',d,0x1f6340+i*4)[0] for i in range(64)]
    T1=[struct.unpack_from('<I',d,0x1f63c0+i*4)[0] for i in range(256)]
    return T0,T1

class LwcDecoder:
    def __init__(self, T0, T1):
        self.T0=T0; self.T1=T1
    def decompress(self, stream, dict_bytes, outlen):
        T0,T1=self.T0,self.T1
        src=stream; pos=0
        nbits=0; byteval=0
        def getbits():
            nonlocal pos,nbits,byteval
            eax=byteval&0xFF; edx=0; ecx=T1[eax]; edi=nbits
            if ecx>edi:
                while True:
                    eax=src[pos]; pos+=1
                    edx+=edi; edi=8; ecx=T1[eax]
                    if ecx<=8: break
            edx+=ecx
            eax=(eax<<ecx)&0xFF
            edi-=ecx
            base=T0[edx]
            if edx>edi:
                ebx=8; edx-=edi; ecx=8-edi
                edi=src[pos]; pos+=1
                eax>>=ecx
                if edx>8:
                    cnt=((edx-9)>>3)+1
                    for _ in range(cnt):
                        eax<<=8; edx-=8; eax|=edi; edi=src[pos]; pos+=1
                ecx=edx
                edi=(edi<<ecx)&0xffffffff
                ebx-=edx
                byteval=edi
                edi>>=8
                eax=(eax<<ecx)&0xffffffff
                eax|=edi
                nbits=ebx
                return (eax+base)&0xffffffff
            else:
                edi-=edx; nbits=edi
                eax=(eax<<edx)&0xffffffff
                byteval=eax
                eax>>=8
                return (eax+base)&0xffffffff
        out=bytearray()
        while len(out)<outlen:
            sym=getbits()
            if sym<256:
                out.append(dict_bytes[sym])
            elif sym==256:
                break
            else:
                dist=sym-256
                ln=getbits()+3
                st=len(out)-dist
                for i in range(ln):
                    out.append(out[st+i])
        return bytes(out)

def encode_sym(sym):
    # find k: 2^k-2 <= sym < 2^(k+1)-2
    k=1
    while sym >= (1<<(k+1))-2:
        k+=1
    base=(1<<k)-2
    v=sym-base
    bits=[1]*(k-1)+[0]+[(v>>i)&1 for i in range(k-1,-1,-1)]
    return bits

class BitWriter:
    def __init__(self):
        self.bits=[]
    def write(self,bits):
        self.bits.extend(bits)
    def write_sym(self,sym):
        self.write(encode_sym(sym))
    def finish(self):
        n=len(self.bits)
        out=bytearray((n+7)//8)
        for i,b in enumerate(self.bits):
            if b: out[i>>3]|=1<<(7-(i&7))
        return bytes(out)

def compress(data, dict_bytes, max_dist=255, max_len=256):
    # dict_bytes[sym]=byte ; build inverse
    inv=[0]*256
    for sym,b in enumerate(dict_bytes):
        inv[b]=sym
    bw=BitWriter()
    n=len(data)
    # naive hash table for matches
    pos=0
    # simple greedy with dict of 4-byte prefixes
    from collections import defaultdict
    table=defaultdict(list)
    def add(i):
        if i+3<=n:
            key=data[i:i+4]
            table[key].append(i)
    # fill initial window
    while pos<n:
        best_len=0; best_dist=0
        if pos+3<=n:
            key=data[pos:pos+4]
            lst=table.get(key)
            if lst:
                for cand in reversed(lst[-64:]):
                    dist=pos-cand
                    if dist>max_dist: break
                    # extend
                    L=4
                    ml=min(max_len, n-pos)
                    while L<ml and data[cand+L]==data[pos+L]:
                        L+=1
                    if L>best_len:
                        best_len=L; best_dist=dist
                        if L==ml: break
        if best_len>=4:
            bw.write_sym(256+best_dist)
            bw.write_sym(best_len-3)
            for i in range(pos,pos+best_len):
                add(i)
            pos+=best_len
        else:
            bw.write_sym(inv[data[pos]])
            add(pos)
            pos+=1
    bw.write_sym(256)
    return bw.finish()
