"""Native Windows AppContainer launcher for untrusted evaluator code.

The child starts suspended, enters a single-process Job, and is resumed only
after assignment. The AppContainer has no capabilities, including network.
"""

from __future__ import annotations

import atexit
import ctypes
import json
import msvcrt
import os
import shutil
import subprocess
import sys
import tempfile
import uuid
from ctypes import wintypes as W
from pathlib import Path


K = ctypes.WinDLL("kernel32", use_last_error=True)
U = ctypes.WinDLL("userenv", use_last_error=True)
A = ctypes.WinDLL("advapi32", use_last_error=True)


class SandboxError(RuntimeError):
    pass


class _SecurityAttributes(ctypes.Structure):
    _fields_ = [("nLength", W.DWORD), ("lpSecurityDescriptor", W.LPVOID), ("bInheritHandle", W.BOOL)]


class _StartupInfo(ctypes.Structure):
    _fields_ = [("cb", W.DWORD), ("lpReserved", W.LPWSTR), ("lpDesktop", W.LPWSTR),
                ("lpTitle", W.LPWSTR), ("dwX", W.DWORD), ("dwY", W.DWORD),
                ("dwXSize", W.DWORD), ("dwYSize", W.DWORD), ("dwXCountChars", W.DWORD),
                ("dwYCountChars", W.DWORD), ("dwFillAttribute", W.DWORD),
                ("dwFlags", W.DWORD), ("wShowWindow", W.WORD), ("cbReserved2", W.WORD),
                ("lpReserved2", W.LPVOID), ("hStdInput", W.HANDLE),
                ("hStdOutput", W.HANDLE), ("hStdError", W.HANDLE)]


class _StartupInfoEx(ctypes.Structure):
    _fields_ = [("StartupInfo", _StartupInfo), ("lpAttributeList", W.LPVOID)]


class _ProcessInfo(ctypes.Structure):
    _fields_ = [("hProcess", W.HANDLE), ("hThread", W.HANDLE),
                ("dwProcessId", W.DWORD), ("dwThreadId", W.DWORD)]


class _SecurityCapabilities(ctypes.Structure):
    _fields_ = [("AppContainerSid", W.LPVOID), ("Capabilities", W.LPVOID),
                ("CapabilityCount", W.DWORD), ("Reserved", W.DWORD)]


class _Trustee(ctypes.Structure):
    _fields_ = [("pMultipleTrustee", W.LPVOID), ("MultipleTrusteeOperation", W.DWORD),
                ("TrusteeForm", W.DWORD), ("TrusteeType", W.DWORD), ("ptstrName", W.LPVOID)]


class _ExplicitAccess(ctypes.Structure):
    _fields_ = [("grfAccessPermissions", W.DWORD), ("grfAccessMode", W.DWORD),
                ("grfInheritance", W.DWORD), ("Trustee", _Trustee)]


class _BasicLimit(ctypes.Structure):
    _fields_ = [("PerProcessUserTimeLimit", ctypes.c_longlong),
                ("PerJobUserTimeLimit", ctypes.c_longlong), ("LimitFlags", W.DWORD),
                ("MinimumWorkingSetSize", ctypes.c_size_t), ("MaximumWorkingSetSize", ctypes.c_size_t),
                ("ActiveProcessLimit", W.DWORD), ("Affinity", ctypes.c_size_t),
                ("PriorityClass", W.DWORD), ("SchedulingClass", W.DWORD)]


class _IoCounters(ctypes.Structure):
    _fields_ = [(name, ctypes.c_ulonglong) for name in (
        "ReadOperationCount", "WriteOperationCount", "OtherOperationCount",
        "ReadTransferCount", "WriteTransferCount", "OtherTransferCount")]


class _ExtendedLimit(ctypes.Structure):
    _fields_ = [("BasicLimitInformation", _BasicLimit), ("IoInfo", _IoCounters),
                ("ProcessMemoryLimit", ctypes.c_size_t), ("JobMemoryLimit", ctypes.c_size_t),
                ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t)]


