import ctypes
import win32gui
import win32process


def is_edge_video_fullscreen():
  # Get the handle of the active foreground window
  hwnd = win32gui.GetForegroundWindow()
  if not hwnd:
    return False

  # Check if the active window belongs to Microsoft Edge
  _, pid = win32process.GetWindowThreadProcessId(hwnd)
  window_title = win32gui.GetWindowText(hwnd)

  # Edge windows typically contain "Microsoft Edge" in their title
  if "Microsoft Edge" not in window_title:
    return False

  # Get window coordinates
  try:
    rect = win32gui.GetWindowRect(hwnd)
    left, top, right, bottom = rect
    width = right - left
    height = bottom - top
  except Exception:
    return False

  # Get current screen monitor resolution
  user32 = ctypes.windll.user32
  screen_width = user32.GetSystemMetrics(0)
  screen_height = user32.GetSystemMetrics(1)

  # If the window perfectly covers the screen resolution, a video/page is fullscreen
  if width == screen_width and height == screen_height:
    # Also verify it lacks standard window borders/captions (WS_CAPTION)
    style = win32gui.GetWindowLong(hwnd, -16)  # GWL_STYLE = -16
    WS_CAPTION = 0x00C00000
    if not (style & WS_CAPTION):
      return True

  return False


# Example Usage Loop
if __name__ == "__main__":
#   import time

#   print("Monitoring... Press Ctrl+C to stop.")
#   try:
#     while True:
#       if is_edge_video_fullscreen():
#         print("[!] An Edge video or element is currently FULLSCREEN.")
#       time.sleep(1)
#   except KeyboardInterrupt:
#     print("Stopped.")

    print(is_edge_video_fullscreen())
