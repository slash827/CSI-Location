"""Run: .venv/Scripts/python -m pytest experiments/09_grid_localization/src/python/experiments_ablation/test_clean_exit.py -v"""
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clean_exit  # noqa: E402


@pytest.mark.parametrize('rc, code', [(None, 0), (0, 0), (3, 3)])
def test_exit_now_passes_the_return_code(monkeypatch, rc, code):
    seen = []
    monkeypatch.setattr(clean_exit, '_terminate', seen.append)
    clean_exit.exit_now(rc)
    assert seen == [code]


def test_exit_now_flushes_buffered_output(tmp_path):
    script = tmp_path / 's.py'
    script.write_text(f'import sys; sys.path.insert(0, {str(Path(clean_exit.__file__).parent)!r})\n'
                      'import clean_exit\nprint("kept", end="")\nclean_exit.exit_now(5)\n')
    out = subprocess.run([sys.executable, str(script)], capture_output=True, text=True)   # stdout is a pipe: buffered
    assert (out.returncode, out.stdout) == (5, 'kept')


def test_exit_now_skips_dll_unload_on_windows():
    """The crash is in DLL unload, which os._exit still runs on Windows; TerminateProcess skips it."""
    assert clean_exit._terminate is (clean_exit._terminate_windows if sys.platform == 'win32' else clean_exit.os._exit)
