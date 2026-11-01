import ctypes
import re

import win32gui
import play_sound


def window_enum_handler(hwnd, result_list):
    if win32gui.IsWindowVisible(hwnd):
        window_title = win32gui.GetWindowText(hwnd)
        if window_title:
            result_list.append((hwnd, window_title))


def get_app_list():
    windows = []
    win32gui.EnumWindows(window_enum_handler, windows)
    return windows


def get_edge_windows():
    return [
        (hwnd, title)
        for hwnd, title in get_app_list()
        if re.search(r"-\s*Microsoft.*Edge\s*$", title, re.IGNORECASE)
    ]


def is_edge_video_fullscreen():
    user32 = ctypes.windll.user32
    screen_width = user32.GetSystemMetrics(0)
    screen_height = user32.GetSystemMetrics(1)

    for hwnd, _ in get_edge_windows():
        try:
            left, top, right, bottom = win32gui.GetWindowRect(hwnd)
            width = right - left
            height = bottom - top

            if width == screen_width and (screen_height - height < 10):
                style = win32gui.GetWindowLong(hwnd, -16)  # GWL_STYLE = -16
                ws_caption = 0x00C00000
                if not (style & ws_caption):
                    return True
        except win32gui.error:
            continue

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

    # for hwnd, title in get_edge_windows():
    #     print(hwnd, title)
    # print(is_edge_video_fullscreen())


    if (is_edge_video_fullscreen()):
        play_sound.play_sound("note.mp3")
    else:
        print("toasting")