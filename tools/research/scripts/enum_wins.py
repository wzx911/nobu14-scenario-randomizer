import subprocess, time, os, ctypes, ctypes.wintypes as wt
exe=os.path.join(os.path.dirname(__file__),'Nobu14EditorPKTC.exe'); scen=os.path.join(os.path.dirname(__file__),'sceda19.orig.n14')
p=subprocess.Popen([exe,scen], cwd=os.path.dirname(exe)); time.sleep(3)
u=ctypes.WinDLL('user32',use_last_error=True)
Proc=ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)
def cb(h,l):
    x=wt.DWORD(); u.GetWindowThreadProcessId(h,ctypes.byref(x))
    if x.value==p.pid:
        b=ctypes.create_unicode_buffer(512); u.GetWindowTextW(h,b,512); c=ctypes.create_unicode_buffer(256); u.GetClassNameW(h,c,256)
        r=wt.RECT(); u.GetWindowRect(h,ctypes.byref(r))
        print(hex(h),repr(b.value),c.value,'vis',u.IsWindowVisible(h),'size',r.right-r.left,r.bottom-r.top)
    return True
u.EnumWindows(Proc(cb),0)
p.terminate()
