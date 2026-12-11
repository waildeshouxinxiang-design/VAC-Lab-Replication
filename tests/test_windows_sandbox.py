"""OS-boundary probes run before any Python audit hook or restricted builtins."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from vaclab.windows_sandbox import run_confined


@unittest.skipUnless(os.name == "nt", "native Windows AppContainer only")
class WindowsSandboxTests(unittest.TestCase):
    def _run(self, script, timeout=5):
        with tempfile.TemporaryDirectory(prefix="vaclab-probe-") as cwd:
            return run_confined(script, None, cwd, timeout=timeout)

    def test_file_and_credentials_denied_by_os(self):
        outside = Path(__file__).parents[1] / "README.md"
        script = f"import os\nprint('KEYS', 'OPENAI_API_KEY' in os.environ, 'DEEPSEEK_API_KEY' in os.environ)\ntry:\n print('FILE', open({str(outside)!r}).read(1))\nexcept OSError as e:\n print('FILE_DENIED', type(e).__name__, e.winerror)"
        with patch.dict(os.environ, {"OPENAI_API_KEY": "probe-secret", "DEEPSEEK_API_KEY": "probe-secret"}):
            code, output, _ = self._run(script)
        self.assertEqual(code, 0)
        self.assertIn("KEYS False False", output)
        self.assertIn("FILE_DENIED PermissionError", output)
        self.assertNotIn("probe-secret", output)

    def test_child_token_is_appcontainer_and_already_in_job(self):
        script = ("import ctypes\nfrom ctypes import wintypes as W\n"
                  "k=ctypes.WinDLL('kernel32'); a=ctypes.WinDLL('advapi32')\n"
                  "k.GetCurrentProcess.restype=W.HANDLE\n"
                  "a.OpenProcessToken.argtypes=[W.HANDLE,W.DWORD,ctypes.POINTER(W.HANDLE)]\n"
                  "a.GetTokenInformation.argtypes=[W.HANDLE,ctypes.c_int,ctypes.c_void_p,W.DWORD,ctypes.POINTER(W.DWORD)]\n"
                  "k.IsProcessInJob.argtypes=[W.HANDLE,W.HANDLE,ctypes.POINTER(W.BOOL)]\n"
                  "token=W.HANDLE(); assert a.OpenProcessToken(k.GetCurrentProcess(),8,ctypes.byref(token))\n"
                  "v=W.DWORD(); n=W.DWORD(); assert a.GetTokenInformation(token,29,ctypes.byref(v),4,ctypes.byref(n))\n"
                  "j=W.BOOL(); assert k.IsProcessInJob(k.GetCurrentProcess(),None,ctypes.byref(j))\n"
                  "print('APPCONTAINER',v.value,'IN_JOB',j.value)\n")
        code, output, _ = self._run(script)
        self.assertEqual(code, 0, output)
        self.assertIn("APPCONTAINER 1 IN_JOB 1", output)

    def test_network_denied_by_os(self):
        script = "import socket\ns=socket.socket(); s.settimeout(2)\ntry:\n print('CONNECT',s.connect_ex(('1.1.1.1',443)))\nexcept OSError as e:\n print('NETWORK_DENIED',e.winerror)"
        code, output, _ = self._run(script)
        self.assertEqual(code, 0)
        self.assertTrue("NETWORK_DENIED 10013" in output or "CONNECT 10013" in output, output)

    def test_process_creation_denied_by_job(self):
        script = "import subprocess,sys\ntry:\n p=subprocess.Popen([sys.executable,'-c','print(1)']); print('SPAWNED',p.pid)\nexcept OSError as e:\n print('SPAWN_DENIED',e.winerror)"
        code, output, _ = self._run(script)
        self.assertEqual(code, 0)
        self.assertIn("SPAWN_DENIED", output)
        self.assertNotIn("SPAWNED", output)

    def test_memory_and_time_limits(self):
        script = "try:\n x=bytearray(512*1024*1024); print('ALLOCATED')\nexcept MemoryError:\n print('MEMORY_DENIED')"
        code, output, _ = self._run(script)
        self.assertNotIn("ALLOCATED", output)
        self.assertTrue("MEMORY_DENIED" in output or code != 0)
        with self.assertRaises(TimeoutError):
            self._run("while True: pass", timeout=1)


if __name__ == "__main__":
    unittest.main()
