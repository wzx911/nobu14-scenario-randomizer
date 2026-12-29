import os, csv, struct, collections
d=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis'
b=open(os.path.join(d,'sceda19.raw.bin'),'rb').read()
rows=[line.split('\t') for line in open(os.path.join(d,'officers_clip.txt'),encoding='utf-8-sig').read().splitlines()]
data=[r for r in rows[1:] if r and r[0].strip()!='']
starts=[]
for o in range(0,len(b)-0x40):
    if b[o+0x16:o+0x1b]==b'dummy' and b[o+0x29:o+0x2e]==b'dummy': starts.append(o)
i0=starts.index(0x26f21); seg=starts[i0:i0+1910]
out=os.path.join(d,'officer_main_offsets.csv')
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    w.writerow(['列表序号','名称','记录起始偏移','记录总长度','能力偏移(k)','能力偏移(字节)','成长类型偏移','统率','武勇','知略','政治'])
    shifts=collections.Counter()
    for n in range(1910):
        r=data[n]; s=seg[n]; nxt=seg[n+1] if n+1<len(seg) else s+0xce
        stats=bytes(int(x) for x in r[18:22])
        pos=None
        for sh in range(0,10,2):
            if b[s+0x92+sh:s+0x96+sh]==stats: pos=sh; break
        if pos is None: raise SystemExit(f'no match row {n}')
        shifts[pos]+=1
        w.writerow([r[0], r[1], f'0x{s:08X}', f'0x{nxt-s:02X}', f'0x{pos:02X}', f'0x{s+0x92+pos:08X}', f'0x{s+0x9A+pos:08X}', *r[18:22]])
print('wrote',out,'shift counts',shifts)
