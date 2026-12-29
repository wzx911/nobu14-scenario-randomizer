import urllib.request, json, os, zipfile, io
d=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis'
for pkg in ['opencc-python-reimplemented','zhconv']:
    try:
        meta=json.load(urllib.request.urlopen(f'https://pypi.org/pypi/{pkg}/json',timeout=30))
        print(pkg,meta['info']['version'])
        for u in meta['urls']:
            print(' ',u['filename'],u['packagetype'])
            if u['packagetype']=='bdist_wheel' and u['filename'].endswith('py3-none-any.whl'):
                data=urllib.request.urlopen(u['url'],timeout=60).read()
                z=zipfile.ZipFile(io.BytesIO(data)); z.extractall(os.path.join(d,'pylibs'))
                print('  extracted',pkg); break
    except Exception as e: print('err',pkg,e)
