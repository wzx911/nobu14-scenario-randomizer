b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.orig.n14','rb').read()
names=['松前家','南部家','津輕家','伊達家','最上家','上杉家','德川家','石田三成','德川家康','松前慶廣','南部利直','津輕為信','伊達政宗','直江兼續','真田信幸','本多忠勝','井伊直政','山內一豐','前田利長','蒲生秀行','上杉景勝','毛利輝元','島津義弘']
for name in names:
    found=[]
    for enc in ['big5','gbk','utf-16le','utf-16be','shift_jis','euc_jp','utf-8']:
        try: e=name.encode(enc)
        except: continue
        p=b.find(e)
        if p>=0: found.append((enc,p))
    print(name, found)
# Big5 char sequences generally: find runs of bytes encoding plausible CJK using big5 incremental
def big5_runs(data, minchars=2):
    runs=[]; i=0; n=len(data)
    while i<n:
        st=i; chars=0
        while i<n:
            c=data[i]
            if 0x81<=c<=0xfe and i+1<n:
                c2=data[i+1]
                if (0x40<=c2<=0x7e or 0xa1<=c2<=0xfe):
                    i+=2; chars+=1; continue
            break
        if chars>=minchars and i-st>=4:
            runs.append((st,data[st:i]))
        i=max(i+1,st+1)
    return runs
runs=big5_runs(b,2)
print('big5 runs',len(runs))
for st,x in runs[:80]:
    print(hex(st), x.decode('big5','replace'))
