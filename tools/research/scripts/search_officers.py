b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
names=['蠣崎季廣','蠣崎慶廣','松前慶廣','松前慶広','松前家','南部利直','津輕為信','津輕信枚','伊達政宗','最上義光','上杉景勝','直江兼續','德川家康','德川秀忠','石田三成','真田幸村','真田信幸','本多忠勝','井伊直政','山內一豐','前田利長','蒲生秀行','毛利輝元','吉川廣家','小早川秀秋','島津義弘','島津豐久','黑田長政','加藤清正','福島正則','藤堂高虎','細川忠興','淺野幸長','池田輝政','長宗我部盛親','宇喜多秀家']
for name in names:
    e=name.encode('big5','replace')
    pos=[]; st=0
    while True:
        p=b.find(e,st)
        if p<0: break
        pos.append(p); st=p+1
    if pos: print(name, [hex(p) for p in pos[:10]], 'count',len(pos))
    else: print(name, 'NOT FOUND')
