import ctypes
from pathlib import Path
from ctypes import wintypes

import play_sound
from win11toast import toast


# if is_fullscreen_edge_foreground():
#     print("is playing sound:\n")
#     play_sound.play_sound(str(Path(__file__).with_name("note.mp3")))
# else:
#     print("not see anything...")
#     toast(
#         "Hello Windows 11!",
#         "This is a native corner notification sent from Python.",
#         # audio=str(Path(__file__).with_name("note.mp3")),
#         scenario="incomingCall",
#         buttons=[
#             "Dismiss",
#             {
#                 "activationType": "protocol",
#                 "arguments": "https://google.com",
#                 "content": "Open",
#             },
#         ],
#     )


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
            "hint-buttonStyle": "Critical",
        },
    ],
    xml=(
        '<toast activationType="protocol" launch="http:" '
        'scenario="{scenario}" useButtonStyle="true">'
        '<visual><binding template="ToastGeneric"></binding></visual>'
        "</toast>"
    ),
)
