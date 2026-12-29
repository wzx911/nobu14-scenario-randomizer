b=open(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.orig.n14','rb').read()
chunk=b[28:233]
for enc in ['gbk','gb18030','big5','shift_jis','cp932','euc_jp','utf-16le','utf-16be','cp949']:
    try: print(enc, repr(chunk.decode(enc,'replace'))[:400])
    except Exception as e: print(enc,'ERR',e)
# check common KOEI encryption? XOR every pair? Analyze byte frequencies by position
print('header int', int.from_bytes(b[:4],'little'))
print('after string at 233:', b[233:300].hex(' '))
