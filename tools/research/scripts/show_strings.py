import os
lines=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\strings_uni.txt',encoding='utf-8').read().splitlines()
for lo,hi in [(0x1f8900,0x1f8fc0),(0x1f8e00,0x1f8fc0),(0x1f7e00,0x1f8900)]:
    print('===',hex(lo),hex(hi))
    for ln in lines:
        o=int(ln.split('	')[0],16)
        if lo<=o<hi: print(ln)
