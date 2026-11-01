import ctypes
from pathlib import Path
from ctypes import wintypes

import play_sound
from win11toast import toast


def is_fullscreen_edge_foreground():
    class MonitorInfo(ctypes.Structure):
        _fields_ = [
            ("cbSize", wintypes.DWORD),
            ("rcMonitor", wintypes.RECT),
            ("rcWork", wintypes.RECT),
            ("dwFlags", wintypes.DWORD),
        ]

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.GetWindowThreadProcessId.argtypes = [
        wintypes.HWND,
        ctypes.POINTER(wintypes.DWORD),
    ]
    user32.GetWindowThreadProcessId.restype = wintypes.DWORD
    user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    user32.GetWindowRect.restype = wintypes.BOOL
    user32.MonitorFromWindow.argtypes = [wintypes.HWND, wintypes.DWORD]
    user32.MonitorFromWindow.restype = wintypes.HANDLE
    user32.GetMonitorInfoW.argtypes = [
        wintypes.HANDLE,
        ctypes.POINTER(MonitorInfo),
    ]
    user32.GetMonitorInfoW.restype = wintypes.BOOL
    kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    kernel32.OpenProcess.restype = wintypes.HANDLE
    kernel32.QueryFullProcessImageNameW.argtypes = [
        wintypes.HANDLE,
        wintypes.DWORD,
        wintypes.LPWSTR,
        ctypes.POINTER(wintypes.DWORD),
    ]
    kernel32.QueryFullProcessImageNameW.restype = wintypes.BOOL
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL

    window = user32.GetForegroundWindow()
    if not window:
        return False

    process_id = wintypes.DWORD()
    user32.GetWindowThreadProcessId(window, ctypes.byref(process_id))
    process = kernel32.OpenProcess(0x1000, False, process_id.value)
    if not process:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        process_path = ctypes.create_unicode_buffer(32768)
        path_length = wintypes.DWORD(len(process_path))
        if not kernel32.QueryFullProcessImageNameW(
            process, 0, process_path, ctypes.byref(path_length)
        ):
            raise ctypes.WinError(ctypes.get_last_error())
    finally:
        kernel32.CloseHandle(process)

    if Path(process_path.value).name.lower() != "msedge.exe":
        return False

    window_rect = wintypes.RECT()
    if not user32.GetWindowRect(window, ctypes.byref(window_rect)):
        raise ctypes.WinError(ctypes.get_last_error())
    monitor = user32.MonitorFromWindow(window, 2)
    monitor_info = MonitorInfo()
    monitor_info.cbSize = ctypes.sizeof(MonitorInfo)
    if not monitor or not user32.GetMonitorInfoW(
        monitor, ctypes.byref(monitor_info)
    ):
        raise ctypes.WinError(ctypes.get_last_error())

    bounds = monitor_info.rcMonitor
    return (
        window_rect.left <= bounds.left + 1
        and window_rect.top <= bounds.top + 1
        and window_rect.right >= bounds.right - 1
        and window_rect.bottom >= bounds.bottom - 1
    )


if is_fullscreen_edge_foreground():
    print("is playing sound:\n")
    play_sound.play_sound(str(Path(__file__).with_name("note.mp3")))
else:
    print("not see anything...")
    toast(
        "Hello Windows 11!",
        "This is a native corner notification sent from Python.",
        # audio=str(Path(__file__).with_name("note.mp3")),
        scenario="incomingCall",
        buttons=[
            "Dismiss",
            {
                "activationType": "protocol",
                "arguments": "https://google.com",
                "content": "Open",
            },
        ],
    )
