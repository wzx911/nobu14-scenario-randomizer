import struct, collections, json, re
b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
rows=[line.split('\t') for line in open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\officers_clip.txt',encoding='utf-8-sig').read().splitlines()]
data=[r for r in rows[1:] if r and r[0].strip()!='']
print('displayed rows',len(data),'minmax idx',data[0][0],data[-1][0])
# candidate starts
starts=[]
for o in range(0,len(b)-0x40):
    if b[o+0x16:o+0x1b]==b'dummy' and b[o+0x29:o+0x2e]==b'dummy': starts.append(o)
print('candidates',len(starts))
# clipboard fingerprint face + stats
clipmap=collections.defaultdict(list)
for r in data:
    try:
        idx=int(r[0]); face=int(r[8] or -1); stats=tuple(int(x) for x in r[18:22])
    except Exception: continue
    clipmap[(face,stats)].append((idx,r[1]))
# candidate fingerprint
cmap=collections.defaultdict(list)
for s in starts:
    face=struct.unpack_from('<H',b,s+0x84)[0]
    stats=tuple(b[s+0x92:s+0x96])
    cmap[(face,stats)].append(s)
# match
matched=[]; unmatched_candidates=[]; unmatched_rows=[]
for r in data:
    try:
        idx=int(r[0]); face=int(r[8] or -1); stats=tuple(int(x) for x in r[18:22])
    except Exception: continue
    if (face,stats) in cmap: matched.append((idx,r[1],[hex(x) for x in cmap[(face,stats)]]))
    else: unmatched_rows.append((idx,r[1],face,stats))
print('matched rows',len(matched),'unmatched rows',len(unmatched_rows))
print('unmatched rows sample',unmatched_rows[:30])
# candidate matched to clip
candmatched=set()
for r in data:
    try: key=(int(r[8] or -1),tuple(int(x) for x in r[18:22]))
    except: continue
    for s in cmap.get(key,[]): candmatched.add(s)
print('candidates matched',len(candmatched),'unmatched candidates',len(starts)-len(candmatched))
# block summary: partition starts by gaps > 500 and compare mapping idx values
blocks=[]; cur=[starts[0]]
for s in starts[1:]:
    if s-cur[-1]>500: blocks.append(cur); cur=[s]
    else: cur.append(s)
blocks.append(cur)
# map start->clip indices
idx_by_start=collections.defaultdict(list)
for r in data:
    try: key=(int(r[8] or -1),tuple(int(x) for x in r[18:22]))
    except: continue
    for s in cmap.get(key,[]): idx_by_start[s].append(int(r[0]))
for bi,blk in enumerate(blocks):
    ids=[]
    for s in blk:
        ids+=idx_by_start.get(s,[])
    print('block',bi,hex(blk[0]),hex(blk[-1]),'n',len(blk),'idxmin',min(ids) if ids else None,'idxmax',max(ids) if ids else None,'ngap',len(blk)-len([1 for s in blk if s in idx_by_start]))
