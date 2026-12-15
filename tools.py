from datetime import datetime
import requests

def curDateTime():
    return datetime.now().astimezone().isoformat(
        timespec="seconds"
    )
    
DEFAULT_CITY = "Kolkata"
def curWeather(city=None):
    city = (city or DEFAULT_CITY).strip()

    if not city:
        city = DEFAULT_CITY
    
    try:
        url = f"https://wttr.in/{city}?format=3"
        response = requests.get(url, timeout=15)
        response.raise_for_status()
    
        return response.text.strip()
    except requests.RequestException as e:
        return f"Weather service error: {e}"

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
    },
    {
        "type": "function",
        "function": {
            "name": "curWeather",
            "description": "Gets current weather for a city. If the user does not specify a city, use the default city (Kolkata) without asking.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type" : "string",
                        "description" : "City to get the weather for."
                        }
                    },
                "required": []
            }
        }
    }
]

FUNC_NAME_TO_FUNC_MAP = {
    "curDateTime": curDateTime,
    "curWeather": curWeather,
}