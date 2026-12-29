lines=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\strings_uni.txt',encoding='utf-8').read().splitlines()
seen=set()
for ln in lines:
    o,s=ln.split('\t',1)
    if 0x1f5000 <= int(o,16) <= 0x1f9400 and len(s)<=20 and s not in seen:
        seen.add(s); print(o,s)
