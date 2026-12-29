import os,collections
d=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis'
rows=[line.split('\t') for line in open(os.path.join(d,'officers_clip.txt'),encoding='utf-8-sig').read().splitlines()]
data=[r for r in rows[1:] if r and r[0].strip()!='']
for pat in ['預備','头领','頭領','城代','虚構','虚構','無名']:
    hits=[(r[0],r[1],r[18:22],r[32],r[22]) for r in data if pat in r[0+1]]
    print(pat,len(hits),hits[:15])
# names ending 头领 etc
for r in data:
    if int(r[0])>=1930:
        print(r[0],r[1],r[18:22],r[32],r[22],r[8],r[11])
