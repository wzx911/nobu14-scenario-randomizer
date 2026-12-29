import subprocess, time, os, ctypes
from PIL import ImageGrab
exe=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\Nobu14EditorPKTC.exe'
scen=r'D:\BaiduNetdiskDownload\Nobu14Editor1.02Build0810（中文PK）\sceda19.n14'
p=subprocess.Popen([exe,scen], cwd=os.path.dirname(exe))
time.sleep(3)
im=ImageGrab.grab(); im.save(os.path.join(os.path.dirname(__file__),'gui_start.png'))
print('pid',p.pid,'size',im.size)
