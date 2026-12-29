import os, re, struct, json
d=os.path.dirname(__file__)
b=open(os.path.join(d,'unpacked_base.bin'),'rb').read()
asc=[]; uni=[]
for m in re.finditer(rb'[\x20-\x7e]{5,}', b):
    asc.append((m.start(), m.group().decode('ascii')))
for m in re.finditer(rb'(?:[\x20-\x7e]\x00){5,}', b):
    uni.append((m.start(), m.group().decode('utf-16le')))
# CJK UTF-16 runs: scan raw utf-16 values; allow spaces/ascii
chars=[]
i=0
while i+1 < len(b):
    cp=b[i] | (b[i+1]<<8)
    if cp==0: i+=2; continue
    if 0x20<=cp<0x7f or 0x4e00<=cp<=0x9fff or 0x3000<=cp<=0x303f or 0xff00<=cp<=0xffef:
        chars.append((i,cp)); i+=2
    else:
        i+=2
# group consecutive
runs=[]; cur=[]
for off,cp in chars:
    if cur and off==cur[-1][0]+2: cur.append((off,cp))
    else:
        if len(cur)>=4: runs.append(cur)
        cur=[(off,cp)]
if len(cur)>=4: runs.append(cur)
for cur in runs:
    s=''.join(chr(cp) for _,cp in cur)
    uni.append((cur[0][0],s))
asc.sort(); uni.sort()
with open(os.path.join(d,'strings_ascii.txt'),'w',encoding='utf-8') as f:
    for o,s in asc: f.write(f'{o:08x}\t{s}\n')
with open(os.path.join(d,'strings_uni.txt'),'w',encoding='utf-8') as f:
    for o,s in uni: f.write(f'{o:08x}\t{s}\n')
print('ascii',len(asc),'uni',len(uni))
keys=['sceda','Sceda','SCEN','N14','n14','fixdata','Open','History','Castle','Officer','Busho','lp1','LOGO','version','Version','PK']
for o,s in asc:
    if any(k in s for k in keys) and len(s)<160:
        print(f'A {o:08x} {s}')
