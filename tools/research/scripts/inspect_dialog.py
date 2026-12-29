import subprocess, time, os, ctypes, ctypes.wintypes as wt
exe=os.path.join(os.path.dirname(__file__),'Nobu14EditorPKTC.exe')
p=subprocess.Popen([exe], cwd=os.path.dirname(exe)); time.sleep(2.5)
u=ctypes.WinDLL('user32',use_last_error=True)
Proc=ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)
def wins_of(pid):
    out=[]
    def cb(h,l):
        x=wt.DWORD(); u.GetWindowThreadProcessId(h,ctypes.byref(x))
        if x.value==pid:
            b=ctypes.create_unicode_buffer(512); u.GetWindowTextW(h,b,512)
            c=ctypes.create_unicode_buffer(256); u.GetClassNameW(h,c,256)
            r=wt.RECT(); u.GetWindowRect(h,ctypes.byref(r))
            out.append((h,b.value,c.value,bool(u.IsWindowVisible(h)),(r.left,r.top,r.right,r.bottom)))
        return True
    u.EnumWindows(Proc(cb),0); return out
main=[x for x in wins_of(p.pid) if x[1].startswith('Nobu14Editor')][0][0]
print('main',main)
u.PostMessageW(main,0x111,32774,0)
time.sleep(1.2)
ws=wins_of(p.pid)
for w in ws: print(w)
# find dialogs
for h,title,cls,vis,rect in ws:
    if cls=='#32770':
        childs=[]
        def ccb(ch,l):
            b=ctypes.create_unicode_buffer(512); u.GetWindowTextW(ch,b,512)
            c=ctypes.create_unicode_buffer(256); u.GetClassNameW(ch,c,256)
            cid=u.GetDlgCtrlID(ch)
            childs.append((ch,cid,c.value,repr(b.value)))
            return True
        u.EnumChildWindows(h,Proc(ccb),0)
        print('DIALOG',h,title,cls)
        for x in childs: print('  ',x)
p.terminate()
