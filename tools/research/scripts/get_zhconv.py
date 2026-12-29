import urllib.request, json, os, zipfile, io
d=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis'
meta=json.load(urllib.request.urlopen('https://pypi.org/pypi/zhconv/json',timeout=30))
print('version',meta['info']['version'])
for u in meta['urls']:
    if u['packagetype']=='bdist_wheel':
        print(u['filename'],u['url'])
        data=urllib.request.urlopen(u['url'],timeout=60).read()
        z=zipfile.ZipFile(io.BytesIO(data)); z.extractall(os.path.join(d,'pylibs'))
        print('extracted')
        break
