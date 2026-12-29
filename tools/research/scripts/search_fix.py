import os
base=r'D:\BaiduNetdiskDownload\Nobu14Editor1.02Build0810（中文PK）'
raw=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
for fn in ['fixdata_TC.n14','fixdata_JP.n14']:
    b=open(os.path.join(base,fn),'rb').read()
    print('===',fn,len(b))
    for name in ['松前家','松前慶廣','蠣崎季廣','松前慶広','蠣崎季広','德川家康','石田三成']:
        hits=[]
        for enc in ['big5','gbk','utf-16le','utf-16be','shift_jis','euc_jp','utf-8']:
            try: e=name.encode(enc)
            except: continue
            p=b.find(e)
            if p>=0: hits.append((enc,hex(p)))
        if hits: print(name,hits)
# try variants with old chars for the officer names in raw
variants=['松前慶廣','松前慶広','松前慶应','松前慶應','蠣崎季廣','蠣崎季広','蠣崎季广','松前慶','慶廣']
for v in variants:
    for enc in ['big5','big5hkscs','cp950','gbk','shift_jis','utf-16le']:
        try: e=v.encode(enc)
        except: continue
        p=raw.find(e)
        if p>=0: print('raw',v,enc,hex(p))
# Print strings containing 慶 or 廣 in raw? big5 runs containing those
def big5_runs(data, minchars=2, maxchars=30):
    out=[]; i=0
    while i<len(data):
        st=i; chars=0
        while i+1<len(data) and 0x81<=data[i]<=0xfe and (0x40<=data[i+1]<=0x7e or 0xa1<=data[i+1]<=0xfe):
            i+=2; chars+=1
        if minchars<=chars<=maxchars: out.append((st,data[st:i]))
        i+=1
    return out
cands=[(st,x.decode('big5','replace')) for st,x in big5_runs(raw) if any(k in x.decode('big5','replace') for k in ['慶','廣','松前','蠣崎','家康','三成'])]
print('cands',len(cands))
for st,s in cands[:80]: print(hex(st),s)
