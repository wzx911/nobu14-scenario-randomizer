import os, zipfile
ws=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
d=os.path.join(ws,'nobu14_analysis')
out=os.path.join(ws,'Nobu14_研究交接包.zip')
items=[
 (os.path.join(ws,'Nobu14_研究交接文档.md'),'Nobu14_研究交接文档.md'),
 (os.path.join(d,'sceda19.orig.n14'),'数据/sceda19.orig.n14'),
 (os.path.join(d,'sceda19.raw.bin'),'数据/sceda19.raw.bin'),
 (os.path.join(d,'officers_clip.txt'),'数据/officers_clip.txt'),
 (os.path.join(d,'bases_clip.txt'),'数据/bases_clip.txt'),
 (os.path.join(d,'officer_main_offsets.csv'),'数据/officer_main_offsets.csv'),
 (os.path.join(d,'lwc.py'),'脚本/lwc.py'),
 (os.path.join(d,'gui_extract.py'),'脚本/gui_extract.py'),
 (os.path.join(d,'make_offsets_csv.py'),'脚本/make_offsets_csv.py'),
 (os.path.join(d,'scan_all_dummies.py'),'脚本/scan_all_dummies.py'),
 (os.path.join(d,'officers.png'),'截图/officers.png'),
 (os.path.join(d,'bases4.png'),'截图/bases4.png'),
]
manifest='''本压缩包是《信长之野望·创造PK》sceda19.n14 批量修改研究的阶段交接包。

先看根目录的 Nobu14_研究交接文档.md。

目录说明：
- 数据/sceda19.orig.n14：原剧本副本（只读研究用，未修改）
- 数据/sceda19.raw.bin：解压后的明文
- 数据/officers_clip.txt：编辑器“历史武将”列表导出，2086行
- 数据/bases_clip.txt：编辑器“据点信息”列表导出，208行
- 数据/officer_main_offsets.csv：主块1910条武将的属性偏移表
- 脚本/lwc.py：LWC 解压/重压
- 脚本/gui_extract.py：编辑器自动打开/导出脚本
- 截图/：编辑器中两个列表的截图
'''
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    z.writestr('包内文件说明.txt',manifest.encode('utf-8'))
    for src,arc in items:
        z.write(src,arc)
    z.write(os.path.join(ws,'Nobu14_研究交接文档.md'),'Nobu14_研究交接文档.md')
print('wrote',out,os.path.getsize(out))
with zipfile.ZipFile(out) as z:
    print('test',z.testzip())
    for i in z.infolist(): print(i.file_size,i.filename)
