import os, csv, collections, struct
d=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis'
b=open(os.path.join(d,'sceda19.raw.bin'),'rb').read()
rows=[line.split('\t') for line in open(os.path.join(d,'officers_clip.txt'),encoding='utf-8-sig').read().splitlines()]
data=[r for r in rows[1:] if r and r[0].strip()!='']
# candidate starts
starts=[]
for o in range(0,len(b)-0x40):
    if b[o+0x16:o+0x1b]==b'dummy' and b[o+0x29:o+0x2e]==b'dummy': starts.append(o)
# groups by candidate offsets we know
blocks=[('主块(0-1909)',0x26f21,1910),('姬/隐藏(1930-1959)',0x8720b,30),('追加(2100-2179)',0x8f86d,80),('特殊(2300-2365)',0x996dd,66)]
allmap=[]
offdist=collections.Counter()
for bi,(label,first,cnt) in enumerate(blocks):
    i0=starts.index(first)
    seg=starts[i0:i0+cnt]
    group_start_idx=[0,1910,1940,2020][bi]
    for j in range(cnt):
        r=data[group_start_idx+j]; s=seg[j]
        nxt=starts[i0+j+1] if i0+j+1<len(starts) and starts[i0+j+1]-s<0x300 else s+0xce
        stats=bytes(int(x) for x in r[18:22])
        pos=[]
        for sh in range(0,16,2):
            if b[s+0x92+sh:s+0x96+sh]==stats: pos.append(0x92+sh)
        # fallback broader
        if not pos:
            pos=[p-s for p in range(s,s+0x200) if b[p:p+4]==stats]
            if pos: print('nonstandard',label,r[0],r[1],hex(s),pos[:5])
        if not pos:
            print('NO MATCH',label,r[0],r[1],hex(s),r[18:22]); continue
        so=pos[0]; offdist[(label,so)]+=1
        allmap.append([r[0],r[1],label,f'0x{s:08X}',so-0x92,r[0],so, f'0x{s+so:08X}', r[18:22]])
print('mapped',len(allmap),'of',len(data))
print('offset distribution:')
for k,v in sorted(offdist.items()): print(k,v)
# write
out=os.path.join(d,'officer_all_offsets.csv')
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['列表序号','名称','组','记录起始','k','编辑器序号','能力相对偏移','能力绝对偏移','四维'])
    for row in allmap:
        rid,name,label,sh,k,idx,so,absptr,stats=row
        w.writerow([rid,name,label,sh,f'0x{k:02X}',idx,f'0x{so:02X}',absptr,'/'.join(stats)])
print('wrote',out)
# print transition/group records summary
for label,first,cnt in blocks:
    i0=starts.index(first)
    print('block',label,hex(first),'end',hex(starts[i0+cnt-1]))
