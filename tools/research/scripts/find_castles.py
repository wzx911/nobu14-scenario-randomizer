b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.raw.bin','rb').read()
names=['德山館','三戶城','野邊地城','花卷城','八戶城','茂別館','小田原城','躑躅崎館','清洲城','岐阜城','二條城','大坂城','江戶城','春日山城','觀音寺城','安土城','松本城','高水寺城','石川城','浪岡城','小高城','黑川城','米澤城','山形城','會津若松城','箕輪城','川中島城']
for name in names:
    e=name.encode('big5','replace'); pos=[]; st=0
    while True:
        p=b.find(e,st)
        if p<0: break
        pos.append(p); st=p+1
    print(name, [hex(p) for p in pos[:5]], 'count',len(pos))
