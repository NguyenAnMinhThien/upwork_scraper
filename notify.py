# import ctypes
# from ctypes import wintypes
# import threading


# class NOTIFYICONDATA(ctypes.Structure):
#     _fields_ = [
#         ("cbSize", wintypes.DWORD),
#         ("hWnd", wintypes.HWND),
#         ("uID", wintypes.UINT),
#         ("uFlags", wintypes.UINT),
#         ("uCallbackMessage", wintypes.UINT),
#         ("hIcon", wintypes.HICON),
#         ("szTip", wintypes.WCHAR * 128),
#         ("dwState", wintypes.DWORD),
#         ("dwStateMask", wintypes.DWORD),
#         ("szInfo", wintypes.WCHAR * 256),
#         ("uTimeout", wintypes.UINT),
#         ("szInfoTitle", wintypes.WCHAR * 64),
#         ("dwInfoFlags", wintypes.DWORD),
#     ]


# class MSG(ctypes.Structure):
#     _fields_ = [
#         ("hWnd", wintypes.HWND),
#         ("message", wintypes.UINT),
#         ("wParam", wintypes.WPARAM),
#         ("lParam", wintypes.LPARAM),
#         ("time", wintypes.DWORD),
#         ("pt", wintypes.POINT),
#     ]


# class WNDCLASSEX(ctypes.Structure):
#     _fields_ = [
#         ("cbSize", wintypes.UINT),
#         ("style", wintypes.UINT),
#         ("lpfnWndProc", ctypes.c_void_p),
#         ("cbClsExtra", ctypes.c_int),
#         ("cbWndExtra", ctypes.c_int),
#         ("hInstance", wintypes.HINSTANCE),
#         ("hIcon", wintypes.HICON),
#         ("hCursor", wintypes.HANDLE),
#         ("hbrBackground", wintypes.HBRUSH),
#         ("lpszMenuName", wintypes.LPCWSTR),
#         ("lpszClassName", wintypes.LPCWSTR),
#         ("hIconSm", wintypes.HICON),
#     ]


# def _check_shell_result(operation, result):
#     if not result:
#         raise ctypes.WinError(ctypes.get_last_error(), operation)


# def _display_notification(title, message):
#     shell32 = ctypes.WinDLL("shell32", use_last_error=True)
#     user32 = ctypes.WinDLL("user32", use_last_error=True)
#     kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

#     shell32.Shell_NotifyIconW.argtypes = [wintypes.UINT, ctypes.POINTER(NOTIFYICONDATA)]
#     shell32.Shell_NotifyIconW.restype = wintypes.BOOL

#     window_proc = ctypes.WINFUNCTYPE(
#         wintypes.LPARAM,
#         wintypes.HWND,
#         wintypes.UINT,
#         wintypes.WPARAM,
#         wintypes.LPARAM,
#     )(lambda window, message_id, wparam, lparam: user32.DefWindowProcW(
#         window, message_id, wparam, lparam
#     ))

#     window_class = WNDCLASSEX()
#     window_class.cbSize = ctypes.sizeof(window_class)
#     window_class.lpfnWndProc = ctypes.cast(window_proc, ctypes.c_void_p).value
#     window_class.hInstance = kernel32.GetModuleHandleW(None)
#     window_class.lpszClassName = "UpworkScraperNotification"

#     if not user32.RegisterClassExW(ctypes.byref(window_class)):
#         error = ctypes.get_last_error()
#         if error != 1410:
#             raise ctypes.WinError(error)

#     window = user32.CreateWindowExW(
#         0,
#         window_class.lpszClassName,
#         "Upwork Scraper",
#         0,
#         0,
#         0,
#         0,
#         0,
#         None,
#         None,
#         window_class.hInstance,
#         None,
#     )
#     if not window:
#         raise ctypes.WinError(ctypes.get_last_error())

#     notification = NOTIFYICONDATA()
#     notification.cbSize = ctypes.sizeof(notification)
#     notification.hWnd = window
#     notification.uID = 1
#     notification.uFlags = 0x02 | 0x10
#     notification.szTip = "Upwork Scraper"
#     notification.szInfo = message[:255]
#     notification.uTimeout = 10000
#     notification.szInfoTitle = title[:63]
#     notification.dwInfoFlags = 1

#     try:
#         _check_shell_result("adding tray icon", shell32.Shell_NotifyIconW(0, ctypes.byref(notification)))
#         _check_shell_result("displaying notification", shell32.Shell_NotifyIconW(1, ctypes.byref(notification)))

#         def close_window():
#             threading.Event().wait(11)
#             user32.PostMessageW(window, 0x0012, 0, 0)

#         threading.Thread(target=close_window, daemon=True).start()

#         message_data = MSG()
#         while user32.GetMessageW(ctypes.byref(message_data), None, 0, 0) > 0:
#             user32.TranslateMessage(ctypes.byref(message_data))
#             user32.DispatchMessageW(ctypes.byref(message_data))
#     finally:
#         shell32.Shell_NotifyIconW(2, ctypes.byref(notification))
#         user32.DestroyWindow(window)


# def show_notification(title, message):
#     threading.Thread(
#         target=_display_notification,
#         args=(title, message),
#         daemon=True,
#         name="upwork-notification",
#     ).start()


# show_notification("Upwork job alert", "hihi")


# import subprocess


# def show_notification(title, message):
#     script = r"""
# param([string]$Title, [string]$Message)
# Add-Type -AssemblyName System.Windows.Forms
# $notify = New-Object System.Windows.Forms.NotifyIcon
# $notify.Icon = [System.Drawing.SystemIcons]::Information
# $notify.BalloonTipIcon = [System.Windows.Forms.ToolTipIcon]::Info
# $notify.BalloonTipTitle = $Title
# $notify.BalloonTipText = $Message
# $notify.Visible = $true
# $notify.ShowBalloonTip(5000)
# Start-Sleep -Seconds 6
# $notify.Dispose()
# """
#     encoded_script = subprocess.run(
#         [
#             "powershell.exe",
#             "-NoProfile",
#             "-NonInteractive",
#             "-EncodedCommand",
#             subprocess.run(
#                 ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", "[Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes([Console]::In.ReadToEnd()))"],
#                 input=script,
#                 text=True,
#                 capture_output=True,
#                 check=True,
#             ).stdout.strip(),
#             "-Title",
#             title,
#             "-Message",
#             message,
#         ],
#         capture_output=True,
#         timeout=8,
#         creationflags=subprocess.CREATE_NO_WINDOW,
#     )


from win11toast import toast

# Simple notification with a title and a message body
toast('Hello Windows 11!', 'This is a native corner notification sent from Python.',scenario="incomingCall", button='Dismiss')
toast('Hello Windows 11!', 'This is a native corner notification sent from Python.',scenario="incomingCall", button= {'activationType': 'protocol', 'arguments': 'https://google.com', 'content': 'Open Google'})


