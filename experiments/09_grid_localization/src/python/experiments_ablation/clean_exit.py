"""
Exit without the interpreter's normal shutdown.

After a cuDNN RNN forward pass on CUDA, Windows runs of the experiment scripts end with status 0xC0000409
(shown by shells as exit 127 or 9) during process shutdown, after every result has been written. Disabling cuDNN
removes it; a CUDA tensor, moving a model to the GPU or a cuBLAS-only forward do not trigger it. The crash is in
the DLL unload that ExitProcess runs, which os._exit still goes through on Windows, so there the process ends
with TerminateProcess, which skips it. The entry points that train a GRU on CUDA call exit_now(main()).

Skipped: atexit handlers, object finalizers and (on Windows) DLL unload. Callers must have closed their files
(results are written with context managers or pandas/json calls that close them); stdout and stderr are flushed here.
"""
import os
import sys


def _terminate_windows(code):
    import ctypes
    kernel32 = ctypes.windll.kernel32
    kernel32.GetCurrentProcess.restype = ctypes.c_void_p
    kernel32.TerminateProcess.argtypes = [ctypes.c_void_p, ctypes.c_uint]
    kernel32.TerminateProcess(kernel32.GetCurrentProcess(), code)
    os._exit(code)  # not reached unless TerminateProcess failed


_terminate = _terminate_windows if sys.platform == 'win32' else os._exit


def exit_now(rc=0):
    """Flush stdout and stderr, then end the process with return code rc (None counts as 0)."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.flush()
        except (AttributeError, ValueError, OSError):
            pass
    _terminate(0 if rc is None else int(rc))
