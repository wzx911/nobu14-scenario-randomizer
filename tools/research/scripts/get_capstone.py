import urllib.request, json, os, zipfile, io
d=os.path.dirname(__file__)
meta=json.load(urllib.request.urlopen('https://pypi.org/pypi/capstone/5.0.9/json', timeout=30))
for u in meta['urls']:
    if u['filename'].endswith('py3-none-win_amd64.whl'):
        print('url',u['url'])
        data=urllib.request.urlopen(u['url'], timeout=60).read()
        open(os.path.join(d,'packages'),'wb') if False else None
        z=zipfile.ZipFile(io.BytesIO(data))
        out=os.path.join(d,'pylibs')
        os.makedirs(out,exist_ok=True)
        z.extractall(out)
        print('extracted',len(data),len(z.namelist()))
        break
