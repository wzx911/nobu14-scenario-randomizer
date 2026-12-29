import subprocess, time, os, ctypes, ctypes.wintypes as wt
exe=os.path.join(os.path.dirname(__file__),'Nobu14EditorPKTC.exe')
p=subprocess.Popen([exe], cwd=os.path.dirname(exe))
time.sleep(2.5)
user32=ctypes.WinDLL('user32',use_last_error=True)
# find main window
found=[]
Proc=ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)
def cb(hwnd,lp):
    pid=wt.DWORD(); user32.GetWindowThreadProcessId(hwnd,ctypes.byref(pid))
    if pid.value==p.pid:
        buf=ctypes.create_unicode_buffer(512); user32.GetWindowTextW(hwnd,buf,512)
        if buf.value.startswith('Nobu14Editor'):
            found.append((hwnd,buf.value))
    return True
user32.EnumWindows(Proc(cb),0)
print('windows',found)
hwnd=found[0][0]
hmenu=user32.GetMenu(hwnd)
print('hmenu',hmenu)
def dump(hmenu,indent=0):
    n=user32.GetMenuItemCount(hmenu)
    for i in range(n):
        buf=ctypes.create_unicode_buffer(256); user32.GetMenuStringW(hmenu,i,buf,256,0x400)
        mid=user32.GetMenuItemID(hmenu,i); sub=user32.GetSubMenu(hmenu,i)
        print(' '*indent, i, mid, repr(buf.value), 'sub' if sub else '')
        if sub: dump(sub,indent+2)
dump(hmenu)
p.terminate()
