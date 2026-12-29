b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.orig.n14','rb').read()
# nonzero runs in first 0x20000, merge gaps<=8
runs=[]; i=0
while i<0x4000:
    if b[i]!=0:
        j=i
        while j<0x4000 and (b[j]!=0 or any(b[j:j+8])):
            j+=1
        runs.append((i,j))
        i=j
    else: i+=1
for a,z in runs[:80]:
    x=b[a:z]
    print(f'{a:06x}-{z:06x} len={z-a}:', x[:80].hex(' '), '|', ''.join(chr(c) if 32<=c<127 else '.' for c in x[:80]))
print('--- big5 desc decode ---')
d=b[28:233].decode('big5','replace')
print(repr(d), 'len bytes', len(b[28:233]))
# examine before known strings maybe field labels in Big5?
