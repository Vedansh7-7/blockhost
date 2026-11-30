"""Self-update: check the GitHub release for a newer BlockHost and install it.

Only works in the built app (frozen). On Windows the new .exe replaces the running one on
restart via a tiny detached script. On macOS the new build is downloaded and revealed for the
user to drop in (replacing a running .app from inside itself isn't safe to automate)."""
import json
import os
import platform
import subprocess
import sys
import tempfile
import urllib.request

from . import system, version

API = f"https://api.github.com/repos/{version.REPO}/releases/latest"


def _tuple(v):
    v = v.lstrip("vV").split("-")[0]
    out = []
    for part in v.split("."):
        try:
            out.append(int(part))
        except ValueError:
            out.append(0)
    return tuple(out) or (0,)


def _asset_name():
    if system.IS_WIN:
        return "BlockHost-Windows.exe"
    if system.IS_MAC:
        arm = platform.machine().lower() in ("arm64", "aarch64")
        return "BlockHost-macOS-Apple-Silicon.zip" if arm else "BlockHost-macOS-Intel.zip"
    return None


def is_frozen():
    return getattr(sys, "frozen", False)


def check_latest(timeout=15):
    """Returns {'version','url','notes','asset'} if a newer release exists, else None."""
    want = _asset_name()
    if not want:
        return None
    req = urllib.request.Request(API, headers={"User-Agent": "BlockHost-updater",
                                               "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.load(r)
    tag = data.get("tag_name", "")
    if _tuple(tag) <= _tuple(version.VERSION):
        return None
    for a in data.get("assets", []):
        if a.get("name") == want:
            return {"version": tag, "url": a["browser_download_url"],
                    "notes": (data.get("body") or "")[:600], "asset": want}
    return None


def _download(url, dest, progress=None):
    req = urllib.request.Request(url, headers={"User-Agent": "BlockHost-updater"})
    with urllib.request.urlopen(req, timeout=60) as r:
        total = int(r.headers.get("Content-Length", 0))
        got = 0
        with open(dest, "wb") as f:
            while True:
                chunk = r.read(1024 * 256)
                if not chunk:
                    break
                f.write(chunk)
                got += len(chunk)
                if progress and total:
                    progress(got, total)


def apply_update(url, log, progress=None):
    """Download the new build and install it. On Windows the app then restarts into it."""
    if not is_frozen():
        raise RuntimeError("Updates only apply to the installed app, not when run from source.")
    exe = sys.executable  # the running BlockHost(.exe / .app binary)

    if system.IS_WIN:
        new = exe + ".new"
        log("Downloading the update...")
        _download(url, new, progress)
        if os.path.getsize(new) < 1_000_000:
            os.remove(new)
            raise RuntimeError("The downloaded update looks wrong (too small). Try again later.")
        pid = os.getpid()
        bat = os.path.join(tempfile.gettempdir(), "blockhost_update.bat")
        with open(bat, "w", encoding="utf-8") as f:
            f.write(
                "@echo off\r\n"
                ":wait\r\n"
                f'tasklist /FI "PID eq {pid}" 2>nul | find "{pid}" >nul && (timeout /t 1 /nobreak >nul & goto wait)\r\n'
                f'move /y "{new}" "{exe}" >nul\r\n'
                f'start "" "{exe}"\r\n'
                'del "%~f0"\r\n'
            )
        # DETACHED_PROCESS | CREATE_NO_WINDOW, so it outlives this app
        subprocess.Popen(["cmd", "/c", bat], creationflags=0x00000008 | 0x08000000,
                         close_fds=True)
        log("Update downloaded. BlockHost will restart into the new version.")
        return {"restart": True}

    # macOS: download the zip and reveal it; replacing a running .app from inside isn't safe.
    dest = os.path.join(os.path.expanduser("~/Downloads"), os.path.basename(url))
    log("Downloading the update...")
    _download(url, dest, progress)
    try:
        subprocess.Popen(["open", "-R", dest])
    except OSError:
        pass
    log("Update downloaded to your Downloads folder. Unzip it and drag BlockHost into Applications, "
        "replacing the old one, then reopen it.")
    return {"restart": False, "path": dest}
