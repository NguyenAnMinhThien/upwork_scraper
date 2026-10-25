from win11toast import toast

# Simple notification with a title and a message body
toast(
    "Hello Windows 11!",
    "This is a native corner notification sent from Python.",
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
