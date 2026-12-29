import ctypes, ctypes.wintypes as wt, subprocess, time, os, struct, sys, json
kernel32=ctypes.WinDLL('kernel32',use_last_error=True)
psapi=ctypes.WinDLL('psapi',use_last_error=True)
PROCESS_QUERY_INFORMATION=0x0400; PROCESS_VM_READ=0x0010
exe=os.path.join(os.path.dirname(__file__),'Nobu14EditorPKTC.exe')
p=subprocess.Popen([exe], cwd=os.path.dirname(exe))
print('pid',p.pid)
time.sleep(2.5)
h=kernel32.OpenProcess(PROCESS_QUERY_INFORMATION|PROCESS_VM_READ,False,p.pid)
print('h',h,'err',ctypes.get_last_error())
if not h: raise SystemExit(1)
# module base
class MODULEINFO(ctypes.Structure):
    _fields_=[('lpBaseOfDll',ctypes.c_void_p),('SizeOfImage',wt.DWORD),('EntryPoint',ctypes.c_void_p)]
mods=(ctypes.c_void_p*1024)()
needed=wt.DWORD()
psapi.EnumProcessModules(ctypes.c_void_p(h),mods,ctypes.sizeof(mods),ctypes.byref(needed))
print('modules',needed.value//ctypes.sizeof(ctypes.c_void_p))
base=None
for i in range(needed.value//ctypes.sizeof(ctypes.c_void_p)):
    mi=MODULEINFO(); psapi.GetModuleInformation(ctypes.c_void_p(h),ctypes.c_void_p(mods[i]),ctypes.byref(mi),ctypes.sizeof(mi))
    name=ctypes.create_unicode_buffer(1024); psapi.GetModuleBaseNameW(ctypes.c_void_p(h),ctypes.c_void_p(mods[i]),name,1024)
    print(hex(mods[i]),hex(mi.SizeOfImage),name.value)
    if name.value.lower()=='nobu14editorpktc.exe': base=mods[i]; size=mi.SizeOfImage
print('base',hex(base),'size',hex(size))
buf=ctypes.create_string_buffer(size)
read=ctypes.c_size_t(0)
ok=kernel32.ReadProcessMemory(ctypes.c_void_p(h),ctypes.c_void_p(base),buf,size,ctypes.byref(read))
print('read',ok,'bytes',read.value,'err',ctypes.get_last_error())
out=os.path.join(os.path.dirname(__file__),'unpacked_base.bin')
open(out,'wb').write(buf.raw[:read.value])
print('wrote',out,read.value)
kernel32.TerminateProcess(ctypes.c_void_p(h),0)
kernel32.CloseHandle(ctypes.c_void_p(h))
try: p.wait(timeout=3)
except Exception: p.kill()
