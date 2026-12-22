#!/usr/bin/env python3
"""Whether this machine can run the plan's Windows sections, from Windows or through WSL: exit 0 when it can.

    python3 tools/windows_host.py windows    Windows answers, and its font folder can be read
    python3 tools/windows_host.py word       Word is installed there
    python3 tools/windows_host.py desktop    a signed-in desktop is there to draw on

todo/plan.json names them as probes. The kit's own checks see Windows only when Python runs on it.
A WSL session can start without the Windows folders on its PATH, so powershell() and python() then ask Windows.
"""
import os
from pathlib import Path
import shutil
import subprocess
import sys

CHECKS = {"windows": "Test-Path (Join-Path $env:windir 'Fonts\\arial.ttf')",
          "word": "Test-Path 'Registry::HKEY_CLASSES_ROOT\\Word.Application\\CLSID'",
          "desktop": "[Environment]::UserInteractive -and [bool](Get-Process explorer -ErrorAction SilentlyContinue)"}

# After a restart WSL can hand Windows programs a PATH of two entries, so the recorded PATH is read as well.
PYTHON = ("$env:Path = (@($env:Path) + @('Machine', 'User' | ForEach-Object "
          "{ [Environment]::GetEnvironmentVariable('Path', $_) })) -join ';'; "
          "(Get-Command python.exe -All -ErrorAction SilentlyContinue | "
          "Where-Object Source -NotLike '*\\WindowsApps\\*' | Select-Object -First 1).Source")


def ask(argv):
    done = subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=8)
    return done.stdout.strip() if done.returncode == 0 else ""


def local(path):
    """The WSL path of a Windows program, or None when nothing is there."""
    found = ask(["wslpath", "-u", path]) if path else ""
    return found if found and Path(found).is_file() else None


def powershell():
    return (shutil.which("powershell.exe")
            or local(r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe") or "powershell.exe")


def python():
    """Windows Python, or None. The Store's placeholder under WindowsApps is not one."""
    folders = os.environ.get("PATH", os.defpath).split(os.pathsep)
    found = shutil.which("python.exe", path=os.pathsep.join(f for f in folders if "windowsapps" not in f.casefold()))
    if found:
        return found
    try:
        return local(ask([powershell(), "-NoLogo", "-NoProfile", "-NonInteractive", "-Command", PYTHON]))
    except (OSError, subprocess.TimeoutExpired):
        return None


def met(name):
    try:
        done = subprocess.run([powershell(), "-NoLogo", "-NoProfile", "-NonInteractive", "-Command", CHECKS[name]],
                              stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=8)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return done.returncode == 0 and done.stdout.strip() == "True"


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in CHECKS:
        sys.exit(f"usage: windows_host.py {'|'.join(CHECKS)}")
    sys.exit(not met(sys.argv[1]))
