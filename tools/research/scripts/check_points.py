import os,struct,collections
d=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis'
b=open(os.path.join(d,'sceda19.raw.bin'),'rb').read()
# 候选起点
starts=[]
for o in range(0,len(b)-0x40):
    if b[o+0x16:o+0x1b]==b'dummy' and b[o+0x29:o+0x2e]==b'dummy': starts.append(o)
i0=starts.index(0x26f21)
print('candidates around row 120-130 (按候选序号):')
for n in range(120,132):
    s=starts[i0+n]
    print(n,hex(s),'delta_prev',hex(s-starts[i0+n-1]),'stats@92',list(b[s+0x92:s+0x96]),'stats@94',list(b[s+0x94:s+0x98]))
# 固定步长法在关键位置读取
print('固定步长法:')
for n in [123,124,125,126,127]:
    s=0x26f21+n*0xcc
    print(n,hex(s),'dummy16',b[s+0x16:s+0x1b],'stats92',list(b[s+0x92:s+0x96]))
# 构造 0xcc name table name records: 尝试以0xcc步长从起点读到结束, 看名称 vs 候选
# 城名表解析
for base,limit,label in [(0x3cb7,0x4b00,'表A'),(0x4b7b,0x6000,'表B')]:
    print('===',label,hex(base))
    names=[]
    for o in range(base,limit-42,42):
        raw=b[o:o+12].split(b'\0')[0]
        try: name=raw.decode('big5')
        except: name=repr(raw)
        names.append((hex(o),name,repr(b[o+13:o+18])))
    print('count',len(names))
    print(names[:15]); print('...'); print(names[-10:])
# 导出据点名
base_rows=[line.split('\t') for line in open(os.path.join(d,'bases_clip.txt'),encoding='utf-8-sig').read().splitlines()]
bases=[r for r in base_rows[1:] if r and r[0].strip()!='']
print('bases export rows',len(bases),'idx max',bases[-1][0])
print('first',[(r[0],r[1]) for r in bases[:10]])
print('last',[(r[0],r[1]) for r in bases[-10:]])
