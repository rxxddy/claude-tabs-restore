"""Remember which Claude Code chats are open and reopen them as tabs of one Windows Terminal window.
  python claude_tabs.py list      show the saved chats
  python claude_tabs.py restore   open the saved chats that are not open now
  pythonw claude_tabs.py login    (autostart) restore, then keep watching in the background
  pythonw claude_tabs.py watch    only watch"""
import sys, os, re, json, glob, time, shutil, subprocess, ctypes as C, ctypes.wintypes as W
HERE = os.path.dirname(os.path.abspath(__file__)); STATE = os.path.join(HERE, 'tabs.json')
HOME = os.path.join(os.path.expanduser('~'), '.claude')
EVERY, SHRINK = 20, 15      # check every 20 s; forget a closed tab after 5 minutes
k = C.WinDLL('kernel32', use_last_error=True)
k.OpenProcess.restype = k.CreateToolhelp32Snapshot.restype = W.HANDLE
k.OpenProcess.argtypes = [W.DWORD, W.BOOL, W.DWORD]; k.CloseHandle.argtypes = [W.HANDLE]
k.GetProcessTimes.argtypes = [W.HANDLE] + [C.POINTER(W.FILETIME)]*4
class PE(C.Structure):
    _fields_ = [('size', W.DWORD), ('u', W.DWORD), ('pid', W.DWORD), ('heap', C.c_size_t), ('mod', W.DWORD), ('th', W.DWORD),
                ('ppid', W.DWORD), ('pri', W.LONG), ('fl', W.DWORD), ('exe', W.WCHAR*260)]
k.Process32FirstW.argtypes = k.Process32NextW.argtypes = [W.HANDLE, C.POINTER(PE)]
def procs():
    s = k.CreateToolhelp32Snapshot(2, 0); e = PE(); e.size = C.sizeof(PE); r = {}
    ok = k.Process32FirstW(s, C.byref(e))
    while ok: r[e.pid] = (e.exe.lower(), e.ppid); ok = k.Process32NextW(s, C.byref(e))
    k.CloseHandle(s); return r
def created(pid):
    h = k.OpenProcess(0x1000, False, pid)
    if not h: return 0
    t = [W.FILETIME() for _ in range(4)]; k.GetProcessTimes(h, *map(C.byref, t)); k.CloseHandle(h)
    return t[0].dwHighDateTime << 32 | t[0].dwLowDateTime
def folder(sid, cwd):
    """Folder where --resume finds the chat (its cwd may have moved to a subfolder)."""
    f = glob.glob(os.path.join(HOME, 'projects', '*', sid + '.jsonl'))
    if not f: return None
    slugs = {os.path.basename(os.path.dirname(x)).lower() for x in f}; d = cwd
    while True:
        if re.sub(r'[^a-z0-9]', '-', d.lower()) in slugs: return d
        if os.path.dirname(d) == d: return cwd
        d = os.path.dirname(d)
def live():
    p = procs(); out = []
    for f in glob.glob(os.path.join(HOME, 'sessions', '*.json')):
        try:
            with open(f, encoding='utf-8') as h: j = json.load(h)
        except (OSError, ValueError): continue
        pid = j.get('pid'); exe, parent = p.get(pid, ('', 0))
        if not exe.startswith('claude.exe') or j.get('kind') != 'interactive' or j.get('entrypoint') != 'cli': continue
        d = folder(j['sessionId'], j['cwd'])
        if d: out.append((created(parent) or created(pid), {'id': j['sessionId'], 'cwd': d, 'name': j.get('name') or ''}))
    seen = set(); r = []
    for _, t in sorted(out, key=lambda x: x[0]):
        if t['id'] not in seen: seen.add(t['id']); r.append(t)
    return r
def load():
    try:
        with open(STATE, encoding='utf-8') as f: return json.load(f)
    except (OSError, ValueError): return []
def save(t):
    if os.path.exists(STATE): shutil.copy2(STATE, STATE + '.prev')
    with open(STATE + '.tmp', 'w', encoding='utf-8') as f: json.dump(t, f, ensure_ascii=False, indent=1)
    os.replace(STATE + '.tmp', STATE)
def command(tabs):
    a = ['wt.exe', '-w', 'new']
    for i, t in enumerate(tabs):
        if i: a.append(';')
        a += ['new-tab', '-d', t['cwd'], 'powershell.exe', '-NoLogo', '-NoExit', '-ExecutionPolicy', 'Bypass', '-File',
              os.path.join(HERE, 'open_chat.ps1'), t['id'], str(i * 4)]
    return a
def restore():
    on = {t['id'] for t in live()}; tabs = [t for t in load() if t['id'] not in on and os.path.isdir(t['cwd'])]
    if tabs: subprocess.Popen(command(tabs))
    return len(tabs)
def watch():
    k.CreateMutexW(None, False, 'ClaudeTabsWatcher')
    if C.get_last_error() == 183: return
    n = 0
    while True:
        try:
            now, old = live(), load(); ids = {t['id'] for t in now}
            if now and now != old:
                n = n + 1 if any(t['id'] not in ids for t in old) else SHRINK
                if n >= SHRINK: save(now); n = 0
            else: n = 0
        except OSError: pass
        time.sleep(EVERY)
if __name__ == '__main__':
    c = sys.argv[1] if len(sys.argv) > 1 else ''
    if c == 'list':
        for i, t in enumerate(load(), 1): print(i, t['name'], '|', t['cwd'], '|', t['id'])
    elif c == 'restore': print('Opening:', restore())
    elif c == 'login': restore(); watch()
    elif c == 'watch': watch()
    else: print(__doc__)
