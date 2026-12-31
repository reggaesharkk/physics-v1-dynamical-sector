"""One-time Task Scheduler guardian for the local Floquet final proof."""
import argparse, ctypes, os, re, subprocess, sys, time
from ctypes import wintypes
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent

def log(*args):
    with (BASE/'closure70-guardian.log').open('a', encoding='utf-8') as f:
        print(datetime.now().isoformat(timespec='seconds'), *args, file=f, flush=True)

def wait_for_process(pid, created):
    k = ctypes.WinDLL('kernel32', use_last_error=True)
    k.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    k.OpenProcess.restype = wintypes.HANDLE
    k.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
    k.GetProcessTimes.restype = wintypes.BOOL
    k.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    k.WaitForSingleObject.restype = wintypes.DWORD
    k.CloseHandle.argtypes = [wintypes.HANDLE]
    handle = k.OpenProcess(0x100000 | 0x1000, False, pid)
    if not handle:
        if ctypes.get_last_error() == 87: return
        raise OSError('Cannot query original watcher: ' + str(ctypes.get_last_error()))
    try:
        times = [wintypes.FILETIME() for _ in range(4)]
        if not k.GetProcessTimes(handle, *(ctypes.byref(x) for x in times)):
            raise OSError('Cannot read process creation time')
        actual = (times[0].dwHighDateTime << 32) | times[0].dwLowDateTime
        if actual != created: return
        if k.WaitForSingleObject(handle, 0xffffffff) != 0:
            raise OSError('Waiting for original watcher failed')
    finally:
        k.CloseHandle(handle)

def other_workers():
    query = ("$ErrorActionPreference='Stop'; @(Get-CimInstance Win32_Process "
             "-Filter \"Name = 'python.exe' OR Name = 'lean.exe'\" | Where-Object { "
             "$_.CommandLine -match 'watch69\\.py|run_verified_return69\\.py|VerifiedReturn57\\.lean' "
             "-and $_.ProcessId -ne " + str(os.getpid()) + " }).Count")
    return int(subprocess.check_output(['powershell.exe','-NoProfile','-NonInteractive','-Command',query], text=True, creationflags=subprocess.CREATE_NO_WINDOW).strip())

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--pid', type=int, required=True)
    p.add_argument('--created', type=int, required=True)
    p.add_argument('--task', required=True)
    p.add_argument('--git-dir', required=True)
    a = p.parse_args()
    if not re.fullmatch(r'Codex-Floquet-Guardian-[0-9a-f]{12}', a.task):
        raise SystemExit('Invalid task name')
    os.chdir(BASE)
    os.environ['PATH'] = os.pathsep.join([str(Path.home()/'.elan/toolchains/leanprover--lean4---v4.35.0/bin'),
        str(Path.home()/'.elan/bin'), a.git_dir, str(Path(sys.executable).parent), os.environ.get('PATH','')])
    log('ARMED', 'original_pid', a.pid)
    try:
        wait_for_process(a.pid, a.created)
        while other_workers():
            log('WAIT existing proof workers')
            time.sleep(30)
        from checkpoint65 import signed
        receipt = BASE/'final57/VerifiedReturn57/receipt.json'
        if receipt.is_file():
            r = signed(receipt.read_bytes())['result']
            if r['status'] != 'accepted' or r['exit_code'] != 0 or set(r['roots']) != {'FloquetConcreteLedger.verified_floquet_return'}:
                raise RuntimeError('Unexpected final receipt')
            log('COMPLETE existing accepted receipt')
        elif (BASE/'closure69-watch.err').is_file() and b'Traceback' in (BASE/'closure69-watch.err').read_bytes():
            log('STOP original watcher reported a failure; inspect its logs')
        else:
            log('RESUME final proof')
            with (BASE/'closure70-resume.log').open('ab', buffering=0) as out:
                result = subprocess.run([str(Path(sys.executable).with_name('python.exe')), '-B', '-u', 'watch69.py'], cwd=BASE, stdout=out, stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)
            if result.returncode: raise RuntimeError('Recovery watcher exited ' + str(result.returncode))
            log('RECOVERY completed')
    except Exception as e:
        log('FAILED', type(e).__name__, str(e))
        raise
    finally:
        result = subprocess.run(['schtasks.exe','/Delete','/TN',a.task,'/F'], capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
        log('TASK cleanup exit', result.returncode)

if __name__ == '__main__':
    main()
