# import random

# import proxyscrape2
# def rotate_proxy():
#     proxy = proxyscrape.proxy
#     return random.choice(proxy)
import threading
import tkinter as tk
from tkinter import messagebox

from win11toast import toast as show_toast
from win11toast import toast

def show_fallback_alert(title, message):
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    try:
        messagebox.showinfo(title, message)
    finally:
        root.destroy()


def safe_toast(title, message, **kwargs):
    def worker():
        try:
            show_toast(title, message, **kwargs)
            print(f"Toast shown: {title} - {message}")
        except Exception as exc:
            print(f"Toast unavailable on this system: {exc}")
            print(f"Fallback message: {title} - {message}")
            try:
                show_fallback_alert(title, message)
            except Exception as alert_exc:
                print(f"Fallback alert failed: {alert_exc}")

    thread = threading.Thread(target=worker, daemon=True)
    thread.start()
    return thread


if __name__ == "__main__":
    safe_toast(
    # toast(
        "hihi",
        "hoho",
        scenario="incomingCall",
        buttons=[
            "Dismiss",
            {
                "activationType": "protocol",
                "arguments": "mydata[2]",
                "content": "Open",
            },
        ],
    )

    print("olala")
    print("This line runs immediately while the toast waits for user action.")
