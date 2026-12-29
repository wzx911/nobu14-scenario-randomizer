b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
print('len',len(b))
for name in ['松前家','南部家','津輕家','伊達家','最上家','上杉家','德川家','德川家康','石田三成','關原之戰','松前慶廣','南部利直','津輕為信','伊達政宗','直江兼續','真田信幸','本多忠勝','井伊直政','山內一豐','前田利長']:
    for enc in ['big5','utf-16le','utf-16be','gbk','shift_jis']:
        try: e=name.encode(enc)
        except: continue
        p=b.find(e)
        if p>=0: print(name,enc,hex(p))
# print likely big5 strings length>=2 for first 50
import re
runs=[]
i=0
while i<len(b):
    st=i; chars=0
    while i+1<len(b) and 0x81<=b[i]<=0xfe and (0x40<=b[i+1]<=0x7e or 0xa1<=b[i+1]<=0xfe):
        i+=2; chars+=1
    if chars>=2: runs.append((st,b[st:i]))
    i+=1
print('runs',len(runs))
for st,x in runs[:40]: print(hex(st),x.decode('big5','replace'))