def _configure_api():
    U.CreateAppContainerProfile.argtypes = [W.LPCWSTR, W.LPCWSTR, W.LPCWSTR,
                                              W.LPVOID, W.DWORD, ctypes.POINTER(W.LPVOID)]
    U.CreateAppContainerProfile.restype = W.LONG
    U.DeleteAppContainerProfile.argtypes = [W.LPCWSTR]
    U.DeleteAppContainerProfile.restype = W.LONG
    K.InitializeProcThreadAttributeList.argtypes = [W.LPVOID, W.DWORD, W.DWORD,
                                                      ctypes.POINTER(ctypes.c_size_t)]
    K.UpdateProcThreadAttribute.argtypes = [W.LPVOID, W.DWORD, ctypes.c_size_t,
                                              W.LPVOID, ctypes.c_size_t, W.LPVOID, W.LPVOID]
    K.CreateProcessW.argtypes = [W.LPCWSTR, W.LPWSTR, W.LPVOID, W.LPVOID, W.BOOL,
                                  W.DWORD, W.LPVOID, W.LPCWSTR, W.LPVOID,
                                  ctypes.POINTER(_ProcessInfo)]
    K.CreatePipe.argtypes = [ctypes.POINTER(W.HANDLE), ctypes.POINTER(W.HANDLE),
                             ctypes.POINTER(_SecurityAttributes), W.DWORD]
    K.CreateJobObjectW.restype = W.HANDLE
    K.SetInformationJobObject.argtypes = [W.HANDLE, ctypes.c_int, W.LPVOID, W.DWORD]
    K.AssignProcessToJobObject.argtypes = [W.HANDLE, W.HANDLE]
    K.WaitForSingleObject.argtypes = [W.HANDLE, W.DWORD]
    A.GetNamedSecurityInfoW.argtypes = [W.LPWSTR, W.DWORD, W.DWORD, W.LPVOID,
                                        W.LPVOID, ctypes.POINTER(W.LPVOID), W.LPVOID,
                                        ctypes.POINTER(W.LPVOID)]
    A.SetEntriesInAclW.argtypes = [W.DWORD, ctypes.POINTER(_ExplicitAccess),
                                    W.LPVOID, ctypes.POINTER(W.LPVOID)]
    A.SetNamedSecurityInfoW.argtypes = [W.LPWSTR, W.DWORD, W.DWORD,
                                        W.LPVOID, W.LPVOID, W.LPVOID, W.LPVOID]


_configure_api()


def _wincheck(ok, operation):
    if not ok:
        raise SandboxError(f"{operation} failed: Win32 {ctypes.get_last_error()}")


def _grant_read_execute(path: Path, sid):
    """Add a package-SID ACE to a temporary path, preserving its existing DACL."""
    old_acl = W.LPVOID()
    descriptor = W.LPVOID()
    path_buffer = ctypes.create_unicode_buffer(str(path))
    status = A.GetNamedSecurityInfoW(path_buffer, 1, 4, None, None,
                                     ctypes.byref(old_acl), None, ctypes.byref(descriptor))
    if status:
        raise SandboxError(f"GetNamedSecurityInfoW failed: Win32 {status}")
    new_acl = W.LPVOID()
    try:
        entry = _ExplicitAccess()
        entry.grfAccessPermissions = 0x1200A9  # FILE_GENERIC_READ | FILE_GENERIC_EXECUTE
        entry.grfAccessMode = 1  # GRANT_ACCESS
        entry.grfInheritance = 3 if path.is_dir() else 0
        entry.Trustee.TrusteeForm = 0  # TRUSTEE_IS_SID
        entry.Trustee.ptstrName = sid
        status = A.SetEntriesInAclW(1, ctypes.byref(entry), old_acl, ctypes.byref(new_acl))
        if status:
            raise SandboxError(f"SetEntriesInAclW failed: Win32 {status}")
        status = A.SetNamedSecurityInfoW(path_buffer, 1, 4, None, None, new_acl, None)
        if status:
            raise SandboxError(f"SetNamedSecurityInfoW failed: Win32 {status}")
    finally:
        if new_acl:
            K.LocalFree(new_acl)
        if descriptor:
            K.LocalFree(descriptor)


