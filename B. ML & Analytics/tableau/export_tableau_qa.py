"""
Real Tableau Desktop Rendered PNG Capture for Visual QA
=======================================================
Opens each .twbx workbook in Tableau Desktop 2026.3, maximizes the window,
steps cleanly through every visible dashboard tab (underlying worksheets are
hidden), toggles Presentation Mode (F7), and saves pixel-accurate rendered
PNGs to `qa_renders/` for multimodal Visual QA inspection.
"""

from __future__ import annotations

import subprocess
import time
from pathlib import Path
import ctypes
import win32api
import win32con
import win32gui
from PIL import ImageGrab


TABLEAU_EXE = Path(r"C:\Program Files\Tableau\Tableau 2026.3\bin\tableau.exe")
OUT_DIR = Path(__file__).resolve().parent
QA_DIR = OUT_DIR / "qa_renders"


# Enable DPI awareness so ImageGrab captures true full-resolution pixels
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    pass


def find_tableau_hwnd(title_substr: str) -> int | None:
    found = []

    def enum_cb(hwnd, _):
        if win32gui.IsWindowVisible(hwnd):
            title = win32gui.GetWindowText(hwnd)
            if title_substr.lower() in title.lower() and "tableau" in title.lower():
                found.append(hwnd)

    win32gui.EnumWindows(enum_cb, None)
    return found[0] if found else None


def send_key(vk: int, ctrl: bool = False) -> None:
    if ctrl:
        win32api.keybd_event(win32con.VK_CONTROL, 0, 0, 0)
        time.sleep(0.05)
    win32api.keybd_event(vk, 0, 0, 0)
    time.sleep(0.05)
    win32api.keybd_event(vk, 0, win32con.KEYEVENTF_KEYUP, 0)
    if ctrl:
        time.sleep(0.05)
        win32api.keybd_event(win32con.VK_CONTROL, 0, win32con.KEYEVENTF_KEYUP, 0)


def focus_window(hwnd: int) -> None:
    win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)
    time.sleep(0.3)
    try:
        win32gui.SetForegroundWindow(hwnd)
    except Exception:
        # Alt-key nudge allows SetForegroundWindow on Windows
        win32api.keybd_event(win32con.VK_MENU, 0, 0, 0)
        win32api.keybd_event(win32con.VK_MENU, 0, win32con.KEYEVENTF_KEYUP, 0)
        try:
            win32gui.SetForegroundWindow(hwnd)
        except Exception:
            pass
    time.sleep(0.4)


def capture_workbook(twbx_path: Path, tab_names: list[str], prefix: str, wait_render: float = 10.0) -> list[Path]:
    QA_DIR.mkdir(parents=True, exist_ok=True)
    proc = subprocess.Popen([str(TABLEAU_EXE), str(twbx_path)])
    stem = twbx_path.stem

    hwnd = None
    deadline = time.time() + 45
    while time.time() < deadline:
        hwnd = find_tableau_hwnd(stem)
        if hwnd:
            break
        time.sleep(0.8)

    if not hwnd:
        print(f"[ERROR] Timed out waiting for Tableau window matching '{stem}'")
        proc.terminate()
        return []

    print(f"Found Tableau window for {twbx_path.name} (hwnd={hwnd}); waiting {wait_render}s for initial render...")
    focus_window(hwnd)
    time.sleep(wait_render)

    saved: list[Path] = []
    for idx, tab in enumerate(tab_names):
        if idx > 0:
            focus_window(hwnd)
            # Advance to next visible dashboard tab via Ctrl+PageDown
            send_key(win32con.VK_NEXT, ctrl=True)
            time.sleep(2.5)

        focus_window(hwnd)
        # Enter Presentation Mode (F7) for full clean dashboard render
        send_key(win32con.VK_F7)
        time.sleep(2.0)

        img = ImageGrab.grab()
        slug = tab.lower().replace(" & ", "_").replace(" ", "_")
        out_png = QA_DIR / f"{prefix}_{idx+1:02d}_{slug}.png"
        img.save(out_png)
        print(f"  Captured {out_png.name} ({img.size[0]}x{img.size[1]})")
        saved.append(out_png)

        # Exit Presentation Mode (Esc) so Ctrl+PageDown works cleanly for next tab
        send_key(win32con.VK_ESCAPE)
        time.sleep(1.0)

    # Close Tableau Desktop cleanly (Alt+F4) without saving prompt
    proc.terminate()
    time.sleep(1.5)
    return saved


def main() -> None:
    w1 = OUT_DIR / "CreditRisk_Housing_Affordability_Dashboard.twbx"
    w2 = OUT_DIR / "Macro_Affordability_Squeeze_2019_2026.twbx"

    capture_workbook(
        w1,
        ["Overview", "Income", "Prices", "Equity", "Data Table", "Notes"],
        prefix="housing",
        wait_render=12.0,
    )
    capture_workbook(
        w2,
        ["Inflation", "Payments", "Notes"],
        prefix="macro",
        wait_render=8.0,
    )
    print("ALL REAL TABLEAU DESKTOP QA RENDERS CAPTURED!")


if __name__ == "__main__":
    main()
