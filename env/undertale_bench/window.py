"""Locate the UNDERTALE window, find its PID, and capture frames."""
from __future__ import annotations

import numpy as np

WINDOW_TITLE = "UNDERTALE"


def find_window() -> tuple[int, dict] | None:
    """Return (hwnd, rect{left,top,width,height}) of the Undertale window."""
    import win32gui

    found: list[int] = []

    def cb(hwnd: int, _):
        if not win32gui.IsWindowVisible(hwnd):
            return
        title = win32gui.GetWindowText(hwnd)
        if title in (WINDOW_TITLE, "Floweytale"):
            found.append(hwnd)
            return
        # Photoshop Flowey repeatedly rewrites/blanked the window title.  During
        # that sequence the only stable identifier is the executable name.
        try:
            import win32process, psutil
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            if psutil.Process(pid).name().upper() == "UNDERTALE.EXE":
                found.append(hwnd)
        except Exception:
            pass

    win32gui.EnumWindows(cb, None)
    if not found:
        return None
    hwnd = found[0]
    l, t, r, b = win32gui.GetClientRect(hwnd)
    cl, ct = win32gui.ClientToScreen(hwnd, (l, t))
    return hwnd, {"left": cl, "top": ct, "width": r - l, "height": b - t}


def window_pid(hwnd: int) -> int:
    import win32process

    _, pid = win32process.GetWindowThreadProcessId(hwnd)
    return pid


def grab(rect: dict) -> np.ndarray:
    """Screenshot the client area -> HxWx3 uint8."""
    import mss

    with mss.mss() as sct:
        shot = sct.grab({"left": rect["left"], "top": rect["top"],
                         "width": rect["width"], "height": rect["height"]})
        arr = np.asarray(shot)[:, :, :3]  # mss gives BGR; flip to RGB
        return arr[:, :, ::-1]