class _Sandbox:
    def __init__(self):
        self.moniker = "VacLabP3" + uuid.uuid4().hex
        self.sid = W.LPVOID()
        self.temp = tempfile.TemporaryDirectory(prefix="vaclab-appcontainer-")
        self.root = Path(self.temp.name)
        self.runtime = self.root / "runtime"
        self.closed = False
        hr = U.CreateAppContainerProfile(self.moniker, self.moniker, self.moniker,
                                         None, 0, ctypes.byref(self.sid))
        if hr != 0:
            self.temp.cleanup()
            raise SandboxError(f"CreateAppContainerProfile failed: HRESULT 0x{hr & 0xffffffff:08x}")
        try:
            source = Path.home() / "python311"
            if not (source / "python.exe").is_file() or not (source / "python311.zip").is_file():
                raise SandboxError("Python 3.11 embeddable runtime is unavailable")
            self.runtime.mkdir()
            for file in source.iterdir():
                if file.is_file() and file.name != "python311._pth":
                    shutil.copy2(file, self.runtime / file.name)
            (self.runtime / "python311._pth").write_text("python311.zip\n.\n", encoding="utf-8")
            # All ACL edits are confined to newly created temporary files.
            _grant_read_execute(self.root, self.sid)
            _grant_read_execute(self.runtime, self.sid)
            for file in self.runtime.iterdir():
                _grant_read_execute(file, self.sid)
            atexit.register(self.close)
        except BaseException:
            self.close()
            raise

    def close(self):
        if self.closed:
            return
        self.closed = True
        if self.sid:
            K.LocalFree(self.sid)
        U.DeleteAppContainerProfile(self.moniker)
        self.temp.cleanup()

    def run(self, script: str, payload: dict | None, isolated: str, timeout: int):
        _grant_read_execute(Path(isolated), self.sid)
        sa = _SecurityAttributes(ctypes.sizeof(_SecurityAttributes), None, True)
        read_in, write_in, read_out, write_out = (W.HANDLE() for _ in range(4))
        pi = _ProcessInfo()
        job = None
        attr = None
        inherited = []
        try:
            _wincheck(K.CreatePipe(ctypes.byref(read_in), ctypes.byref(write_in), ctypes.byref(sa), 0), "CreatePipe stdin")
            _wincheck(K.CreatePipe(ctypes.byref(read_out), ctypes.byref(write_out), ctypes.byref(sa), 0), "CreatePipe stdout")
            _wincheck(K.SetHandleInformation(write_in, 1, 0), "SetHandleInformation stdin")
            _wincheck(K.SetHandleInformation(read_out, 1, 0), "SetHandleInformation stdout")
            size = ctypes.c_size_t()
            K.InitializeProcThreadAttributeList(None, 2, 0, ctypes.byref(size))
            attr = ctypes.create_string_buffer(size.value)
            _wincheck(K.InitializeProcThreadAttributeList(attr, 2, 0, ctypes.byref(size)), "InitializeProcThreadAttributeList")
            caps = _SecurityCapabilities(self.sid, None, 0, 0)
            _wincheck(K.UpdateProcThreadAttribute(attr, 0, 0x20009, ctypes.byref(caps),
                                                  ctypes.sizeof(caps), None, None), "UpdateProcThreadAttribute capabilities")
            inherited = (W.HANDLE * 2)(read_in, write_out)
            _wincheck(K.UpdateProcThreadAttribute(attr, 0, 0x20002, inherited,
                                                  ctypes.sizeof(inherited), None, None), "UpdateProcThreadAttribute handles")
            si = _StartupInfoEx()
            si.StartupInfo.cb = ctypes.sizeof(si)
            si.StartupInfo.dwFlags = 0x100  # STARTF_USESTDHANDLES
            si.StartupInfo.hStdInput = read_in
            si.StartupInfo.hStdOutput = write_out
            si.StartupInfo.hStdError = write_out
            si.lpAttributeList = ctypes.cast(attr, W.LPVOID)
            job = K.CreateJobObjectW(None, None)
            _wincheck(job, "CreateJobObjectW")
            limit = _ExtendedLimit()
            limit.BasicLimitInformation.LimitFlags = 0x8 | 0x100 | 0x2000
            limit.BasicLimitInformation.ActiveProcessLimit = 1
            limit.ProcessMemoryLimit = 256 * 1024 * 1024
            _wincheck(K.SetInformationJobObject(job, 9, ctypes.byref(limit), ctypes.sizeof(limit)),
                      "SetInformationJobObject limits")
            ui = W.DWORD(0xff)
            _wincheck(K.SetInformationJobObject(job, 4, ctypes.byref(ui), ctypes.sizeof(ui)),
                      "SetInformationJobObject UI")
            exe = str(self.runtime / "python.exe")
            cmd = ctypes.create_unicode_buffer(subprocess.list2cmdline([exe, "-I", "-S", "-c", script]))
            # Keys and all other parent environment variables are excluded.
            env = {k: os.environ[k] for k in ("SystemRoot", "WINDIR", "USERPROFILE",
                   "LOCALAPPDATA", "APPDATA", "HOMEDRIVE", "HOMEPATH", "ProgramData")
                   if k in os.environ}
            env.update({"PATH": str(self.runtime), "TEMP": isolated, "TMP": isolated})
            envblock = ctypes.create_unicode_buffer("\0".join(f"{k}={v}" for k, v in env.items()) + "\0\0")
            flags = 0x4 | 0x80000 | 0x8000000 | 0x400  # suspended, extended, no window, Unicode env
            _wincheck(K.CreateProcessW(exe, cmd, None, None, True, flags,
                                        envblock, isolated, ctypes.byref(si), ctypes.byref(pi)), "CreateProcessW")
            _wincheck(K.AssignProcessToJobObject(job, pi.hProcess), "AssignProcessToJobObject")
            _wincheck(K.ResumeThread(pi.hThread) != 0xffffffff, "ResumeThread")
            K.CloseHandle(read_in); read_in = W.HANDLE()
            K.CloseHandle(write_out); write_out = W.HANDLE()
            data = b"" if payload is None else json.dumps(payload).encode("utf-8")
            if data:
                with os.fdopen(msvcrt.open_osfhandle(write_in.value, os.O_WRONLY), "wb") as stream:
                    write_in = W.HANDLE()
                    stream.write(data)
            elif write_in:
                K.CloseHandle(write_in); write_in = W.HANDLE()
            wait = K.WaitForSingleObject(pi.hProcess, timeout * 1000)
            if wait == 0x102:
                K.TerminateJobObject(job, 1)
                K.WaitForSingleObject(pi.hProcess, 5000)
                raise TimeoutError("sandbox child timed out")
            _wincheck(wait == 0, "WaitForSingleObject")
            code = W.DWORD()
            _wincheck(K.GetExitCodeProcess(pi.hProcess, ctypes.byref(code)), "GetExitCodeProcess")
            with os.fdopen(msvcrt.open_osfhandle(read_out.value, os.O_RDONLY), "rb") as stream:
                read_out = W.HANDLE()
                output = stream.read().decode("utf-8", errors="replace")
            return code.value, output, ""
        finally:
            if pi.hProcess:
                if job:
                    K.TerminateJobObject(job, 1)
                K.TerminateProcess(pi.hProcess, 1)
                K.WaitForSingleObject(pi.hProcess, 5000)
                K.CloseHandle(pi.hProcess)
            if pi.hThread:
                K.CloseHandle(pi.hThread)
            if job:
                K.CloseHandle(job)
            if attr is not None:
                K.DeleteProcThreadAttributeList(attr)
            for handle in (read_in, write_in, read_out, write_out):
                if handle:
                    K.CloseHandle(handle)


_instance = None


def run_confined(script: str, payload: dict | None, isolated: str, timeout: int = 5):
    global _instance
    if _instance is None:
        _instance = _Sandbox()
    return _instance.run(script, payload, isolated, timeout)
