rows=[line.split('\t') for line in open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\officers_clip.txt',encoding='utf-8-sig').read().splitlines()]
hdr=rows[0]; data=[r for r in rows[1:] if r and r[0].strip()!='']
for i in [95,96,123,338]:
    r=data[i]
    print('==== row',i,r[1])
    for k,(h,v) in enumerate(zip(hdr,r)):
        if v!='': print(k,h,repr(v))
