from datetime import datetime
import requests

def curDateTime():
    return datetime.now().astimezone().isoformat(
        timespec="seconds"
    )
    
DEFAULT_CITY = "Kolkata"

def findCurCity():
    """
    Find the user's approximate city using IP-based geolocation.
    """
    try:
        response = requests.get(
            "https://ipapi.co/json/",
            timeout=10
        )
        response.raise_for_status()

        data = response.json()
        city = data.get("city")

        if city:
            return city

        return DEFAULT_CITY

    except requests.RequestException:
        return DEFAULT_CITY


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
            "name": "findCurCity",
            "description": (
                "Find the user's approximate current city. "
                "Use this when the user asks for location-based "
                "information without specifying a city. "
                "Call this before curWeather when the city is unknown."
            ),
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
            "description": (
                "Gets current weather for a specified city. "
                "If the user specifies a city, use that city. "
                "If findCurCity was called first, use its returned city. "
                "If no city is available, use Kolkata."
                ),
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
    "findCurCity" : findCurCity
}