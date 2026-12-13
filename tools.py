from datetime import datetime

def curDateTime():
    return datetime.now().astimezone().isoformat(
        timespec="seconds"
    )

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "curDateTime",
            "description": "Returns the current local date and time.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }
]

FUNC_NAME_TO_FUNC_MAP = {
    "curDateTime": curDateTime
}