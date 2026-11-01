from ctypes import windll
import win32gui

user32 = windll.user32
# Optional: makes functions return real pixel numbers instead of scaled values on high-DPI displays
user32.SetProcessDPIAware()

def is_full_screen():
    try:
        # Get the handle of the currently active (foreground) window
        h_wnd = user32.GetForegroundWindow()
        if not h_wnd:
            return False

        # Get the window rectangle (left, top, right, bottom)
        rect = win32gui.GetWindowRect(h_wnd)
        window_width = rect[2] - rect[0]
        window_height = rect[3] - rect[1]

        # Get the primary monitor dimensions
        screen_width = user32.GetSystemMetrics(0)
        screen_height = user32.GetSystemMetrics(1)

        # Check if window covers the entire screen (and starts at top-left 0,0 or close to it)
        if rect[0] <= 0 and rect[1] <= 0 and window_width >= screen_width and window_height >= screen_height:
            return True
            
        return False
    except Exception:
        return False

# Example check
if __name__ == "__main__":
    print("Is an app in full screen?", is_full_screen())
