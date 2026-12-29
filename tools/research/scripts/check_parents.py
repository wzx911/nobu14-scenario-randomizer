rows=[line.split('\t') for line in open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\officers_clip.txt',encoding='utf-8-sig').read().splitlines()]
data=[r for r in rows[1:] if r and r[0].strip()!='']
hdr=rows[0]
for i in [4,5,6,7,91,92,93,94,95,96,97,98,99,100,101,122,123,124,125,126,127,128,129,130,190,191,192,193,194,225,226,227,228,229,230,338,339,340,341]:
    r=data[i]
    print(i,r[0],r[1],'| 实父',repr(r[12]),'养父',repr(r[13]),'实母',repr(r[14]),'配偶',repr(r[15]),'| 血',r[11],'| 顔',r[8],'|',r[18:22],'|',r[32])
