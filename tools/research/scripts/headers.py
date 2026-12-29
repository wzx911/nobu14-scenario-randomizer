import os
d=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis'
for fn in ['officers_clip.txt','bases_clip.txt']:
    t=open(os.path.join(d,fn),encoding='utf-8-sig').read()
    lines=t.splitlines()
    hdr=lines[0].split('\t')
    data=[l for l in lines[1:] if l.strip()]
    print('===',fn,'lines',len(lines),'data',len(data),'headers',len(hdr))
    print(' | '.join(f'{i}:{h}' for i,h in enumerate(hdr)))
    if data:
        print('first row idx',data[0].split('\t')[0],'last row idx',data[-1].split('\t')[0])
